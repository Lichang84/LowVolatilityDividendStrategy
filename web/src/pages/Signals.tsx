import { Layout } from '../components/Layout';
import type { Signal, SignalFilterType } from '../types';
import { useState } from 'react';
import { 
  Filter, 
  Search, 
  TrendingUp, 
  TrendingDown, 
  CheckCircle2,
  Clock,
  Play,
  Eye,
  Ban
} from 'lucide-react';

// Mock data for demonstration
const mockSignals: Signal[] = [
  {
    id: 1,
    code: '600519',
    name: '贵州茅台',
    sector: '食品饮料',
    signalType: '月下吸',
    signalDate: '2025-03-14',
    priceTrigger: 1580.00,
    targetWeight: 0.05,
    confidence: 92,
    isActive: true,
    isExecuted: false,
    dividendSustainabilityCheck: true,
    multiTimeframeConfirm: true,
    volumeConfirm: true,
    marketCap: 1985000000000,
    isStateOwned: false,
  },
  {
    id: 2,
    code: '601318',
    name: '中国平安',
    sector: '保险',
    signalType: '龙回头',
    signalDate: '2025-03-13',
    priceTrigger: 45.80,
    targetWeight: 0.03,
    confidence: 85,
    isActive: true,
    isExecuted: false,
    dividendSustainabilityCheck: true,
    multiTimeframeConfirm: true,
    volumeConfirm: false,
    marketCap: 835000000000,
    isStateOwned: false,
  },
  {
    id: 3,
    code: '600036',
    name: '招商银行',
    sector: '银行',
    signalType: '止盈卖出',
    signalDate: '2025-03-12',
    priceTrigger: 38.50,
    targetWeight: 0.00,
    confidence: 78,
    isActive: true,
    isExecuted: false,
    dividendSustainabilityCheck: true,
    multiTimeframeConfirm: false,
    volumeConfirm: false,
    marketCap: 972000000000,
    isStateOwned: false,
  },
  {
    id: 4,
    code: '601668',
    name: '中国建筑',
    sector: '建筑',
    signalType: '月下吸',
    signalDate: '2025-03-14',
    priceTrigger: 5.82,
    targetWeight: 0.04,
    confidence: 88,
    isActive: true,
    isExecuted: false,
    dividendSustainabilityCheck: true,
    multiTimeframeConfirm: true,
    volumeConfirm: true,
    marketCap: 244000000000,
    isStateOwned: true,
  },
  {
    id: 5,
    code: '601088',
    name: '中国神华',
    sector: '煤炭',
    signalType: '龙回头',
    signalDate: '2025-03-11',
    priceTrigger: 28.90,
    targetWeight: 0.04,
    confidence: 90,
    isActive: true,
    isExecuted: true,
    dividendSustainabilityCheck: true,
    multiTimeframeConfirm: true,
    volumeConfirm: true,
    marketCap: 574000000000,
    isStateOwned: true,
  },
];

const filterOptions: { value: SignalFilterType; label: string }[] = [
  { value: 'all', label: '全部信号' },
  { value: '月下吸', label: '月下吸' },
  { value: '龙回头', label: '龙回头' },
  { value: '止盈卖出', label: '止盈卖出' },
  { value: '止损卖出', label: '止损卖出' },
];

function SignalBadge({ type }: { type: Signal['signalType'] }) {
  const styles = {
    '月下吸': 'bg-green-500/20 text-green-400 border-green-500/30',
    '龙回头': 'bg-blue-500/20 text-blue-400 border-blue-500/30',
    '止盈卖出': 'bg-amber-500/20 text-amber-400 border-amber-500/30',
    '止损卖出': 'bg-red-500/20 text-red-400 border-red-500/30',
  };

  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-medium border ${styles[type]}`}>
      {type}
    </span>
  );
}

function ConfidenceBar({ value }: { value: number }) {
  return (
    <div className="flex items-center gap-2">
      <div className="flex-1 h-1.5 bg-background-hover rounded-full overflow-hidden">
        <div 
          className={`h-full rounded-full ${value >= 80 ? 'bg-accent-success' : value >= 60 ? 'bg-accent-warning' : 'bg-accent-danger'}`}
          style={{ width: `${value}%` }}
        />
      </div>
      <span className="text-xs text-text-secondary w-8">{value}%</span>
    </div>
  );
}

function StatCard({ 
  title, 
  value, 
  subtitle, 
  trend 
}: { 
  title: string; 
  value: string; 
  subtitle?: string;
  trend?: 'up' | 'down' | 'neutral';
}) {
  return (
    <div className="card">
      <div className="stat-label">{title}</div>
      <div className="stat-value">{value}</div>
      {subtitle && (
        <div className={`stat-change ${trend === 'up' ? 'positive' : trend === 'down' ? 'negative' : ''}`}>
          {trend === 'up' && <TrendingUp className="w-3 h-3 inline mr-1" />}
          {trend === 'down' && <TrendingDown className="w-3 h-3 inline mr-1" />}
          {subtitle}
        </div>
      )}
    </div>
  );
}

export function SignalsPage() {
  const [filter, setFilter] = useState<SignalFilterType>('all');
  const [searchQuery, setSearchQuery] = useState('');

  const filteredSignals = mockSignals.filter(signal => {
    const matchesFilter = filter === 'all' || signal.signalType === filter;
    const matchesSearch = 
      signal.code.toLowerCase().includes(searchQuery.toLowerCase()) ||
      signal.name.toLowerCase().includes(searchQuery.toLowerCase());
    return matchesFilter && matchesSearch;
  });

  const activeCount = mockSignals.filter(s => s.isActive && !s.isExecuted).length;
  const yuexiaxiCount = mockSignals.filter(s => s.signalType === '月下吸' && s.isActive).length;
  const longhuitouCount = mockSignals.filter(s => s.signalType === '龙回头' && s.isActive).length;

  return (
    <Layout>
      <div className="space-y-6">
        {/* Stats Row */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <StatCard 
            title="活跃信号" 
            value={activeCount.toString()} 
            subtitle="待执行"
            trend="up"
          />
          <StatCard 
            title="月下吸" 
            value={yuexiaxiCount.toString()} 
            subtitle="建仓机会"
            trend="up"
          />
          <StatCard 
            title="龙回头" 
            value={longhuitouCount.toString()} 
            subtitle="加仓机会"
            trend="neutral"
          />
          <StatCard 
            title="已执行" 
            value="12" 
            subtitle="今日"
            trend="up"
          />
        </div>

        {/* Filter Bar */}
        <div className="card">
          <div className="flex flex-col lg:flex-row gap-4 items-start lg:items-center justify-between">
            {/* Filter Tabs */}
            <div className="flex items-center gap-2 overflow-x-auto flex-1">
              <Filter className="w-4 h-4 text-text-muted flex-shrink-0" />
              {filterOptions.map((option) => (
                <button
                  key={option.value}
                  onClick={() => setFilter(option.value)}
                  className={`
                    px-3 py-1.5 rounded-lg text-sm font-medium whitespace-nowrap transition-colors
                    ${filter === option.value 
                      ? 'bg-accent-primary text-white' 
                      : 'bg-background-hover text-text-secondary hover:text-text-primary'
                    }
                  `}
                >
                  {option.label}
                </button>
              ))}
            </div>

            {/* Search */}
            <div className="relative w-full lg:w-64 flex-shrink-0">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-text-muted" />
              <input
                type="text"
                placeholder="搜索股票..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full pl-10 pr-4 py-2 bg-background-main border border-background-border rounded-lg text-sm text-text-primary placeholder:text-text-muted focus:outline-none focus:ring-2 focus:ring-accent-primary focus:border-transparent"
              />
            </div>
          </div>
        </div>

        {/* Signals Table */}
        <div className="table-container">
          <table className="data-table">
            <thead>
              <tr>
                <th>股票</th>
                <th>信号类型</th>
                <th>触发价格</th>
                <th>目标权重</th>
                <th>置信度</th>
                <th>验证状态</th>
                <th>状态</th>
                <th className="text-right">操作</th>
              </tr>
            </thead>
            <tbody>
              {filteredSignals.map((signal) => (
                <tr key={signal.id} className="group">
                  <td>
                    <div className="flex items-center gap-3">
                      <div className="w-10 h-10 rounded-lg bg-background-hover flex items-center justify-center flex-shrink-0">
                        <span className="text-xs font-mono text-text-secondary">{signal.code.slice(-3)}</span>
                      </div>
                      <div>
                        <div className="font-medium text-text-primary">{signal.name}</div>
                        <div className="text-xs text-text-muted">{signal.code} · {signal.sector}</div>
                      </div>
                    </div>
                  </td>
                  <td>
                    <SignalBadge type={signal.signalType} />
                  </td>
                  <td className="font-mono">
                    ¥{signal.priceTrigger.toFixed(2)}
                  </td>
                  <td>
                    {(signal.targetWeight * 100).toFixed(1)}%
                  </td>
                  <td>
                    <ConfidenceBar value={signal.confidence} />
                  </td>
                  <td>
                    <div className="flex items-center gap-2">
                      {signal.dividendSustainabilityCheck && (
                        <span title="股息可持续" className="text-accent-success">
                          <CheckCircle2 className="w-4 h-4" />
                        </span>
                      )}
                      {signal.multiTimeframeConfirm && (
                        <span title="多周期确认" className="text-accent-primary">
                          <Clock className="w-4 h-4" />
                        </span>
                      )}
                      {signal.volumeConfirm && (
                        <span title="成交量确认" className="text-accent-warning">
                          <TrendingUp className="w-4 h-4" />
                        </span>
                      )}
                    </div>
                  </td>
                  <td>
                    {signal.isExecuted ? (
                      <span className="badge-gray">已执行</span>
                    ) : signal.isActive ? (
                      <span className="badge-green">待执行</span>
                    ) : (
                      <span className="badge-gray">已过期</span>
                    )}
                  </td>
                  <td className="text-right">
                    <div className="flex items-center justify-end gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
                      <button 
                        className="p-1.5 rounded hover:bg-background-hover text-text-secondary hover:text-text-primary"
                        title="查看详情"
                      >
                        <Eye className="w-4 h-4" />
                      </button>
                      {!signal.isExecuted && (
                        <button 
                          className="p-1.5 rounded bg-accent-success/20 text-accent-success hover:bg-accent-success/30"
                          title="执行"
                        >
                          <Play className="w-4 h-4" />
                        </button>
                      )}
                      <button 
                        className="p-1.5 rounded hover:bg-background-hover text-text-secondary hover:text-accent-danger"
                        title="忽略"
                      >
                        <Ban className="w-4 h-4" />
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </Layout>
  );
}
