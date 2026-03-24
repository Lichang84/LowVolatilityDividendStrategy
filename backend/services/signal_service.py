"""
交易信号生成服务
"""
from typing import Dict, List, Optional
from datetime import datetime
from core.db_adapter import get_db
from core.technical_indicators import TechnicalIndicators


class SignalGenerator:
    """交易信号生成器"""
    
    def __init__(self):
        self.db = get_db()
        self.indicators = TechnicalIndicators()
    
    def detect_yuexiaxi(
        self,
        code: str,
        prices: List[float],
        volumes: List[float],
        dividend_yield: float,
        drawdown: float = 0.0
    ) -> Optional[Dict]:
        """
        检测月下吸信号

        条件：
        1. 股息率 >= 5%
        2. 股价回撤 > 40%
        3. MACD坑形态（二次金叉+绿柱递减+量能确认）
        4. BOLL下轨走平（最近3个月变动<3%）
        """
        # 基本条件检查
        if dividend_yield < 0.05:
            return None
        
        if drawdown < 0.40:
            return None
        
        # 技术指标检查
        if len(prices) < 60:
            return None
        
        # MACD坑检测
        macd_pit = self.indicators.detect_macd_pit(prices, volumes)
        if not macd_pit.get('detected'):
            return None
        
        # BOLL检查 - 必须下轨走平
        boll = self.indicators.calculate_boll(prices)
        if not boll:
            return None
        
        # 检查下轨走平（关键条件）
        if not boll.lower_flat and boll.lower_change_pct > 0.03:
            return None
        
        # 价格应在下轨附近
        if boll.position > 0.3:
            return None
        
        # 计算置信度
        confidence = self._calculate_yuexiaxi_confidence(
            dividend_yield, drawdown, macd_pit, boll
        )
        
        return {
            'code': code,
            'signal_type': '月下吸',
            'signal_subtype': '强烈' if dividend_yield >= 0.06 and drawdown > 0.50 else '普通',
            'signal_date': datetime.now().strftime('%Y-%m-%d'),
            'price_trigger': prices[-1],
            'target_weight': 0.05,
            'confidence': confidence,
            'technical_snapshot': {
                'macd': macd_pit,
                'boll': {
                    'upper': boll.upper,
                    'middle': boll.middle,
                    'lower': boll.lower,
                    'position': boll.position
                }
            },
            'is_active': True,
            'dividend_sustainability_check': True,
            'volume_confirm': macd_pit.get('volume_confirm', False)
        }
    
    def detect_longhuitou(
        self,
        code: str,
        prices: List[float],
        volumes: List[float],
        has_position: bool,
        weekly_prices: Optional[List[float]] = None,
        daily_rsi: Optional[float] = None
    ) -> Optional[Dict]:
        """
        检测龙回头信号
        
        条件：
        1. 已持有底仓
        2. 股价突破BOLL中轨且回踩 < 3%
        3. 周线MACD在零轴上方
        4. 日线RSI < 70
        """
        if not has_position:
            return None
        
        if len(prices) < 40:
            return None
        
        # BOLL检查
        boll = self.indicators.calculate_boll(prices)
        if not boll:
            return None
        
        # 价格应在中轨上方
        current_price = prices[-1]
        if current_price < boll.middle:
            return None
        
        # 检查回踩幅度
        pullback = (max(prices[-5:]) - current_price) / max(prices[-5:])
        if pullback > 0.03:
            return None
        
        # RSI检查
        if daily_rsi is None:
            rsi = self.indicators.calculate_rsi(prices)
            daily_rsi = rsi.value if rsi else 50
        
        if daily_rsi > 70:
            return None
        
        # 周线MACD检查
        if weekly_prices and len(weekly_prices) >= 20:
            weekly_macd = self.indicators.calculate_macd(weekly_prices)
            if weekly_macd and weekly_macd.dif < 0:
                return None
        
        confidence = self._calculate_longhuitou_confidence(
            boll, daily_rsi, pullback
        )
        
        return {
            'code': code,
            'signal_type': '龙回头',
            'signal_date': datetime.now().strftime('%Y-%m-%d'),
            'price_trigger': current_price,
            'target_weight': 0.03,
            'confidence': confidence,
            'technical_snapshot': {
                'boll': {
                    'upper': boll.upper,
                    'middle': boll.middle,
                    'lower': boll.lower
                },
                'rsi': daily_rsi
            },
            'is_active': True,
            'multi_timeframe_confirm': True
        }
    
    def detect_take_profit(
        self,
        code: str,
        current_dividend_yield: float,
        cost_dividend_yield: float,
        payout_ratio_trend: str = 'stable',
        fcf_negative: bool = False
    ) -> Optional[Dict]:
        """
        检测止盈卖出信号
        
        条件：
        1. 当前股息率 < 3.5%
        2. 或股息支付率连续上升
        3. 或自由现金流转负
        
        Returns:
            Signal dict or None
        """
        # 主信号：股息率下降至 < 3.5%
        if current_dividend_yield >= 0.035:
            return None
        
        # 辅助信号检查
        auxiliary_trigger = False
        reasons = []
        
        if payout_ratio_trend == 'rising':
            auxiliary_trigger = True
            reasons.append('股息支付率连续上升')
        
        if fcf_negative:
            auxiliary_trigger = True
            reasons.append('自由现金流转负')
        
        # 只有当主信号触发时才生成信号
        # （即使辅助信号触发，如果股息率还很高，也不卖出）
        signal_strength = 'weak'
        if current_dividend_yield < 0.03:
            signal_strength = 'strong'
        elif auxiliary_trigger:
            signal_strength = 'medium'
        
        return {
            'code': code,
            'signal_type': '止盈卖出',
            'signal_subtype': signal_strength,
            'signal_date': datetime.now().strftime('%Y-%m-%d'),
            'price_trigger': 0,  # 市价卖出
            'target_weight': 0,  # 清仓
            'confidence': 85 if signal_strength == 'strong' else 70,
            'technical_snapshot': {
                'current_dividend_yield': current_dividend_yield,
                'cost_dividend_yield': cost_dividend_yield,
                'payout_ratio_trend': payout_ratio_trend,
                'fcf_negative': fcf_negative,
                'reasons': reasons
            },
            'is_active': True,
            'dividend_sustainability_check': False
        }
    
    def detect_stop_loss(
        self,
        code: str,
        current_price: float,
        avg_cost: float,
        max_drawdown_limit: float = 0.15
    ) -> Optional[Dict]:
        """
        检测止损卖出信号
        
        条件：
        1. 股价从成本价下跌超过15%
        
        Returns:
            Signal dict or None
        """
        if avg_cost <= 0:
            return None
        
        drawdown = (current_price - avg_cost) / avg_cost
        
        if drawdown > -max_drawdown_limit:
            return None
        
        return {
            'code': code,
            'signal_type': '止损卖出',
            'signal_date': datetime.now().strftime('%Y-%m-%d'),
            'price_trigger': current_price,
            'target_weight': 0,  # 清仓
            'confidence': 90,
            'technical_snapshot': {
                'current_price': current_price,
                'avg_cost': avg_cost,
                'drawdown': drawdown,
                'max_drawdown_limit': max_drawdown_limit
            },
            'is_active': True
        }
    
    def _calculate_yuexiaxi_confidence(
        self,
        dividend_yield: float,
        drawdown: float,
        macd_pit: Dict,
        boll
    ) -> int:
        """计算月下吸信号置信度"""
        score = 50
        
        if dividend_yield >= 0.06:
            score += 15
        elif dividend_yield >= 0.055:
            score += 10
        else:
            score += 5
        
        if drawdown >= 0.50:
            score += 10
        elif drawdown >= 0.45:
            score += 5
        
        if macd_pit.get('volume_confirm'):
            score += 10
        
        if boll.position < 0.1:
            score += 10
        
        return min(score, 100)
    
    def _calculate_longhuitou_confidence(
        self,
        boll,
        rsi: float,
        pullback: float
    ) -> int:
        """计算龙回头信号置信度"""
        score = 60
        
        if 50 <= rsi <= 60:
            score += 15
        elif rsi < 50:
            score += 10
        
        if pullback < 0.02:
            score += 10
        
        boll_position = (boll.middle - boll.lower) / (boll.upper - boll.lower)
        if boll_position > 0.5:
            score += 10
        
        return min(score, 100)
    
    def save_signal(self, signal: Dict) -> int:
        """保存信号到数据库"""
        sql = """
            INSERT INTO signals (
                code, signal_type, signal_subtype, signal_date,
                price_trigger, target_weight, confidence,
                technical_snapshot, is_active, dividend_sustainability_check,
                multi_timeframe_confirm, volume_confirm
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        
        import json
        return self.db.insert(sql, (
            signal['code'],
            signal['signal_type'],
            signal.get('signal_subtype'),
            signal['signal_date'],
            signal['price_trigger'],
            signal['target_weight'],
            signal['confidence'],
            json.dumps(signal.get('technical_snapshot', {})),
            signal.get('is_active', True),
            signal.get('dividend_sustainability_check', True),
            signal.get('multi_timeframe_confirm', False),
            signal.get('volume_confirm', False)
        ))
