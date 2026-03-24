"""
技术指标计算模块
"""
import numpy as np
import pandas as pd
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass


@dataclass
class MACDResult:
    """MACD计算结果"""
    dif: float
    dea: float
    histogram: float
    golden_cross: bool  # 金叉
    death_cross: bool   # 死叉


@dataclass
class BOLLResult:
    """布林带计算结果"""
    upper: float
    middle: float
    lower: float
    bandwidth: float    # 带宽
    position: float     # 价格在布林带中的位置 (0-1)
    lower_flat: bool    # 下轨是否走平（最近3个月变动<3%）
    lower_change_pct: float  # 下轨变动百分比


@dataclass
class RSIResult:
    """RSI计算结果"""
    value: float
    overbought: bool    # 超买
    oversold: bool      # 超卖


class TechnicalIndicators:
    """技术指标计算器"""
    
    @staticmethod
    def calculate_macd(
        prices: List[float], 
        fast: int = 20, 
        slow: int = 40, 
        signal: int = 12
    ) -> Optional[MACDResult]:
        """
        计算MACD指标
        
        Args:
            prices: 价格列表
            fast: 快线周期
            slow: 慢线周期
            signal: 信号线周期
        
        Returns:
            MACDResult or None if insufficient data
        """
        if len(prices) < slow + signal:
            return None
        
        prices_array = np.array(prices)
        
        # 计算EMA
        ema_fast = TechnicalIndicators._calculate_ema(prices_array, fast)
        ema_slow = TechnicalIndicators._calculate_ema(prices_array, slow)
        
        # DIF = EMA(fast) - EMA(slow)
        dif = ema_fast[-1] - ema_slow[-1]
        
        # DEA = EMA(DIF, signal)
        dif_series = ema_fast - ema_slow
        dea = TechnicalIndicators._calculate_ema(dif_series, signal)[-1]
        
        # MACD柱状图 = 2 * (DIF - DEA)
        histogram = 2 * (dif - dea)
        
        # 判断金叉死叉
        golden_cross = dif_series[-1] > dea and dif_series[-2] <= TechnicalIndicators._calculate_ema(dif_series[:-1], signal)[-1] if len(dif_series) > 1 else False
        death_cross = dif_series[-1] < dea and dif_series[-2] >= TechnicalIndicators._calculate_ema(dif_series[:-1], signal)[-1] if len(dif_series) > 1 else False
        
        return MACDResult(
            dif=round(dif, 4),
            dea=round(dea, 4),
            histogram=round(histogram, 4),
            golden_cross=golden_cross,
            death_cross=death_cross
        )
    
    @staticmethod
    def _calculate_ema(prices: np.ndarray, period: int) -> np.ndarray:
        """计算EMA"""
        multiplier = 2 / (period + 1)
        ema = np.zeros_like(prices)
        ema[0] = prices[0]
        
        for i in range(1, len(prices)):
            ema[i] = (prices[i] - ema[i-1]) * multiplier + ema[i-1]
        
        return ema
    
    @staticmethod
    def calculate_boll(
        prices: List[float],
        period: int = 20,
        std_dev: float = 2.0,
        flat_threshold: float = 0.03
    ) -> Optional[BOLLResult]:
        """
        计算布林带
        
        Args:
            prices: 价格列表
            period: 周期
            std_dev: 标准差倍数
            flat_threshold: 下轨走平阈值（变动百分比）
        
        Returns:
            BOLLResult or None if insufficient data
        """
        if len(prices) < period:
            return None
        
        prices_array = np.array(prices[-period:])
        
        # 中轨 = N日移动平均线
        middle = float(np.mean(prices_array))
        
        # 标准差
        std = float(np.std(prices_array))
        
        # 上轨和下轨
        upper = middle + std_dev * std
        lower = middle - std_dev * std
        
        # 带宽
        bandwidth = (upper - lower) / middle if middle != 0 else 0
        
        # 价格在布林带中的位置
        current_price = prices[-1]
        if upper != lower:
            position = (current_price - lower) / (upper - lower)
        else:
            position = 0.5
        
        # 检测下轨走平（最近3个月变动<3%）
        # 需要至少3个月的数据（约63个交易日）
        lower_flat = False
        lower_change_pct = 0.0
        
        if len(prices) >= period + 63:
            # 计算最近3个月的BOLL下轨
            lower_3m_ago = float(np.mean(prices[-period-63:-63]) - std_dev * np.std(prices[-period-63:-63]))
            lower_change_pct = abs(lower - lower_3m_ago) / lower_3m_ago if lower_3m_ago != 0 else 0
            lower_flat = lower_change_pct < flat_threshold
        
        return BOLLResult(
            upper=round(upper, 4),
            middle=round(middle, 4),
            lower=round(lower, 4),
            bandwidth=round(bandwidth, 4),
            position=round(position, 4),
            lower_flat=lower_flat,
            lower_change_pct=round(lower_change_pct, 4)
        )
    
    @staticmethod
    def calculate_rsi(prices: List[float], period: int = 14) -> Optional[RSIResult]:
        """
        计算RSI
        
        Args:
            prices: 价格列表
            period: 周期
        
        Returns:
            RSIResult or None if insufficient data
        """
        if len(prices) < period + 1:
            return None
        
        prices_array = np.array(prices)
        
        # 计算价格变化
        deltas = np.diff(prices_array)
        
        # 分离上涨和下跌
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)
        
        # 计算平均上涨和下跌
        avg_gain = np.mean(gains[-period:])
        avg_loss = np.mean(losses[-period:])
        
        rsi_val = 100 if avg_loss == 0 else 100 - (100 / (1 + avg_gain / avg_loss))
        
        return RSIResult(
            value=round(rsi_val, 2),
            overbought=rsi_val > 70,
            oversold=rsi_val < 30
        )
    
    @staticmethod
    def detect_macd_pit(
        prices: List[float],
        volumes: List[float],
        fast: int = 20,
        slow: int = 40,
        signal: int = 12
    ) -> Dict:
        """
        检测MACD坑形态
        
        判定条件：
        1. DIF在零轴下方形成二次金叉
        2. 第二次金叉位置高于第一次
        3. 两次金叉之间绿柱面积连续3根递减
        4. 第二次金叉时成交量 > 20日均量 x 1.2
        
        Args:
            prices: 价格列表
            volumes: 成交量列表
            fast, slow, signal: MACD参数
        
        Returns:
            Dict with detection result
        """
        if len(prices) < slow + signal + 10:
            return {'detected': False, 'reason': 'Insufficient data'}
        
        prices_array = np.array(prices)
        
        # 计算MACD
        ema_fast = TechnicalIndicators._calculate_ema(prices_array, fast)
        ema_slow = TechnicalIndicators._calculate_ema(prices_array, slow)
        dif_series = ema_fast - ema_slow
        
        # 计算DEA
        dea_series = np.array([
            TechnicalIndicators._calculate_ema(dif_series[:i+1], signal)[-1]
            if i >= signal - 1 else dif_series[i]
            for i in range(len(dif_series))
        ])
        
        # 计算柱状图
        histogram_series = 2 * (dif_series - dea_series)
        
        # 找金叉点 (DIF上穿DEA)
        golden_crosses = []
        for i in range(1, len(dif_series)):
            if dif_series[i] > dea_series[i] and dif_series[i-1] <= dea_series[i-1]:
                golden_crosses.append({
                    'index': i,
                    'dif': dif_series[i],
                    'price': prices[i],
                    'histogram': histogram_series[i]
                })
        
        # 需要至少2个金叉
        if len(golden_crosses) < 2:
            return {'detected': False, 'reason': 'Need at least 2 golden crosses'}
        
        # 检查最近的两个金叉
        cross2 = golden_crosses[-1]  # 第二次金叉
        cross1 = golden_crosses[-2]  # 第一次金叉
        
        # 条件1: 两次金叉都在零轴下方
        if cross1['dif'] >= 0 or cross2['dif'] >= 0:
            return {'detected': False, 'reason': 'Crosses not below zero line'}
        
        # 条件2: 第二次金叉位置高于第一次
        if cross2['dif'] <= cross1['dif']:
            return {'detected': False, 'reason': 'Second cross not higher than first'}
        
        # 条件3: 两次金叉之间绿柱面积连续3根递减
        start_idx = cross1['index']
        end_idx = cross2['index']
        
        if end_idx - start_idx < 4:
            return {'detected': False, 'reason': 'Insufficient bars between crosses'}
        
        # 检查绿柱递减
        green_bars = histogram_series[start_idx:end_idx]
        decreasing_count = 0
        for i in range(len(green_bars) - 1):
            if green_bars[i] < 0 and green_bars[i+1] < 0 and green_bars[i+1] > green_bars[i]:
                decreasing_count += 1
            else:
                decreasing_count = 0
            
            if decreasing_count >= 3:
                break
        
        if decreasing_count < 3:
            return {'detected': False, 'reason': 'Green bars not decreasing for 3 periods'}
        
        # 条件4: 第二次金叉时成交量 > 20日均量 x 1.2
        if len(volumes) >= 20:
            avg_volume_20 = np.mean(volumes[-20:])
            current_volume = volumes[cross2['index']]
            volume_confirm = current_volume > avg_volume_20 * 1.2
        else:
            volume_confirm = False
        
        return {
            'detected': True,
            'cross1': cross1,
            'cross2': cross2,
            'volume_confirm': volume_confirm,
            'current_volume': volumes[cross2['index']] if len(volumes) > cross2['index'] else 0,
            'avg_volume_20': np.mean(volumes[-20:]) if len(volumes) >= 20 else 0
        }
    
    @staticmethod
    def calculate_all(
        prices: List[float],
        volumes: List[float],
        macd_params: Tuple[int, int, int] = (20, 40, 12),
        boll_params: Tuple[int, float] = (20, 2.0),
        rsi_period: int = 14
    ) -> Dict:
        """
        计算所有技术指标
        
        Returns:
            Dict with all indicators
        """
        macd = TechnicalIndicators.calculate_macd(prices, *macd_params)
        boll = TechnicalIndicators.calculate_boll(prices, *boll_params)
        rsi = TechnicalIndicators.calculate_rsi(prices, rsi_period)
        macd_pit = TechnicalIndicators.detect_macd_pit(prices, volumes, *macd_params)
        
        return {
            'macd': macd,
            'boll': boll,
            'rsi': rsi,
            'macd_pit': macd_pit
        }
