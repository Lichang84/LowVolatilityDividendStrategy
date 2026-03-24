"""
财务健康度检查服务
"""
from typing import Dict, List, Optional
from dataclasses import dataclass
from core.db_adapter import get_db


@dataclass
class FinancialHealthCriteria:
    """财务健康度标准"""
    max_payout_ratio: float = 0.70
    min_fcf_coverage: float = 1.0
    max_net_debt_to_ebitda: float = 3.0
    min_dividend_cagr_3y: float = 0.0


class FinancialHealthChecker:
    """财务健康度检查器"""
    
    def __init__(self, criteria: Optional[FinancialHealthCriteria] = None):
        self.db = get_db()
        self.criteria = criteria or FinancialHealthCriteria()
    
    def check_sustainability(self, health_data: Dict) -> Dict:
        """
        检查股息可持续性
        
        Args:
            health_data: 财务健康度数据
        
        Returns:
            检查结果
        """
        checks = {
            'payout_ratio_ok': health_data.get('dividend_payout_ratio', 1) <= self.criteria.max_payout_ratio,
            'fcf_coverage_ok': health_data.get('fcf_coverage_ratio', 0) >= self.criteria.min_fcf_coverage,
            'debt_ok': health_data.get('net_debt_to_ebitda', 999) <= self.criteria.max_net_debt_to_ebitda,
            'growth_ok': health_data.get('dividend_cagr_3y', -1) >= self.criteria.min_dividend_cagr_3y,
        }
        
        is_sustainable = all(checks.values())
        
        return {
            'is_sustainable': is_sustainable,
            'checks': checks,
            'score': sum(checks.values()) / len(checks),
            'failed_checks': [k for k, v in checks.items() if not v]
        }
    
    def get_stock_health(self, code: str) -> Optional[Dict]:
        """获取股票财务健康度"""
        sql = """
            SELECT * FROM financial_health
            WHERE code = ?
            ORDER BY report_date DESC
            LIMIT 1
        """
        return self.db.fetch_one(sql, (code,))
    
    def update_stock_health(self, code: str, health_data: Dict) -> int:
        """更新股票财务健康度"""
        sql = """
            INSERT INTO financial_health (
                code, report_date, dividend_payout_ratio, fcf_coverage_ratio,
                net_debt_to_ebitda, interest_coverage, dividend_cagr_3y,
                roe_volatility, is_sustainable
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        result = self.check_sustainability(health_data)
        
        return self.db.execute(sql, (
            code,
            health_data.get('report_date'),
            health_data.get('dividend_payout_ratio'),
            health_data.get('fcf_coverage_ratio'),
            health_data.get('net_debt_to_ebitda'),
            health_data.get('interest_coverage'),
            health_data.get('dividend_cagr_3y'),
            health_data.get('roe_volatility'),
            result['is_sustainable']
        ))
