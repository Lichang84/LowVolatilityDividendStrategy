"""
行业权重控制服务
"""
from typing import Dict, List, Optional
from dataclasses import dataclass
from core.db_adapter import get_db


@dataclass
class IndustryWeightLimits:
    """行业权重限制配置"""
    single_industry_max: float = 0.30  # 单一行业最大30%
    top3_industries_max: float = 0.60  # 前三大行业合计最大60%
    top5_stocks_max: float = 0.40      # 前五大个股合计最大40%


class IndustryWeightController:
    """行业权重控制器"""
    
    def __init__(self, limits: Optional[IndustryWeightLimits] = None):
        self.db = get_db()
        self.limits = limits or IndustryWeightLimits()
    
    def calculate_industry_weights(self, portfolio_code: str = 'default') -> List[Dict]:
        """
        计算当前投资组合的行业权重分布
        
        Returns:
            List of dict with industry, weight, stock_count, is_compliant
        """
        sql = """
            SELECT 
                s.sector as industry,
                SUM(p.market_value) as total_value,
                COUNT(*) as stock_count,
                SUM(p.market_value) / (SELECT SUM(market_value) FROM portfolio) as weight
            FROM portfolio p
            JOIN stocks s ON p.code = s.code
            WHERE s.sector IS NOT NULL
            GROUP BY s.sector
            ORDER BY total_value DESC
        """
        
        results = self.db.query(sql)
        
        # 添加合规性检查
        total_weight = 0
        for i, row in enumerate(results):
            weight = row.get('weight', 0) or 0
            total_weight += weight
            
            # 检查单一行业限制
            is_compliant = weight <= self.limits.single_industry_max
            
            # 检查前三大行业限制
            if i < 3:
                top3_weight = sum(r.get('weight', 0) or 0 for r in results[:3])
                if top3_weight > self.limits.top3_industries_max:
                    is_compliant = False
            
            row['is_compliant'] = is_compliant
            row['weight_pct'] = round(weight * 100, 2)
        
        return results
    
    def check_concentration_risk(self) -> Dict:
        """
        检查集中度风险
        
        Returns:
            Dict with risk assessment
        """
        # 获取前五大个股权重
        sql = """
            SELECT 
                p.code,
                s.name,
                s.sector,
                p.market_value,
                p.market_value / (SELECT SUM(market_value) FROM portfolio) as weight
            FROM portfolio p
            JOIN stocks s ON p.code = s.code
            ORDER BY p.market_value DESC
            LIMIT 5
        """
        
        top5_stocks = self.db.query(sql)
        top5_weight = sum(s.get('weight', 0) or 0 for s in top5_stocks)
        
        # 获取行业权重
        industry_weights = self.calculate_industry_weights()
        
        # 检查各项限制
        violations = []
        
        # 检查单一行业
        for ind in industry_weights:
            if ind['weight'] > self.limits.single_industry_max:
                violations.append({
                    'type': 'single_industry',
                    'industry': ind['industry'],
                    'current': round(ind['weight'] * 100, 2),
                    'limit': self.limits.single_industry_max * 100,
                    'message': f"行业 {ind['industry']} 权重 {ind['weight_pct']}% 超过限制 {self.limits.single_industry_max * 100}%"
                })
        
        # 检查前三大行业
        top3_weight = sum(r.get('weight', 0) or 0 for r in industry_weights[:3])
        if top3_weight > self.limits.top3_industries_max:
            violations.append({
                'type': 'top3_industries',
                'current': round(top3_weight * 100, 2),
                'limit': self.limits.top3_industries_max * 100,
                'message': f"前三大行业合计权重 {round(top3_weight * 100, 2)}% 超过限制 {self.limits.top3_industries_max * 100}%"
            })
        
        # 检查前五大个股
        if top5_weight > self.limits.top5_stocks_max:
            violations.append({
                'type': 'top5_stocks',
                'current': round(top5_weight * 100, 2),
                'limit': self.limits.top5_stocks_max * 100,
                'message': f"前五大个股合计权重 {round(top5_weight * 100, 2)}% 超过限制 {self.limits.top5_stocks_max * 100}%"
            })
        
        return {
            'is_compliant': len(violations) == 0,
            'violations': violations,
            'top5_stocks': [
                {
                    'code': s['code'],
                    'name': s['name'],
                    'sector': s['sector'],
                    'weight_pct': round((s.get('weight', 0) or 0) * 100, 2)
                }
                for s in top5_stocks
            ],
            'industry_weights': industry_weights[:5]  # 前五大行业
        }
    
    def get_buy_recommendations(self, new_stock_code: str, new_stock_sector: str, 
                               proposed_weight: float) -> Dict:
        """
        获取买入建议，检查是否会违反行业权重限制
        
        Args:
            new_stock_code: 新股票代码
            new_stock_sector: 新股票行业
            proposed_weight: 建议买入权重
        
        Returns:
            Dict with recommendation and warnings
        """
        # 获取当前行业权重
        current_weights = self.calculate_industry_weights()
        
        # 查找当前行业权重
        current_industry_weight = 0
        for w in current_weights:
            if w['industry'] == new_stock_sector:
                current_industry_weight = w.get('weight', 0) or 0
                break
        
        # 计算买入后的权重
        new_industry_weight = current_industry_weight + proposed_weight
        
        warnings = []
        is_allowed = True
        
        # 检查单一行业限制
        if new_industry_weight > self.limits.single_industry_max:
            warnings.append({
                'type': 'single_industry_limit',
                'severity': 'high',
                'message': f"买入后将导致 {new_stock_sector} 行业权重达到 {round(new_industry_weight * 100, 2)}%，"
                          f"超过限制 {self.limits.single_industry_max * 100}%",
                'current': round(current_industry_weight * 100, 2),
                'after_buy': round(new_industry_weight * 100, 2),
                'limit': self.limits.single_industry_max * 100
            })
            is_allowed = False
        
        # 检查前三大行业限制
        # 重新计算前三大行业权重
        sorted_weights = sorted(current_weights, key=lambda x: x.get('weight', 0) or 0, reverse=True)
        top3_current = sum(w.get('weight', 0) or 0 for w in sorted_weights[:3])
        
        # 如果新股票属于前三大行业之一，需要重新计算
        if new_stock_sector in [w['industry'] for w in sorted_weights[:3]]:
            top3_after = top3_current + proposed_weight
        else:
            # 如果不属于前三大，可能需要替换掉第三大的位置
            if new_industry_weight > (sorted_weights[2].get('weight', 0) or 0):
                top3_after = top3_current - (sorted_weights[2].get('weight', 0) or 0) + new_industry_weight
            else:
                top3_after = top3_current
        
        if top3_after > self.limits.top3_industries_max:
            warnings.append({
                'type': 'top3_industries_limit',
                'severity': 'medium',
                'message': f"买入后将导致前三大行业合计权重达到 {round(top3_after * 100, 2)}%，"
                          f"超过限制 {self.limits.top3_industries_max * 100}%",
                'current': round(top3_current * 100, 2),
                'after_buy': round(top3_after * 100, 2),
                'limit': self.limits.top3_industries_max * 100
            })
        
        return {
            'is_allowed': is_allowed,
            'warnings': warnings,
            'recommendation': 'allow' if is_allowed else 'reject',
            'max_allowed_weight': self.limits.single_industry_max - current_industry_weight
        }
    
    def save_industry_weights(self, date: str = None) -> int:
        """
        保存行业权重历史记录
        
        Args:
            date: 日期，默认为今天
        
        Returns:
            插入的记录数
        """
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')
        
        weights = self.calculate_industry_weights()
        
        records = []
        for w in weights:
            records.append((
                date,
                w['industry'],
                w.get('weight', 0) or 0,
                w.get('stock_count', 0),
                w.get('is_compliant', True),
                None if w.get('is_compliant', True) else 'Exceeds single industry limit'
            ))
        
        sql = """
            INSERT OR REPLACE INTO industry_weights 
            (date, industry, total_weight, stock_count, is_compliant, violations)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        
        return self.db.execute_many(sql, records)


# 导入datetime用于save_industry_weights
from datetime import datetime
