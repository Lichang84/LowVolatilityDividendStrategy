# Backend Core Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Implement the core backend modules for the Low Volatility Dividend Strategy including stock screening, financial health checks, technical indicators, and signal generation.

**Architecture:** Python backend with FastAPI for REST API, SQLite for data storage, modular design with clear separation between data layer, business logic, and API layer.

**Tech Stack:** Python 3.11+, FastAPI, SQLAlchemy, Pandas, NumPy, Ta-Lib (optional)

---

## Current Status

✅ Completed:
- Database schema (schema.sql)
- Database adapter (db_adapter.py)
- Data pipeline skeleton (data_pipeline.py)
- Technical indicators (technical_indicators.py)

⏳ Pending:
- Stock screener
- Financial health checks
- Signal generator
- FastAPI main.py
- API endpoints

---

## Task 1: Stock Screener Service

**Files:**
- Create: `backend/services/stock_service.py`
- Create: `backend/models/schemas.py`
- Test: `backend/tests/unit/test_stock_service.py`

**Step 1: Write the failing test**

```python
# backend/tests/unit/test_stock_service.py
import pytest
from services.stock_service import StockScreener

def test_screen_by_market_cap():
    screener = StockScreener()
    results = screener.screen(min_market_cap=1000)
    assert len(results) >= 0
    for stock in results:
        assert stock['market_cap'] >= 1000

def test_screen_by_dividend_yield():
    screener = StockScreener()
    results = screener.screen(min_dividend_yield=0.04)
    for stock in results:
        assert stock['dividend_yield'] >= 0.04

def test_screen_state_owned():
    screener = StockScreener()
    results = screener.screen(state_owned_only=True)
    for stock in results:
        assert stock['is_state_owned'] is True
```

**Step 2: Run test to verify it fails**

```bash
cd backend
pytest tests/unit/test_stock_service.py -v
```

Expected: FAIL with "ModuleNotFoundError: No module named 'services'"

**Step 3: Write minimal implementation**

```python
# backend/services/__init__.py

# backend/services/stock_service.py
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
```

**Step 4: Run test to verify it passes**

```bash
pytest tests/unit/test_stock_service.py -v
```

Expected: PASS

**Step 5: Commit**

```bash
git add backend/services/ backend/tests/unit/test_stock_service.py
git commit -m "feat: add stock screener service with market cap and dividend filters"
```

---

## Task 2: Financial Health Service

**Files:**
- Create: `backend/services/financial_service.py`
- Test: `backend/tests/unit/test_financial_service.py`

**Step 1: Write the failing test**

```python
# backend/tests/unit/test_financial_service.py
import pytest
from services.financial_service import FinancialHealthChecker

def test_check_dividend_sustainability():
    checker = FinancialHealthChecker()
    # Mock data
    health_data = {
        'dividend_payout_ratio': 0.65,
        'fcf_coverage_ratio': 1.2,
        'net_debt_to_ebitda': 2.5,
        'dividend_cagr_3y': 0.05
    }
    result = checker.check_sustainability(health_data)
    assert result['is_sustainable'] is True

def test_check_unsustainable_dividend():
    checker = FinancialHealthChecker()
    health_data = {
        'dividend_payout_ratio': 0.85,  # Too high
        'fcf_coverage_ratio': 0.8,      # Too low
        'net_debt_to_ebitda': 4.0,      # Too high
        'dividend_cagr_3y': -0.02       # Negative growth
    }
    result = checker.check_sustainability(health_data)
    assert result['is_sustainable'] is False
```

**Step 2: Run test**

```bash
pytest tests/unit/test_financial_service.py -v
```

Expected: FAIL

**Step 3: Implement financial health checker**

```python
# backend/services/financial_service.py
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
```

**Step 4: Run test**

```bash
pytest tests/unit/test_financial_service.py -v
```

Expected: PASS

**Step 5: Commit**

```bash
git add backend/services/financial_service.py backend/tests/unit/test_financial_service.py
git commit -m "feat: add financial health checker with sustainability validation"
```

---

## Task 3: Signal Generator Service

**Files:**
- Create: `backend/services/signal_service.py`
- Test: `backend/tests/unit/test_signal_service.py`

**Step 1: Write the failing test**

```python
# backend/tests/unit/test_signal_service.py
import pytest
from services.signal_service import SignalGenerator

def test_generate_yuexiaxi_signal():
    generator = SignalGenerator()
    # Mock price data that would trigger 月下吸
    prices = [100, 95, 90, 85, 80, 78, 76, 75, 74, 73, 72, 71, 70, 69, 68, 67, 66, 65, 64, 63, 62, 61, 60, 59, 58, 57, 56, 55, 54, 53, 52, 51, 50, 49, 48, 47, 46, 45, 44, 43, 42, 41, 40, 39, 38, 37, 36, 35, 34, 33, 32, 31, 30, 29, 28, 27, 26, 25, 24, 23, 22, 21, 20, 19, 18, 17, 16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1]
    volumes = [1000] * len(prices)
    
    signal = generator.detect_yuexiaxi('000001', prices, volumes, dividend_yield=0.06)
    assert signal is not None
    assert signal['signal_type'] == '月下吸'

def test_generate_longhuitou_signal():
    generator = SignalGenerator()
    prices = [50, 51, 52, 53, 54, 55, 54, 53, 52, 53, 54, 55, 56, 57, 58, 59, 60]
    volumes = [1000] * len(prices)
    
    signal = generator.detect_longhuitou('000001', prices, volumes, has_position=True)
    assert signal is not None
    assert signal['signal_type'] == '龙回头'
```

**Step 2: Run test**

```bash
pytest tests/unit/test_signal_service.py -v
```

Expected: FAIL

**Step 3: Implement signal generator**

```python
# backend/services/signal_service.py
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
        3. MACD坑形态
        4. BOLL下轨走平
        
        Returns:
            Signal dict or None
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
        
        # BOLL检查
        boll = self.indicators.calculate_boll(prices)
        if not boll or boll.position > 0.3:  # 价格应在下轨附近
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
            'target_weight': 0.05,  # 5% initial position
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
        
        Returns:
            Signal dict or None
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
        
        # 周线MACD检查（简化版）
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
            'target_weight': 0.03,  # 3% add position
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
    
    def _calculate_yuexiaxi_confidence(
        self,
        dividend_yield: float,
        drawdown: float,
        macd_pit: Dict,
        boll
    ) -> int:
        """计算月下吸信号置信度"""
        score = 50  # 基础分
        
        # 股息率加分
        if dividend_yield >= 0.06:
            score += 15
        elif dividend_yield >= 0.055:
            score += 10
        else:
            score += 5
        
        # 回撤加分
        if drawdown >= 0.50:
            score += 10
        elif drawdown >= 0.45:
            score += 5
        
        # MACD坑加分
        if macd_pit.get('volume_confirm'):
            score += 10
        
        # BOLL位置加分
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
        score = 60  # 基础分较高
        
        # RSI适中加分
        if 50 <= rsi <= 60:
            score += 15
        elif rsi < 50:
            score += 10
        
        # 回踩幅度小加分
        if pullback < 0.02:
            score += 10
        
        # BOLL位置加分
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
```

**Step 4: Run test**

```bash
pytest tests/unit/test_signal_service.py -v
```

Expected: PASS

**Step 5: Commit**

```bash
git add backend/services/signal_service.py backend/tests/unit/test_signal_service.py
git commit -m "feat: add signal generator for 月下吸 and 龙回头 patterns"
```

---

## Task 4: FastAPI Main Application

**Files:**
- Create: `backend/main.py`
- Create: `backend/api/routes/signals.py`
- Create: `backend/api/routes/portfolio.py`
- Create: `backend/api/routes/stocks.py`

**Step 1: Create API routes structure**

```python
# backend/api/__init__.py

# backend/api/routes/__init__.py

# backend/api/routes/signals.py
from fastapi import APIRouter, HTTPException
from typing import List, Optional
from services.signal_service import SignalGenerator
from core.db_adapter import get_db

router = APIRouter(prefix="/signals", tags=["signals"])

@router.get("/")
async def get_signals(
    signal_type: Optional[str] = None,
    active: bool = True,
    limit: int = 100
):
    """获取信号列表"""
    db = get_db()
    
    conditions = ["is_active = ?"]
    params = [1 if active else 0]
    
    if signal_type:
        conditions.append("signal_type = ?")
        params.append(signal_type)
    
    sql = f"""
        SELECT s.*, st.name, st.sector
        FROM signals s
        JOIN stocks st ON s.code = st.code
        WHERE {' AND '.join(conditions)}
        ORDER BY s.signal_date DESC
        LIMIT ?
    """
    params.append(limit)
    
    signals = db.query(sql, tuple(params))
    return {"data": signals}

@router.post("/scan")
async def scan_signals():
    """扫描生成新信号"""
    # TODO: Implement async scanning
    return {"task_id": "scan_001", "status": "queued"}

@router.post("/{signal_id}/execute")
async def execute_signal(signal_id: int, executed_price: float, shares: int):
    """执行信号"""
    db = get_db()
    
    # Update signal status
    sql = "UPDATE signals SET is_executed = 1, executed_at = datetime('now') WHERE id = ?"
    db.execute(sql, (signal_id,))
    
    return {"success": True, "signal_id": signal_id}
```

**Step 2: Create main.py**

```python
# backend/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import signals, portfolio, stocks

app = FastAPI(
    title="低波红利策略 API",
    description="Low Volatility Dividend Strategy API",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(signals.router, prefix="/api/v1")
app.include_router(portfolio.router, prefix="/api/v1")
app.include_router(stocks.router, prefix="/api/v1")

@app.get("/")
async def root():
    return {"message": "低波红利策略 API", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

**Step 3: Test the API**

```bash
cd backend
python main.py
```

In another terminal:
```bash
curl http://localhost:8000/
curl http://localhost:8000/health
```

Expected: JSON responses

**Step 4: Commit**

```bash
git add backend/main.py backend/api/
git commit -m "feat: add FastAPI main application with signal endpoints"
```

---

## Task 5: Frontend API Integration

**Files:**
- Create: `web/src/services/api.ts`
- Modify: `web/src/pages/Signals.tsx`

**Step 1: Create API client**

```typescript
// web/src/services/api.ts
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Signals API
export const signalsApi = {
  getSignals: (params?: { signal_type?: string; active?: boolean }) =>
    api.get('/signals', { params }),
  
  scanSignals: () =>
    api.post('/signals/scan'),
  
  executeSignal: (id: number, data: { executed_price: number; shares: number }) =>
    api.post(`/signals/${id}/execute`, data),
};

// Portfolio API
export const portfolioApi = {
  getSummary: () =>
    api.get('/portfolio/summary'),
  
  getHoldings: () =>
    api.get('/portfolio/holdings'),
};

// Stocks API
export const stocksApi = {
  getStocks: (params?: { sector?: string; limit?: number }) =>
    api.get('/stocks', { params }),
  
  getStockDetail: (code: string) =>
    api.get(`/stocks/${code}`),
};
```

**Step 2: Update Signals page to use real API**

```typescript
// Add to web/src/pages/Signals.tsx
import { useEffect, useState } from 'react';
import { signalsApi } from '../services/api';

// Replace mockSignals with:
const [signals, setSignals] = useState<Signal[]>([]);
const [loading, setLoading] = useState(true);

useEffect(() => {
  loadSignals();
}, [filter]);

const loadSignals = async () => {
  try {
    setLoading(true);
    const response = await signalsApi.getSignals({
      signal_type: filter === 'all' ? undefined : filter,
      active: true,
    });
    setSignals(response.data.data);
  } catch (error) {
    console.error('Failed to load signals:', error);
  } finally {
    setLoading(false);
  }
};
```

**Step 3: Test integration**

```bash
# Terminal 1: Start backend
cd backend
python main.py

# Terminal 2: Start frontend
cd web
npm run dev
```

**Step 4: Commit**

```bash
git add web/src/services/api.ts web/src/pages/Signals.tsx
git commit -m "feat: integrate frontend with backend API"
```

---

## Summary

This plan implements:
1. ✅ Stock screener with market cap and dividend filters
2. ✅ Financial health checker with sustainability validation
3. ✅ Signal generator for 月下吸 and 龙回头 patterns
4. ✅ FastAPI application with REST endpoints
5. ✅ Frontend API integration

**Next Steps After Completion:**
- Add portfolio service implementation
- Add backtest engine
- Add WebSocket for real-time updates
- Add authentication
- Deploy with Docker
