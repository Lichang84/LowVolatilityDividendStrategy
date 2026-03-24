-- 低波红利策略 - 数据库Schema
-- SQLite with WAL mode

-- 启用外键约束
PRAGMA foreign_keys = ON;

-- ============================================
-- 1. 股票基础信息表
-- ============================================
CREATE TABLE IF NOT EXISTS stocks (
    code TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    market TEXT CHECK(market IN ('A股', '港股', '美股')) NOT NULL,
    sector TEXT,
    is_state_owned BOOLEAN DEFAULT 0,
    market_cap FLOAT,
    currency TEXT CHECK(currency IN ('CNY', 'HKD', 'USD')),
    listing_date DATE,
    is_dividend_sustainable BOOLEAN DEFAULT 1,
    last_financial_check DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_stocks_sector ON stocks(sector);
CREATE INDEX IF NOT EXISTS idx_stocks_market_cap ON stocks(market_cap);
CREATE INDEX IF NOT EXISTS idx_stocks_state_owned ON stocks(is_state_owned);

-- ============================================
-- 2. 日行情数据表
-- ============================================
CREATE TABLE IF NOT EXISTS daily_prices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    trade_date DATE NOT NULL,
    open FLOAT NOT NULL,
    high FLOAT NOT NULL,
    low FLOAT NOT NULL,
    close FLOAT NOT NULL,
    volume INTEGER NOT NULL,
    amount FLOAT,
    adj_close FLOAT,
    FOREIGN KEY (code) REFERENCES stocks(code),
    UNIQUE(code, trade_date)
);

CREATE INDEX IF NOT EXISTS idx_prices_code_date ON daily_prices(code, trade_date);
CREATE INDEX IF NOT EXISTS idx_prices_date ON daily_prices(trade_date);

-- ============================================
-- 3. 分红数据表
-- ============================================
CREATE TABLE IF NOT EXISTS dividends (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    ex_date DATE NOT NULL,
    dividend_per_share FLOAT NOT NULL,
    dividend_yield FLOAT,
    record_date DATE,
    pay_date DATE,
    dividend_type TEXT CHECK(dividend_type IN ('年度', '中期', '特别')),
    FOREIGN KEY (code) REFERENCES stocks(code),
    UNIQUE(code, ex_date)
);

CREATE INDEX IF NOT EXISTS idx_dividends_code ON dividends(code);
CREATE INDEX IF NOT EXISTS idx_dividends_date ON dividends(ex_date);

-- ============================================
-- 4. 财务健康度表
-- ============================================
CREATE TABLE IF NOT EXISTS financial_health (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    report_date DATE NOT NULL,
    dividend_payout_ratio FLOAT,      -- 股息支付率
    fcf_coverage_ratio FLOAT,         -- 自由现金流覆盖倍数
    net_debt_to_ebitda FLOAT,         -- 净债务/EBITDA
    interest_coverage FLOAT,          -- 利息保障倍数
    dividend_cagr_3y FLOAT,           -- 3年股息复合增长率
    roe_volatility FLOAT,             -- ROE波动率
    is_sustainable BOOLEAN,           -- 是否可持续
    FOREIGN KEY (code) REFERENCES stocks(code),
    UNIQUE(code, report_date)
);

CREATE INDEX IF NOT EXISTS idx_financial_health_code ON financial_health(code);
CREATE INDEX IF NOT EXISTS idx_financial_health_date ON financial_health(report_date);

-- ============================================
-- 5. 交易信号表
-- ============================================
CREATE TABLE IF NOT EXISTS signals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    signal_type TEXT CHECK(signal_type IN ('月下吸', '龙回头', '止盈卖出', '止损卖出')) NOT NULL,
    signal_subtype TEXT,
    signal_date DATE NOT NULL,
    price_trigger FLOAT,
    target_weight FLOAT,
    confidence INTEGER CHECK(confidence >= 0 AND confidence <= 100),
    technical_snapshot TEXT,          -- JSON: MACD, BOLL, RSI values
    is_active BOOLEAN DEFAULT 1,
    is_executed BOOLEAN DEFAULT 0,
    executed_at TIMESTAMP,
    dividend_sustainability_check BOOLEAN DEFAULT 1,
    multi_timeframe_confirm BOOLEAN DEFAULT 0,
    volume_confirm BOOLEAN DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (code) REFERENCES stocks(code)
);

CREATE INDEX IF NOT EXISTS idx_signals_code ON signals(code);
CREATE INDEX IF NOT EXISTS idx_signals_type ON signals(signal_type);
CREATE INDEX IF NOT EXISTS idx_signals_active ON signals(is_active);
CREATE INDEX IF NOT EXISTS idx_signals_date ON signals(signal_date);

-- ============================================
-- 6. 投资组合表
-- ============================================
CREATE TABLE IF NOT EXISTS portfolio (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    position_type TEXT CHECK(position_type IN ('底仓', '波段')) NOT NULL,
    shares INTEGER NOT NULL,
    avg_cost FLOAT NOT NULL,
    current_price FLOAT,
    market_value FLOAT,
    unrealized_pnl FLOAT,
    unrealized_pnl_pct FLOAT,
    dividend_yield_cost FLOAT,
    last_update TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (code) REFERENCES stocks(code),
    UNIQUE(code, position_type)
);

CREATE INDEX IF NOT EXISTS idx_portfolio_code ON portfolio(code);
CREATE INDEX IF NOT EXISTS idx_portfolio_type ON portfolio(position_type);

-- ============================================
-- 7. 交易记录表
-- ============================================
CREATE TABLE IF NOT EXISTS trades (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    trade_date DATE NOT NULL,
    trade_type TEXT CHECK(trade_type IN ('买入', '卖出')) NOT NULL,
    position_type TEXT CHECK(position_type IN ('底仓', '波段')) NOT NULL,
    shares INTEGER NOT NULL,
    price FLOAT NOT NULL,
    amount FLOAT NOT NULL,
    fee FLOAT DEFAULT 0,
    tax FLOAT DEFAULT 0,
    signal_id INTEGER,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (code) REFERENCES stocks(code),
    FOREIGN KEY (signal_id) REFERENCES signals(id)
);

CREATE INDEX IF NOT EXISTS idx_trades_code ON trades(code);
CREATE INDEX IF NOT EXISTS idx_trades_date ON trades(trade_date);
CREATE INDEX IF NOT EXISTS idx_trades_signal ON trades(signal_id);

-- ============================================
-- 8. 行业权重控制表
-- ============================================
CREATE TABLE IF NOT EXISTS industry_weights (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date DATE NOT NULL,
    industry TEXT NOT NULL,
    total_weight FLOAT,
    stock_count INTEGER,
    is_compliant BOOLEAN,
    UNIQUE(date, industry)
);

CREATE INDEX IF NOT EXISTS idx_industry_weights_date ON industry_weights(date);
CREATE INDEX IF NOT EXISTS idx_industry_weights_industry ON industry_weights(industry);

-- ============================================
-- 9. 回测结果表
-- ============================================
CREATE TABLE IF NOT EXISTS backtest_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id TEXT UNIQUE NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    initial_cash FLOAT NOT NULL,
    final_value FLOAT,
    total_return FLOAT,
    annual_return FLOAT,
    max_drawdown FLOAT,
    sharpe_ratio FLOAT,
    total_trades INTEGER,
    win_rate FLOAT,
    status TEXT CHECK(status IN ('running', 'completed', 'failed')) DEFAULT 'running',
    config TEXT,                      -- JSON: strategy parameters
    equity_curve TEXT,                -- JSON: daily values
    trades TEXT,                      -- JSON: trade list
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_backtest_task_id ON backtest_results(task_id);
CREATE INDEX IF NOT EXISTS idx_backtest_status ON backtest_results(status);
CREATE INDEX IF NOT EXISTS idx_backtest_date ON backtest_results(created_at);

-- ============================================
-- 10. 市场指标表 (股债利差等)
-- ============================================
CREATE TABLE IF NOT EXISTS market_indicators (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date DATE NOT NULL UNIQUE,
    equity_bond_spread FLOAT,         -- 股债利差
    csi_dividend_yield FLOAT,         -- 中证红利指数股息率
    treasury_10y_yield FLOAT,         -- 10年期国债收益率
    market_status TEXT CHECK(market_status IN ('积极', '正常', '谨慎', '暂停')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_market_indicators_date ON market_indicators(date);

-- ============================================
-- 触发器: 自动更新时间戳
-- ============================================
CREATE TRIGGER IF NOT EXISTS update_stocks_timestamp 
AFTER UPDATE ON stocks
BEGIN
    UPDATE stocks SET updated_at = CURRENT_TIMESTAMP WHERE code = NEW.code;
END;

-- ============================================
-- 视图: 活跃信号详情
-- ============================================
CREATE VIEW IF NOT EXISTS v_active_signals AS
SELECT 
    s.id,
    s.code,
    st.name,
    st.sector,
    s.signal_type,
    s.signal_subtype,
    s.signal_date,
    s.price_trigger,
    s.target_weight,
    s.confidence,
    s.technical_snapshot,
    s.dividend_sustainability_check,
    st.market_cap,
    st.is_state_owned
FROM signals s
JOIN stocks st ON s.code = st.code
WHERE s.is_active = 1 AND s.is_executed = 0;

-- ============================================
-- 视图: 投资组合详情
-- ============================================
CREATE VIEW IF NOT EXISTS v_portfolio_detail AS
SELECT 
    p.id,
    p.code,
    st.name,
    st.sector,
    p.position_type,
    p.shares,
    p.avg_cost,
    p.current_price,
    p.market_value,
    p.unrealized_pnl,
    p.unrealized_pnl_pct,
    p.dividend_yield_cost,
    (p.market_value / (SELECT SUM(market_value) FROM portfolio)) * 100 as weight_pct
FROM portfolio p
JOIN stocks st ON p.code = st.code;
