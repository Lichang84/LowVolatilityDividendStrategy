"""
Stocks API routes
"""
from fastapi import APIRouter, HTTPException
from typing import List, Optional
from core.db_adapter import get_db

router = APIRouter(prefix="/stocks", tags=["stocks"])


@router.get("/")
async def get_stocks(
    sector: Optional[str] = None,
    market: Optional[str] = None,
    search: Optional[str] = None,
    limit: int = 100,
    offset: int = 0
):
    """Get stock list with optional sector and market filters."""
    db = get_db()
    
    conditions = ["1=1"]
    params = []
    
    if sector:
        conditions.append("sector = ?")
        params.append(sector)
    
    if market:
        conditions.append("market = ?")
        params.append(market)
    
    if search:
        conditions.append("(code LIKE ? OR name LIKE ?)")
        search_pattern = f"%{search}%"
        params.extend([search_pattern, search_pattern])
    
    # Get total count
    count_sql = f"SELECT COUNT(*) as total FROM stocks WHERE {' AND '.join(conditions)}"
    count_result = db.fetch_one(count_sql, tuple(params))
    total = count_result.get("total", 0) if count_result else 0
    
    # Get stocks
    sql = f"""
        SELECT 
            s.code,
            s.name,
            s.market,
            s.sector,
            s.is_state_owned,
            s.market_cap,
            s.is_dividend_sustainable,
            AVG(d.dividend_yield) as avg_dividend_yield,
            COUNT(DISTINCT strftime('%Y', d.ex_date)) as dividend_years
        FROM stocks s
        LEFT JOIN dividends d ON s.code = d.code
        WHERE {' AND '.join(conditions)}
        GROUP BY s.code
        ORDER BY s.market_cap DESC
        LIMIT ? OFFSET ?
    """
    params.extend([limit, offset])
    
    stocks = db.query(sql, tuple(params))
    
    # Convert decimal values to float
    for stock in stocks:
        if stock.get("market_cap") is not None:
            stock["market_cap"] = float(stock["market_cap"])
        if stock.get("avg_dividend_yield") is not None:
            stock["avg_dividend_yield"] = float(stock["avg_dividend_yield"])
    
    return {
        "data": stocks,
        "total": total,
        "limit": limit,
        "offset": offset
    }


@router.get("/{code}")
async def get_stock_detail(code: str):
    """Get detailed information for a specific stock."""
    db = get_db()
    
    # Get stock basic info
    sql = """
        SELECT 
            s.code,
            s.name,
            s.market,
            s.sector,
            s.is_state_owned,
            s.market_cap,
            s.is_dividend_sustainable,
            s.created_at,
            s.updated_at
        FROM stocks s
        WHERE s.code = ?
    """
    stock = db.fetch_one(sql, (code,))
    
    if not stock:
        raise HTTPException(status_code=404, detail=f"Stock {code} not found")
    
    # Get dividend history summary
    dividend_sql = """
        SELECT 
            COUNT(*) as total_dividends,
            AVG(dividend_yield) as avg_yield,
            MIN(dividend_yield) as min_yield,
            MAX(dividend_yield) as max_yield,
            COUNT(DISTINCT strftime('%Y', ex_date)) as dividend_years
        FROM dividends
        WHERE code = ?
    """
    dividend_stats = db.fetch_one(dividend_sql, (code,)) or {}
    
    # Get latest price
    price_sql = """
        SELECT close, volume, trade_date
        FROM stock_prices
        WHERE code = ?
        ORDER BY trade_date DESC
        LIMIT 1
    """
    latest_price = db.fetch_one(price_sql, (code,))
    
    # Convert decimal values
    if stock.get("market_cap") is not None:
        stock["market_cap"] = float(stock["market_cap"])
    
    for key in ["avg_yield", "min_yield", "max_yield"]:
        if dividend_stats.get(key) is not None:
            dividend_stats[key] = float(dividend_stats[key])
    
    if latest_price:
        if latest_price.get("close") is not None:
            latest_price["close"] = float(latest_price["close"])
        if latest_price.get("volume") is not None:
            latest_price["volume"] = int(latest_price["volume"])
    
    return {
        "stock": stock,
        "dividend_stats": dividend_stats,
        "latest_price": latest_price
    }


@router.get("/{code}/prices")
async def get_stock_prices(
    code: str,
    period: str = "1y",
    limit: int = 252
):
    """Get price history for a specific stock."""
    db = get_db()
    
    # Check if stock exists
    stock = db.fetch_one("SELECT code FROM stocks WHERE code = ?", (code,))
    if not stock:
        raise HTTPException(status_code=404, detail=f"Stock {code} not found")
    
    # Map period to date filter
    period_days = {
        "1m": 30,
        "3m": 90,
        "6m": 180,
        "1y": 365,
        "2y": 730,
        "5y": 1825,
        "all": 36500  # ~100 years
    }
    
    days = period_days.get(period, 365)
    
    sql = """
        SELECT 
            trade_date,
            open,
            high,
            low,
            close,
            volume,
            ma5,
            ma20,
            ma60
        FROM stock_prices
        WHERE code = ? 
          AND trade_date >= date('now', '-{} days')
        ORDER BY trade_date DESC
        LIMIT ?
    """.format(days)
    
    prices = db.query(sql, (code, limit))
    
    # Convert decimal values to float
    numeric_fields = ["open", "high", "low", "close", "ma5", "ma20", "ma60"]
    for price in prices:
        for field in numeric_fields:
            if price.get(field) is not None:
                price[field] = float(price[field])
        if price.get("volume") is not None:
            price["volume"] = int(price["volume"])
    
    # Reverse to get chronological order
    prices.reverse()
    
    return {
        "code": code,
        "period": period,
        "data": prices
    }
