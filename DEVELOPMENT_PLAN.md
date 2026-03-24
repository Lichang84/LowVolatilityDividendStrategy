# Low Volatility Dividend Strategy - Development Plan

## Project Overview

A quantitative investment platform implementing the "Low Volatility Dividend" strategy with:
- **Backend**: Python core engine (data collection, strategy engine, backtesting)
- **API**: Node.js REST API
- **Frontend**: React + TypeScript with dark professional theme

---

## Phase 1: Foundation (Week 1-2)

### 1.1 Backend - Data Layer

| Task | Description | Deliverable |
|------|-------------|--------------|
| Database Schema | Create SQLite tables: stocks, daily_prices, dividends, signals, portfolio, financial_health, industry_weights | `schema.sql` |
| DB Adapter | Implement SQLiteAdapter with DuckDB interface reserved | `core/db_adapter.py` |
| Data Pipeline | Fetch A-share data via AkShare (prices, dividends, financials) | `core/data_pipeline.py` |
| Init Script | Populate initial 3000+ A-share list | `scripts/init_db.py` |

### 1.2 Frontend - Foundation

| Task | Description | Deliverable |
|------|-------------|--------------|
| Project Setup | Vite + React + TS + TailwindCSS | `web/` |
| Theme Config | Dark professional color palette | `tailwind.config.js` |
| Layout Shell | Sidebar navigation + header + main content area | `Layout.tsx` |
| API Client | Axios setup with error handling | `services/api.ts` |
| State Store | Zustand store for global state | `store/` |

### 1.3 Dark Professional Theme Design

```
Primary Colors:
- Background Main: #0F172A (slate-900)
- Background Card: #1E293B (slate-800)
- Background Hover: #334155 (slate-700)
- Border: #475569 (slate-600)

Accent Colors:
- Primary: #3B82F6 (blue-500) - actions, links
- Success: #10B981 (green-500) - buy signals, profits
- Warning: #F59E0B (amber-500) - caution
- Danger: #EF4444 (red-500) - sell signals, losses

Text Colors:
- Primary: #F8FAFC (slate-50)
- Secondary: #94A3B8 (slate-400)
- Muted: #64748B (slate-500)

Typography:
- Font: Inter, system-ui (clean, professional)
- Headings: 600 weight
- Body: 400 weight
- Numbers: Tabular nums for alignment
```

---

## Phase 2: Core Features (Week 3-4)

### 2.1 Backend - Strategy Engine

| Task | Description | Deliverable |
|------|-------------|--------------|
| Stock Screener | Filter by market cap ≥1000亿, dividend ≥4%, 3yr consecutive | `services/stock_service.py` |
| Financial Health | Dividend sustainability checks (payout ≤70%, FCF coverage ≥100%) | `core/financial_health.py` |
| Technical Indicators | MACD, BOLL, RSI calculations | `core/technical_indicators.py` |
| Signal Generator | 月下吸 (Yuexiaxi) + 龙回头 (Longhuitou) detection | `core/strategy_engine.py` |

### 2.2 Frontend - Signals Page (MVP Priority 1)

**Page Layout:**
```
┌─────────────────────────────────────────────────────────────┐
│ Header: 市场状态指示器 (股债利差: X.X%)                      │
├─────────────────────────────────────────────────────────────┤
│ Stats Cards Row:                                            │
│ [活跃信号: XX] [月下吸: XX] [龙回头: XX] [待执行: XX]       │
├─────────────────────────────────────────────────────────────┤
│ Filter Bar: [全部▼] [月下吸] [龙回头] [止盈卖出] | [搜索🔍] │
├─────────────────────────────────────────────────────────────┤
│ Signals Table:                                              │
│ ┌────┬──────┬───────┬───────┬────────┬────────┬────────┐ │
│ │代码│名称  │信号类型│股息率 │触发价格│置信度 │操作   │ │
│ │600519│茅台│月下吸 │3.2%   │ 1600   │ 95%   │[执行] │ │
│ └────┴──────┴───────┴───────┴────────┴────────┴────────┘ │
├─────────────────────────────────────────────────────────────┤
│ Signal Detail Modal (on click):                            │
│ - Stock Info: 代码, 名称, 市值, 行业                        │
│ - Financial: 股息率, 支付率, FCF覆盖, 净债务/EBITDA         │
│ - Technical: BOLL位置, MACD状态, RSI值                     │
│ - Action: [执行买入] [加入观察] [忽略]                       │
└─────────────────────────────────────────────────────────────┘
```

**UI Components:**
- `SignalCard`: Compact signal display with color-coded type
- `SignalTable`: Sortable, filterable data table
- `SignalDetailModal`: Comprehensive stock info + technical charts
- `MarketStatusBadge`: Real-time equity-bond spread indicator
- `ConfidenceMeter`: Visual confidence percentage

### 2.3 API Endpoints

```
GET  /api/v1/stocks           - Stock list with pagination
GET  /api/v1/stocks/:code    - Stock detail + financials
GET  /api/v1/signals         - Signal list with filters
POST /api/v1/signals/scan    - Trigger signal scan (async)
POST /api/v1/signals/:id/execute - Execute signal as trade
```

---

## Phase 3: Portfolio Management (Week 5-6)

### 3.1 Backend - Portfolio Service

| Task | Description | Deliverable |
|------|-------------|--------------|
| Portfolio CRUD | Create/update portfolio positions | `services/portfolio_service.py` |
| Position Tracking | Base position + band position (两层仓位) | `models/portfolio.py` |
| P&L Calculation | Realized/unrealized gains, dividend tracking | `services/portfolio_service.py` |
| Industry Analysis | Industry weight distribution | `services/industry_service.py` |

### 3.2 Frontend - Portfolio Page

**Page Layout:**
```
┌─────────────────────────────────────────────────────────────┐
│ Portfolio Summary Cards:                                    │
│ [总资产: ¥X,XXX,XXX] [持仓市值: ¥X,XXX,XXX] [现金: ¥XXX]   │
│ [持仓收益: +XX.X%] [股息收益: ¥XX,XXX] [持仓数: XX只]       │
├─────────────────────────────────────────────────────────────┤
│ ┌─────────────────────────┐  ┌───────────────────────────┐ │
│ │ Industry Distribution   │  │ Position Breakdown        │ │
│ │ (Pie Chart)             │  │ (Bar Chart: base vs band) │ │
│ └─────────────────────────┘  └───────────────────────────┘ │
├─────────────────────────────────────────────────────────────┤
│ Holdings Table:                                             │
│ ┌────┬──────┬───────┬──────┬───────┬───────┬──────────┐  │
│ │代码│持仓量│成本价 │现价  │盈亏%  │股息率 │操作     │  │
│ └────┴──────┴───────┴──────┴───────┴───────┴──────────┘  │
├─────────────────────────────────────────────────────────────┤
│ Dividend History (collapsible):                             │
│ [2025-Q4: ¥12,000] [2025-Q3: ¥11,500] [2025-Q2: ¥10,800]  │
└─────────────────────────────────────────────────────────────┘
```

**UI Components:**
- `PortfolioSummary`: Key metrics with sparklines
- `IndustryPieChart`: Interactive pie chart (Recharts)
- `PositionBarChart`: Base vs band position visualization
- `HoldingTable`: Sortable holdings with inline P&L
- `DividendTimeline`: Quarterly dividend history

---

## Phase 4: Backtesting (Week 7-8)

### 4.1 Backend - Backtest Engine

| Task | Description | Deliverable |
|------|-------------|--------------|
| Backtest Core | Simulate trades with fees, slippage | `core/backtest_engine.py` |
| Performance Metrics | Sharpe, Max Drawdown, Win Rate, CAGR | `services/backtest_service.py` |
| Task Queue | Async backtest with progress | APScheduler |

### 4.2 Frontend - Research/Backtest Page

**Page Layout:**
```
┌─────────────────────────────────────────────────────────────┐
│ Backtest Config Panel:                                     │
│ [起始日期] → [结束日期]  [初始资金: ¥1,000,000]             │
│ [策略参数...]  [开始回测 ▶]                                 │
├─────────────────────────────────────────────────────────────┤
│ Progress Bar (during backtest):                             │
│ ████████████░░░░░░░░░ 65% - Running...                     │
├─────────────────────────────────────────────────────────────┤
│ Results Grid (after completion):                            │
│ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐       │
│ │总收益率  │ │年化收益  │ │夏普比率  │ │最大回撤  │       │
│ │ +45.2%   │ │ +12.8%   │ │  1.45    │ │ -12.3%   │       │
│ └──────────┘ └──────────┘ └──────────┘ └──────────┘       │
├─────────────────────────────────────────────────────────────┤
│ Equity Curve (main chart):                                  │
│ [Interactive line chart with trades marked]                │
├─────────────────────────────────────────────────────────────┤
│ Trade History:                                              │
│ ┌────────┬──────┬───────┬────────┬────────┐               │
│ │日期    │代码  │操作   │数量    │价格     │               │
│ └────────┴──────┴───────┴────────┴────────┘               │
└─────────────────────────────────────────────────────────────┘
```

**UI Components:**
- `BacktestConfig`: Date picker, capital input, parameter sliders
- `ProgressBar`: Real-time backtest progress
- `MetricsGrid`: Key performance indicators
- `EquityChart`: Interactive line chart (Recharts)
- `TradeHistory`: Filterable trade log

---

## UI/UX Design Principles

### 1. Information Hierarchy

- **Primary**: Large numbers (total assets, returns) - 24px, bold
- **Secondary**: Card titles, table headers - 14px, semibold
- **Tertiary**: Labels, secondary info - 12px, regular
- **Data**: Tabular numbers for alignment

### 2. Visual Cues

| Signal Type | Color | Usage |
|-------------|-------|-------|
| 月下吸 (Yuexiaxi) | Green #10B981 | Buy signal |
| 龙回头 (Longhuitou) | Blue #3B82F6 | Add position |
| 止盈卖出 | Amber #F59E0B | Take profit |
| 止损卖出 | Red #EF4444 | Stop loss |

### 3. Interaction Patterns

- **Hover**: Subtle background change (#334155)
- **Click**: Ripple effect, immediate feedback
- **Loading**: Skeleton screens (not spinners)
- **Errors**: Toast notifications (bottom-right)
- **Success**: Green checkmark toast

### 4. Responsive Breakpoints

- Mobile: < 640px (stacked cards)
- Tablet: 640-1024px (2-column grid)
- Desktop: > 1024px (full layout)

### 5. Accessibility

- Color contrast ratio ≥ 4.5:1
- Keyboard navigation support
- Screen reader labels
- Focus indicators

---

## Milestones Summary

| Week | Backend | Frontend |
|------|---------|----------|
| 1-2 | DB Schema, Data Pipeline | Layout, Theme, API Client |
| 3-4 | Strategy Engine | Signals Page (MVP) |
| 5-6 | Portfolio Service | Portfolio Page |
| 7-8 | Backtest Engine | Research/Backtest Page |

---

## Technical Dependencies

### Frontend (package.json)
```json
{
  "dependencies": {
    "react": "^18.2.0",
    "react-router-dom": "^6.x",
    "zustand": "^4.x",
    "@tanstack/react-query": "^5.x",
    "recharts": "^2.x",
    "lucide-react": "^0.x",
    "clsx": "^2.x",
    "date-fns": "^3.x"
  },
  "devDependencies": {
    "tailwindcss": "^3.4.x",
    "vite": "^5.x",
    "eslint": "^8.x",
    "prettier": "^3.x"
  }
}
```

---

## Acceptance Criteria

### Signals Page (MVP)
- [ ] Display all active signals in table
- [ ] Filter by signal type (月下吸/龙回头/止盈)
- [ ] Search stocks by code/name
- [ ] Click to view detailed stock info + technicals
- [ ] Execute signal as trade (updates portfolio)
- [ ] Real-time market status indicator

### Portfolio Page
- [ ] Show total assets, cash, positions value
- [ ] Display industry distribution pie chart
- [ ] List all holdings with P&L
- [ ] Show dividend history

### Backtest Page
- [ ] Configure date range and parameters
- [ ] Run backtest with progress indicator
- [ ] Display equity curve chart
- [ ] Show key metrics (Sharpe, Drawdown, etc.)
- [ ] List all trades
