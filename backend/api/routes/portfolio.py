"""
Portfolio API routes
"""
from fastapi import APIRouter, HTTPException
from typing import List, Dict, Optional
from pydantic import BaseModel
from decimal import Decimal
from core.db_adapter import get_db

router = APIRouter(prefix="/portfolio", tags=["portfolio"])


class TradeRequest(BaseModel):
    code: str
    action: str  # 'buy' or 'sell'
    shares: int
    price: float


@router.get("/summary")
async def get_portfolio_summary():
    """Get portfolio summary including total value, P&L, etc."""
    db = get_db()
    
    # Get total portfolio value and cost
    sql = """
        SELECT 
            COUNT(DISTINCT code) as total_holdings,
            SUM(shares * avg_cost) as total_cost,
            SUM(shares * current_price) as total_market_value,
            SUM(shares * (current_price - avg_cost)) as total_unrealized_pnl
        FROM portfolio_holdings
        WHERE shares > 0
    """
    summary = db.fetch_one(sql) or {}
    
    # Get cash balance
    cash_sql = "SELECT cash_balance FROM portfolio_cash WHERE id = 1"
    cash_result = db.fetch_one(cash_sql)
    cash_balance = cash_result.get("cash_balance", 0) if cash_result else 0
    
    total_market_value = summary.get("total_market_value") or 0
    total_cost = summary.get("total_cost") or 0
    total_unrealized_pnl = summary.get("total_unrealized_pnl") or 0
    
    total_assets = (total_market_value or 0) + cash_balance
    
    return {
        "total_holdings": summary.get("total_holdings") or 0,
        "total_market_value": float(total_market_value) if total_market_value else 0,
        "total_cost": float(total_cost) if total_cost else 0,
        "cash_balance": float(cash_balance),
        "total_assets": float(total_assets),
        "total_unrealized_pnl": float(total_unrealized_pnl) if total_unrealized_pnl else 0,
        "total_return_pct": (
            (float(total_unrealized_pnl) / float(total_cost) * 100)
            if total_cost and float(total_cost) > 0 else 0
        )
    }


@router.get("/holdings")
async def get_portfolio_holdings():
    """Get all portfolio holdings with current prices and P&L."""
    db = get_db()
    
    sql = """
        SELECT 
            ph.code,
            s.name,
            s.sector,
            ph.shares,
            ph.avg_cost,
            ph.current_price,
            ph.shares * ph.avg_cost as cost_basis,
            ph.shares * ph.current_price as market_value,
            ph.shares * (ph.current_price - ph.avg_cost) as unrealized_pnl,
            CASE 
                WHEN ph.avg_cost > 0 
                THEN ((ph.current_price - ph.avg_cost) / ph.avg_cost * 100)
                ELSE 0 
            END as return_pct,
            ph.last_updated
        FROM portfolio_holdings ph
        JOIN stocks s ON ph.code = s.code
        WHERE ph.shares > 0
        ORDER BY ph.shares * ph.current_price DESC
    """
    
    holdings = db.query(sql)
    
    # Convert decimal values to float for JSON serialization
    for holding in holdings:
        for key in ["avg_cost", "current_price", "cost_basis", "market_value", 
                    "unrealized_pnl", "return_pct"]:
            if holding.get(key) is not None:
                holding[key] = float(holding[key])
    
    return {"data": holdings}


@router.post("/trade")
async def execute_trade(trade: TradeRequest):
    """Execute a buy or sell trade."""
    db = get_db()
    
    # Validate action
    if trade.action not in ["buy", "sell"]:
        raise HTTPException(status_code=400, detail="Invalid action. Must be 'buy' or 'sell'")
    
    if trade.shares <= 0:
        raise HTTPException(status_code=400, detail="Shares must be positive")
    
    if trade.price <= 0:
        raise HTTPException(status_code=400, detail="Price must be positive")
    
    # Check if stock exists
    stock = db.fetch_one("SELECT code, name FROM stocks WHERE code = ?", (trade.code,))
    if not stock:
        raise HTTPException(status_code=404, detail=f"Stock {trade.code} not found")
    
    trade_amount = trade.shares * trade.price
    
    with db.transaction():
        if trade.action == "buy":
            # Check cash balance
            cash_result = db.fetch_one(
                "SELECT cash_balance FROM portfolio_cash WHERE id = 1"
            )
            cash_balance = cash_result.get("cash_balance", 0) if cash_result else 0
            
            if cash_balance < trade_amount:
                raise HTTPException(
                    status_code=400, 
                    detail=f"Insufficient cash. Required: {trade_amount}, Available: {cash_balance}"
                )
            
            # Update or insert holding
            existing = db.fetch_one(
                "SELECT shares, avg_cost FROM portfolio_holdings WHERE code = ?",
                (trade.code,)
            )
            
            if existing:
                # Update existing holding
                old_shares = existing["shares"]
                old_cost = existing["avg_cost"]
                new_shares = old_shares + trade.shares
                new_avg_cost = (old_shares * old_cost + trade_amount) / new_shares
                
                db.execute(
                    """UPDATE portfolio_holdings 
                       SET shares = ?, avg_cost = ?, last_updated = datetime('now')
                       WHERE code = ?""",
                    (new_shares, new_avg_cost, trade.code)
                )
            else:
                # Insert new holding
                db.execute(
                    """INSERT INTO portfolio_holdings 
                       (code, shares, avg_cost, current_price, last_updated)
                       VALUES (?, ?, ?, ?, datetime('now'))""",
                    (trade.code, trade.shares, trade.price, trade.price)
                )
            
            # Deduct cash
            db.execute(
                "UPDATE portfolio_cash SET cash_balance = cash_balance - ? WHERE id = 1",
                (trade_amount,)
            )
            
        else:  # sell
            # Check if holding exists and has enough shares
            holding = db.fetch_one(
                "SELECT shares FROM portfolio_holdings WHERE code = ?",
                (trade.code,)
            )
            
            if not holding or holding["shares"] < trade.shares:
                available = holding["shares"] if holding else 0
                raise HTTPException(
                    status_code=400,
                    detail=f"Insufficient shares. Required: {trade.shares}, Available: {available}"
                )
            
            # Update holding
            new_shares = holding["shares"] - trade.shares
            if new_shares > 0:
                db.execute(
                    """UPDATE portfolio_holdings 
                       SET shares = ?, last_updated = datetime('now')
                       WHERE code = ?""",
                    (new_shares, trade.code)
                )
            else:
                # Delete holding if no shares left
                db.execute(
                    "DELETE FROM portfolio_holdings WHERE code = ?",
                    (trade.code,)
                )
            
            # Add cash
            db.execute(
                "UPDATE portfolio_cash SET cash_balance = cash_balance + ? WHERE id = 1",
                (trade_amount,)
            )
        
        # Record trade history
        db.execute(
            """INSERT INTO trades 
               (code, action, shares, price, amount, trade_date)
               VALUES (?, ?, ?, ?, ?, datetime('now'))""",
            (trade.code, trade.action, trade.shares, trade.price, trade_amount)
        )
        
        trade_id = db.fetch_one("SELECT last_insert_rowid() as id")["id"]
    
    return {
        "success": True,
        "trade_id": trade_id,
        "code": trade.code,
        "action": trade.action,
        "shares": trade.shares,
        "price": trade.price,
        "amount": trade_amount
    }
