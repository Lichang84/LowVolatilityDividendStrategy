"""
股票筛选服务
"""
from typing import List, Dict, Optional
from core.db_adapter import get_db


class StockScreener:
    """股票筛选器"""
    
    def __init__(self):
        self.db = get_db()
    
    def screen(
        self,
        min_market_cap: Optional[float] = None,
        min_dividend_yield: Optional[float] = None,
        min_dividend_years: int = 3,
        state_owned_only: bool = False,
        limit: int = 100
    ) -> List[Dict]:
        """
        筛选符合条件的股票
        
        Args:
            min_market_cap: 最小市值（亿元）
            min_dividend_yield: 最小股息率
            min_dividend_years: 最少连续分红年数
            state_owned_only: 仅国企
            limit: 返回数量限制
        """
        conditions = ["1=1"]
        params = []
        
        if min_market_cap:
            conditions.append("market_cap >= ?")
            params.append(min_market_cap)
        
        if state_owned_only:
            conditions.append("is_state_owned = 1")
        
        # 基础筛选SQL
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
            HAVING dividend_years >= ?
            {f"AND avg_dividend_yield >= ?" if min_dividend_yield else ""}
            ORDER BY s.market_cap DESC
            LIMIT ?
        """
        
        params.append(min_dividend_years)
        if min_dividend_yield:
            params.append(min_dividend_yield)
        params.append(limit)
        
        return self.db.query(sql, tuple(params))
