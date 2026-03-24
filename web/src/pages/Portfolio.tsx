import { Layout } from '../components/Layout';
import type { PortfolioPosition, PortfolioSummary } from '../types';
import { 
  PieChart, 
  Pie, 
  Cell, 
  ResponsiveContainer, 
  BarChart, 
  Bar, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip,
  Legend
} from 'recharts';
import { 
  TrendingUp, 
  TrendingDown, 
  DollarSign, 
  PieChart as PieChartIcon,
  Building2,
  Calendar
} from 'lucide-react';

// Mock data
const mockPortfolio: PortfolioPosition[] = [
  {
    id: 1,
    code: '600519',
    name: '贵州茅台',
    sector: '食品饮料',
    positionType: '底仓',
    shares: 100,
    avgCost: 1600.00,
    currentPrice: 1580.00,
    marketValue: 158000.00,
    unrealizedPnl: -2000.00,
    unrealizedPnlPct: -1.25,
    dividendYieldCost: 3.2,
    weightPct: 15.8,
  },
  {
    id: 2,
    code: '601318',
    name: '中国平安',
    sector: '保险',
    positionType: '底仓',
    shares: 2000,
    avgCost: 46.50,
    currentPrice: 45.80,
    marketValue: 91600.00,
    unrealizedPnl: -1400.00,
    unrealizedPnlPct: -1.51,
    dividendYieldCost: 4.5,
    weightPct: 9.2,
  },
  {
    id: 3,
    code: '600036',
    name: '招商银行',
    sector: '银行',
    positionType: '底仓',
    shares: 3000,
    avgCost: 35.20,
    currentPrice: 38.50,
    marketValue: 115500.00,
    unrealizedPnl: 9900.00,
    unrealizedPnlPct: 9.38,
    dividendYieldCost: 4.8,
    weightPct: 11.6,
  },
  {
    id: 4,
    code: '601668',
    name: '中国建筑',
    sector: '建筑',
    positionType: '波段',
    shares: 5000,
    avgCost: 5.90,
    currentPrice: 5.82,
    marketValue: 29100.00,
    unrealizedPnl: -400.00,
    unrealizedPnlPct: -1.36,
    dividendYieldCost: 5.2,
    weightPct: 2.9,
  },
  {
    id: 5,
    code: '601088',
    name: '中国神华',
    sector: '煤炭',
    positionType: '底仓',
    shares: 1500,
    avgCost: 28.50,
    currentPrice: 28.90,
    marketValue: 43350.00,
    unrealizedPnl: 600.00,
    unrealizedPnlPct: 1.40,
    dividendYieldCost: 6.8,
    weightPct: 4.3,
  },
];

const mockSummary: PortfolioSummary = {
  totalAsset: 1000000.00,
  cash: 562450.00,
  totalMarketValue: 437550.00,
  basePositionValue: 408450.00,
  bandPositionValue: 29100.00,
  totalReturn: 12500.00,
  annualReturn: 4.2,
  maxDrawdownCurrent: -5.8,
  concentrationRisk: 15.8,
  totalDividend12m: 28500.00,
  dividendYieldOnCost: 4.85,
};

const industryData = [
  { name: '食品饮料', value: 15.8, color: '#3B82F6' },
  { name: '银行', value: 11.6, color: '#10B981' },
  { name: '保险', value: 9.2, color: '#F59E0B' },
  { name: '煤炭', value: 4.3, color: '#EF4444' },
  { name: '建筑', value: 2.9, color: '#8B5CF6' },
  { name: '现金', value: 56.2, color: '#64748B' },
];

const positionData = mockPortfolio.map(p => ({
  name: p.name,
  底仓: p.positionType === '底仓' ? p.marketValue : 0,
  波段: p.positionType === '波段' ? p.marketValue : 0,
}));

function StatCard({ 
  title, 
  value, 
  subtitle, 
  icon: Icon,
  trend 
}: { 
  title: string; 
  value: string; 
  subtitle?: string;
  icon: React.ElementType;
  trend?: 'up' | 'down' | 'neutral';
}) {
  return (
    <div className="card">
      <div className="flex items-start justify-between">
        <div>
          <div className="stat-label">{title}</div>
          <div className="stat-value mt-1">{value}</div>
          {subtitle && (
            <div className={`stat-change ${trend === 'up' ? 'positive' : trend === 'down' ? 'negative' : ''}`}>
              {subtitle}
            </div>
          )}
        </div>
        <div className="p-2 rounded-lg bg-background-hover">
          <Icon className="w-5 h-5 text-text-secondary" />
        </div>
      </div>
    </div>
  );
}

export function PortfolioPage() {
  const totalPnl = mockPortfolio.reduce((sum, p) => sum + (p.unrealizedPnl || 0), 0);
  const totalPnlPct = (totalPnl / mockPortfolio.reduce((sum, p) => sum + (p.avgCost * p.shares), 0)) * 100;

  return (
    <Layout>
      <div className="space-y-6">
        {/* Summary Stats */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <StatCard 
            title="总资产" 
            value={`¥${mockSummary.totalAsset.toLocaleString()}`}
            subtitle={`持仓: ¥${mockSummary.totalMarketValue.toLocaleString()}`}
            icon={DollarSign}
            trend="up"
          />
          <StatCard 
            title="持仓收益" 
            value={`${totalPnl >= 0 ? '+' : ''}¥${totalPnl.toLocaleString()}`}
            subtitle={`${totalPnlPct >= 0 ? '+' : ''}${totalPnlPct.toFixed(2)}%`}
            icon={totalPnl >= 0 ? TrendingUp : TrendingDown}
            trend={totalPnl >= 0 ? 'up' : 'down'}
          />
          <StatCard 
            title="股息收益 (12月)" 
            value={`¥${mockSummary.totalDividend12m.toLocaleString()}`}
            subtitle={`成本股息率: ${mockSummary.dividendYieldOnCost}%`}
            icon={Calendar}
            trend="up"
          />
          <StatCard 
            title="现金余额" 
            value={`¥${mockSummary.cash.toLocaleString()}`}
            subtitle={`占比: ${((mockSummary.cash / mockSummary.totalAsset) * 100).toFixed(1)}%`}
            icon={Building2}
            trend="neutral"
          />
        </div>

        {/* Charts Row */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Industry Distribution */}
          <div className="card">
            <div className="flex items-center gap-2 mb-4">
              <PieChartIcon className="w-5 h-5 text-text-secondary" />
              <h3 className="font-semibold text-text-primary">行业分布</h3>
            </div>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={industryData}
                    cx="50%"
                    cy="50%"
                    innerRadius={60}
                    outerRadius={80}
                    paddingAngle={5}
                    dataKey="value"
                  >
                    {industryData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip 
                    contentStyle={{ 
                      backgroundColor: '#1E293B', 
                      border: '1px solid #475569',
                      borderRadius: '8px'
                    }}
                    itemStyle={{ color: '#F8FAFC' }}
                  />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Position Breakdown */}
          <div className="card">
            <div className="flex items-center gap-2 mb-4">
              <Building2 className="w-5 h-5 text-text-secondary" />
              <h3 className="font-semibold text-text-primary">持仓构成</h3>
            </div>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={positionData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                  <XAxis 
                    dataKey="name" 
                    stroke="#94A3B8"
                    fontSize={12}
                    angle={-45}
                    textAnchor="end"
                    height={80}
                  />
                  <YAxis stroke="#94A3B8" />
                  <Tooltip 
                    contentStyle={{ 
                      backgroundColor: '#1E293B', 
                      border: '1px solid #475569',
                      borderRadius: '8px'
                    }}
                    itemStyle={{ color: '#F8FAFC' }}
                    formatter={(value) => typeof value === 'number' ? `¥${value.toLocaleString()}` : value}
                  />
                  <Legend />
                  <Bar dataKey="底仓" stackId="a" fill="#3B82F6" />
                  <Bar dataKey="波段" stackId="a" fill="#10B981" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>

        {/* Holdings Table */}
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h3 className="font-semibold text-text-primary">持仓明细</h3>
            <div className="text-sm text-text-muted">
              共 {mockPortfolio.length} 只持仓
            </div>
          </div>
          
          <div className="table-container">
            <table className="data-table">
              <thead>
                <tr>
                  <th>股票</th>
                  <th>仓位类型</th>
                  <th>持仓量</th>
                  <th>成本价</th>
                  <th>现价</th>
                  <th>市值</th>
                  <th>盈亏</th>
                  <th>股息率</th>
                  <th>权重</th>
                </tr>
              </thead>
              <tbody>
                {mockPortfolio.map((position) => (
                  <tr key={position.id}>
                    <td>
                      <div className="flex items-center gap-3">
                        <div className="w-10 h-10 rounded-lg bg-background-hover flex items-center justify-center flex-shrink-0">
                          <span className="text-xs font-mono text-text-secondary">{position.code.slice(-3)}</span>
                        </div>
                        <div>
                          <div className="font-medium text-text-primary">{position.name}</div>
                          <div className="text-xs text-text-muted">{position.code} · {position.sector}</div>
                        </div>
                      </div>
                    </td>
                    <td>
                      <span className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-medium ${
                        position.positionType === '底仓' 
                          ? 'bg-blue-500/20 text-blue-400 border border-blue-500/30' 
                          : 'bg-green-500/20 text-green-400 border border-green-500/30'
                      }`}>
                        {position.positionType}
                      </span>
                    </td>
                    <td className="font-mono">{position.shares.toLocaleString()}</td>
                    <td className="font-mono">¥{position.avgCost.toFixed(2)}</td>
                    <td className="font-mono">¥{position.currentPrice?.toFixed(2)}</td>
                    <td className="font-mono">¥{position.marketValue?.toLocaleString()}</td>
                    <td>
                      <div className={`font-mono ${(position.unrealizedPnl || 0) >= 0 ? 'text-accent-success' : 'text-accent-danger'}`}>
                        {(position.unrealizedPnl || 0) >= 0 ? '+' : ''}¥{(position.unrealizedPnl || 0).toLocaleString()}
                        <div className="text-xs">
                          {(position.unrealizedPnlPct || 0) >= 0 ? '+' : ''}{position.unrealizedPnlPct?.toFixed(2)}%
                        </div>
                      </div>
                    </td>
                    <td className="font-mono text-accent-success">{position.dividendYieldCost}%</td>
                    <td>
                      <div className="flex items-center gap-2">
                        <div className="flex-1 h-1.5 bg-background-hover rounded-full overflow-hidden w-16">
                          <div 
                            className="h-full rounded-full bg-accent-primary"
                            style={{ width: `${Math.min((position.weightPct || 0) * 3, 100)}%` }}
                          />
                        </div>
                        <span className="text-xs text-text-secondary w-10">{position.weightPct?.toFixed(1)}%</span>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </Layout>
  );
}
