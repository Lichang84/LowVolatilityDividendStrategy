// Type definitions for the Low Volatility Dividend Strategy

export interface Stock {
  code: string;
  name: string;
  market: 'A股' | '港股' | '美股';
  sector?: string;
  isStateOwned: boolean;
  marketCap?: number;
  currency: 'CNY' | 'HKD' | 'USD';
  listingDate?: string;
  isDividendSustainable: boolean;
}

export interface Signal {
  id: number;
  code: string;
  name: string;
  sector?: string;
  signalType: '月下吸' | '龙回头' | '止盈卖出' | '止损卖出';
  signalSubtype?: string;
  signalDate: string;
  priceTrigger: number;
  targetWeight: number;
  confidence: number;
  technicalSnapshot?: TechnicalSnapshot;
  isActive: boolean;
  isExecuted: boolean;
  dividendSustainabilityCheck: boolean;
  multiTimeframeConfirm: boolean;
  volumeConfirm: boolean;
  marketCap?: number;
  isStateOwned?: boolean;
}

export interface TechnicalSnapshot {
  macd?: {
    dif: number;
    dea: number;
    histogram: number;
  };
  boll?: {
    upper: number;
    middle: number;
    lower: number;
  };
  rsi?: number;
  volumeRatio?: number;
}

export interface PortfolioPosition {
  id: number;
  code: string;
  name: string;
  sector?: string;
  positionType: '底仓' | '波段';
  shares: number;
  avgCost: number;
  currentPrice?: number;
  marketValue?: number;
  unrealizedPnl?: number;
  unrealizedPnlPct?: number;
  dividendYieldCost?: number;
  weightPct?: number;
}

export interface PortfolioSummary {
  totalAsset: number;
  cash: number;
  totalMarketValue: number;
  basePositionValue: number;
  bandPositionValue: number;
  totalReturn: number;
  annualReturn: number;
  maxDrawdownCurrent: number;
  concentrationRisk: number;
  totalDividend12m: number;
  dividendYieldOnCost: number;
}

export interface IndustryWeight {
  industry: string;
  totalWeight: number;
  stockCount: number;
  isCompliant: boolean;
}

export interface BacktestResult {
  taskId: string;
  status: 'running' | 'completed' | 'failed';
  startDate: string;
  endDate: string;
  initialCash: number;
  finalValue?: number;
  totalReturn?: number;
  annualReturn?: number;
  maxDrawdown?: number;
  sharpeRatio?: number;
  totalTrades?: number;
  winRate?: number;
  equityCurve?: EquityPoint[];
  trades?: Trade[];
}

export interface EquityPoint {
  date: string;
  value: number;
}

export interface Trade {
  date: string;
  code: string;
  name?: string;
  action: '买入' | '卖出';
  positionType: '底仓' | '波段';
  shares: number;
  price: number;
  amount: number;
}

export interface MarketIndicator {
  date: string;
  equityBondSpread: number;
  csiDividendYield: number;
  treasury10yYield: number;
  marketStatus: '积极' | '正常' | '谨慎' | '暂停';
}

export interface BacktestConfig {
  startDate: string;
  endDate: string;
  initialCash: number;
  params: {
    bollPeriod?: number;
    dividendYieldThreshold?: number;
  };
}

export type SignalFilterType = 'all' | '月下吸' | '龙回头' | '止盈卖出' | '止损卖出';
