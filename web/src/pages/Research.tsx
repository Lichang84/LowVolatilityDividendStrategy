import { Layout } from '../components/Layout';
import { useState } from 'react';
import { 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer,
  AreaChart,
  Area
} from 'recharts';
import { 
  Play, 
  Calendar, 
  DollarSign, 
  Activity,
  BarChart3,
  Clock
} from 'lucide-react';

// Mock equity curve data
const equityData = [
  { date: '2024-01-01', value: 1000000, benchmark: 1000000 },
  { date: '2024-02-01', value: 1025000, benchmark: 1010000 },
  { date: '2024-03-01', value: 1010000, benchmark: 1025000 },
  { date: '2024-04-01', value: 1050000, benchmark: 1030000 },
  { date: '2024-05-01', value: 1080000, benchmark: 1045000 },
  { date: '2024-06-01', value: 1065000, benchmark: 1030000 },
  { date: '2024-07-01', value: 1100000, benchmark: 1050000 },
  { date: '2024-08-01', value: 1125000, benchmark: 1060000 },
  { date: '2024-09-01', value: 1110000, benchmark: 1055000 },
  { date: '2024-10-01', value: 1145000, benchmark: 1070000 },
  { date: '2024-11-01', value: 1180000, benchmark: 1085000 },
  { date: '2024-12-01', value: 1200000, benchmark: 1100000 },
];

const mockTrades = [
  { date: '2024-03-15', code: '600519', name: '贵州茅台', action: '买入' as const, shares: 100, price: 1650.00, amount: 165000.00 },
  { date: '2024-04-20', code: '601318', name: '中国平安', action: '买入' as const, shares: 2000, price: 46.50, amount: 93000.00 },
  { date: '2024-05-10', code: '600036', name: '招商银行', action: '买入' as const, shares: 3000, price: 35.20, amount: 105600.00 },
  { date: '2024-07-05', code: '601668', name: '中国建筑', action: '买入' as const, shares: 5000, price: 5.90, amount: 29500.00 },
  { date: '2024-08-15', code: '601088', name: '中国神华', action: '买入' as const, shares: 1500, price: 28.50, amount: 42750.00 },
];

const metrics = [
  { label: '总收益率', value: '+20.0%', subtext: '¥200,000', positive: true },
  { label: '年化收益', value: '+20.0%', subtext: 'CAGR', positive: true },
  { label: '夏普比率', value: '1.45', subtext: '风险调整后收益', positive: true },
  { label: '最大回撤', value: '-8.5%', subtext: '2024-06', positive: false },
  { label: '胜率', value: '68.5%', subtext: '37/54 笔交易', positive: true },
  { label: '盈亏比', value: '2.35', subtext: '平均盈利/亏损', positive: true },
];

function MetricCard({ label, value, subtext, positive }: typeof metrics[0]) {
  return (
    <div className="card text-center">
      <div className="text-sm text-text-muted mb-1">{label}</div>
      <div className={`text-2xl font-bold font-mono ${positive ? 'text-accent-success' : 'text-accent-danger'}`}>
        {value}
      </div>
      <div className="text-xs text-text-muted mt-1">{subtext}</div>
    </div>
  );
}

export function ResearchPage() {
  const [isRunning, setIsRunning] = useState(false);
  const [progress, setProgress] = useState(0);
  const [showResults, setShowResults] = useState(true);

  const handleRunBacktest = () => {
    setIsRunning(true);
    setProgress(0);
    setShowResults(false);
    
    // Simulate progress
    const interval = setInterval(() => {
      setProgress((prev) => {
        if (prev >= 100) {
          clearInterval(interval);
          setIsRunning(false);
          setShowResults(true);
          return 100;
        }
        return prev + 10;
      });
    }, 300);
  };

  return (
    <Layout>
      <div className="space-y-6">
        {/* Backtest Config */}
        <div className="card">
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-lg bg-accent-primary/20">
                <Activity className="w-5 h-5 text-accent-primary" />
              </div>
              <div>
                <h2 className="text-lg font-semibold text-text-primary">回测配置</h2>
                <p className="text-sm text-text-muted">配置回测参数并开始策略回测</p>
              </div>
            </div>
            
            <button
              onClick={handleRunBacktest}
              disabled={isRunning}
              className={`
                flex items-center gap-2 px-6 py-2.5 rounded-lg font-medium transition-all
                ${isRunning 
                  ? 'bg-background-hover text-text-muted cursor-not-allowed' 
                  : 'bg-accent-primary text-white hover:bg-blue-600'
                }
              `}
            >
              {isRunning ? (
                <>
                  <Clock className="w-4 h-4 animate-spin" />
                  运行中...
                </>
              ) : (
                <>
                  <Play className="w-4 h-4" />
                  开始回测
                </>
              )}
            </button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <label className="block text-sm text-text-muted mb-2">起始日期</label>
              <div className="relative">
                <Calendar className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-text-muted" />
                <input
                  type="date"
                  defaultValue="2024-01-01"
                  className="w-full pl-10 pr-4 py-2 bg-background-main border border-background-border rounded-lg text-text-primary focus:outline-none focus:ring-2 focus:ring-accent-primary"
                />
              </div>
            </div>

            <div>
              <label className="block text-sm text-text-muted mb-2">结束日期</label>
              <div className="relative">
                <Calendar className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-text-muted" />
                <input
                  type="date"
                  defaultValue="2024-12-31"
                  className="w-full pl-10 pr-4 py-2 bg-background-main border border-background-border rounded-lg text-text-primary focus:outline-none focus:ring-2 focus:ring-accent-primary"
                />
              </div>
            </div>

            <div>
              <label className="block text-sm text-text-muted mb-2">初始资金</label>
              <div className="relative">
                <DollarSign className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-text-muted" />
                <input
                  type="number"
                  defaultValue={1000000}
                  step={100000}
                  className="w-full pl-10 pr-4 py-2 bg-background-main border border-background-border rounded-lg text-text-primary focus:outline-none focus:ring-2 focus:ring-accent-primary"
                />
              </div>
            </div>
          </div>

          {/* Progress Bar */}
          {isRunning && (
            <div className="mt-6">
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm text-text-muted">回测进度</span>
                <span className="text-sm font-medium text-text-primary">{progress}%</span>
              </div>
              <div className="h-2 bg-background-hover rounded-full overflow-hidden">
                <div 
                  className="h-full bg-accent-primary transition-all duration-300"
                  style={{ width: `${progress}%` }}
                />
              </div>
            </div>
          )}
        </div>

        {/* Results */}
        {showResults && (
          <>
            {/* Metrics Grid */}
            <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
              {metrics.map((metric) => (
                <MetricCard key={metric.label} {...metric} />
              ))}
            </div>

            {/* Equity Curve */}
            <div className="card">
              <div className="flex items-center gap-2 mb-4">
                <BarChart3 className="w-5 h-5 text-text-secondary" />
                <h3 className="font-semibold text-text-primary">权益曲线</h3>
              </div>
              <div className="h-80">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={equityData}>
                    <defs>
                      <linearGradient id="colorValue" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#3B82F6" stopOpacity={0.3}/>
                        <stop offset="95%" stopColor="#3B82F6" stopOpacity={0}/>
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                    <XAxis 
                      dataKey="date" 
                      stroke="#94A3B8"
                      fontSize={12}
                      tickFormatter={(value) => value.slice(5)}
                    />
                    <YAxis 
                      stroke="#94A3B8"
                      tickFormatter={(value) => `¥${(value / 10000).toFixed(0)}万`}
                    />
                    <Tooltip 
                      contentStyle={{ 
                        backgroundColor: '#1E293B', 
                        border: '1px solid #475569',
                        borderRadius: '8px'
                      }}
                      itemStyle={{ color: '#F8FAFC' }}
                      formatter={(value) => typeof value === 'number' ? [`¥${value.toLocaleString()}`, ''] : value}
                    />
                    <Area 
                      type="monotone" 
                      dataKey="value" 
                      name="策略收益"
                      stroke="#3B82F6" 
                      fillOpacity={1} 
                      fill="url(#colorValue)" 
                      strokeWidth={2}
                    />
                    <Area
                      type="monotone" 
                      dataKey="benchmark" 
                      name="基准收益"
                      stroke="#64748B" 
                      strokeDasharray="5 5"
                      strokeWidth={2}
                      fill="transparent"
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Trade History */}
            <div className="card">
              <div className="flex items-center justify-between mb-4">
                <h3 className="font-semibold text-text-primary">交易记录</h3>
                <div className="text-sm text-text-muted">共 {mockTrades.length} 笔交易</div>
              </div>
              
              <div className="table-container">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>日期</th>
                      <th>股票</th>
                      <th>操作</th>
                      <th>数量</th>
                      <th>价格</th>
                      <th>金额</th>
                    </tr>
                  </thead>
                  <tbody>
                    {mockTrades.map((trade, index) => (
                      <tr key={index}>
                        <td className="font-mono">{trade.date}</td>
                        <td>
                          <div className="flex items-center gap-2">
                            <span className="font-medium">{trade.name}</span>
                            <span className="text-xs text-text-muted">{trade.code}</span>
                          </div>
                        </td>
                        <td>
                          <span className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-medium ${
                            trade.action === '买入' 
                              ? 'bg-green-500/20 text-green-400 border border-green-500/30' 
                              : 'bg-red-500/20 text-red-400 border border-red-500/30'
                          }`}>
                            {trade.action}
                          </span>
                        </td>
                        <td className="font-mono">{trade.shares.toLocaleString()}</td>
                        <td className="font-mono">¥{trade.price.toFixed(2)}</td>
                        <td className="font-mono">¥{trade.amount.toLocaleString()}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </>
        )}
      </div>
    </Layout>
  );
}
