"""
单元测试 - 技术指标计算
"""
import pytest
import numpy as np
from core.technical_indicators import TechnicalIndicators, MACDResult, BOLLResult, RSIResult


class TestMACD:
    """测试MACD指标计算"""
    
    def test_calculate_macd_basic(self):
        """测试基本MACD计算"""
        # 生成测试数据：上升趋势
        prices = [100 + i * 0.5 for i in range(100)]
        
        result = TechnicalIndicators.calculate_macd(prices)
        
        assert result is not None
        assert isinstance(result, MACDResult)
        assert isinstance(result.dif, (float, np.floating))
        assert isinstance(result.dea, (float, np.floating))
        assert isinstance(result.histogram, (float, np.floating))
        assert result.golden_cross in [True, False]
        assert result.death_cross in [True, False]
    
    def test_calculate_macd_insufficient_data(self):
        """测试数据不足时返回None"""
        prices = [100] * 50  # 少于60个数据点
        
        result = TechnicalIndicators.calculate_macd(prices)
        
        assert result is None
    
    def test_macd_golden_cross_detection(self):
        """测试金叉检测"""
        # 模拟金叉形态：DIF从下向上穿过DEA
        prices = []
        # 先下跌
        for i in range(60):
            prices.append(100 - i * 0.3)
        # 再上涨形成金叉
        for i in range(20):
            prices.append(82 + i * 0.5)
        
        result = TechnicalIndicators.calculate_macd(prices)
        
        assert result is not None
        # 在上涨趋势中应该有金叉
        assert result.dif > result.dea  # DIF在DEA上方
    
    def test_macd_parameters(self):
        """测试不同参数"""
        prices = [100 + np.sin(i/10) * 5 for i in range(100)]
        
        # 默认参数
        result1 = TechnicalIndicators.calculate_macd(prices)
        # 自定义参数
        result2 = TechnicalIndicators.calculate_macd(prices, fast=12, slow=26, signal=9)
        
        assert result1 is not None
        assert result2 is not None
        # 不同参数应该产生不同结果
        assert result1.dif != result2.dif


class TestBOLL:
    """测试布林带计算"""
    
    def test_calculate_boll_basic(self):
        """测试基本BOLL计算"""
        # 生成测试数据
        prices = [100 + np.sin(i/5) * 5 for i in range(30)]
        
        result = TechnicalIndicators.calculate_boll(prices)
        
        assert result is not None
        assert isinstance(result, BOLLResult)
        assert result.upper > result.middle  # 上轨 > 中轨
        assert result.middle > result.lower  # 中轨 > 下轨
        assert 0 <= result.position <= 1     # 位置在0-1之间
    
    def test_calculate_boll_insufficient_data(self):
        """测试数据不足时返回None"""
        prices = [100] * 10
        
        result = TechnicalIndicators.calculate_boll(prices)
        
        assert result is None
    
    def test_boll_position_calculation(self):
        """测试BOLL位置计算"""
        # 价格在布林带中轨
        prices = [100] * 30
        
        result = TechnicalIndicators.calculate_boll(prices)
        
        assert result is not None
        assert result.position == 0.5  # 价格在中轨，位置应为0.5
    
    def test_boll_flat_detection(self):
        """测试下轨走平检测"""
        # 生成平缓数据（下轨应该走平）
        prices = []
        for i in range(100):
            prices.append(100 + np.sin(i/20) * 2)
        
        result = TechnicalIndicators.calculate_boll(prices)
        
        assert result is not None
        assert hasattr(result, 'lower_flat')
        assert hasattr(result, 'lower_change_pct')


class TestRSI:
    """测试RSI指标计算"""
    
    def test_calculate_rsi_basic(self):
        """测试基本RSI计算"""
        # 生成测试数据
        prices = [100 + i * 0.5 for i in range(20)]
        
        result = TechnicalIndicators.calculate_rsi(prices)
        
        assert result is not None
        assert isinstance(result, RSIResult)
        assert 0 <= result.value <= 100
        assert isinstance(result.overbought, bool)
        assert isinstance(result.oversold, bool)
    
    def test_calculate_rsi_insufficient_data(self):
        """测试数据不足时返回None"""
        prices = [100] * 10
        
        result = TechnicalIndicators.calculate_rsi(prices)
        
        assert result is None
    
    def test_rsi_overbought(self):
        """测试超买检测"""
        # 连续上涨，RSI应该超买
        prices = [100]
        for i in range(20):
            prices.append(prices[-1] * 1.05)  # 每天涨5%
        
        result = TechnicalIndicators.calculate_rsi(prices)
        
        assert result is not None
        assert result.value > 70
        assert result.overbought is True
    
    def test_rsi_oversold(self):
        """测试超卖检测"""
        # 连续下跌，RSI应该超卖
        prices = [100]
        for i in range(20):
            prices.append(prices[-1] * 0.95)  # 每天跌5%
        
        result = TechnicalIndicators.calculate_rsi(prices)
        
        assert result is not None
        assert result.value < 30
        assert result.oversold == True


class TestMACDPit:
    """测试MACD坑形态检测"""
    
    def test_detect_macd_pit_basic(self):
        """测试基本MACD坑检测"""
        # 生成符合MACD坑形态的数据
        prices = []
        volumes = []
        
        # 下跌趋势
        for i in range(60):
            prices.append(100 - i * 0.5)
            volumes.append(1000000)
        
        result = TechnicalIndicators.detect_macd_pit(prices, volumes)
        
        assert isinstance(result, dict)
        assert 'detected' in result
    
    def test_detect_macd_pit_insufficient_data(self):
        """测试数据不足"""
        prices = [100] * 50
        volumes = [1000000] * 50
        
        result = TechnicalIndicators.detect_macd_pit(prices, volumes)
        
        assert result['detected'] is False


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
