import { Layout } from '../components/Layout';
import { 
  Settings as SettingsIcon, 
  Database, 
  Bell,
  Save
} from 'lucide-react';

export function SettingsPage() {
  return (
    <Layout>
      <div className="max-w-4xl mx-auto">
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-text-primary">设置</h1>
          <p className="text-text-muted mt-1">配置系统参数和个性化选项</p>
        </div>

        <div className="space-y-6">
          {/* Strategy Settings */}
          <div className="card">
            <div className="flex items-center gap-3 mb-6">
              <div className="p-2 rounded-lg bg-accent-primary/20">
                <SettingsIcon className="w-5 h-5 text-accent-primary" />
              </div>
              <h2 className="text-lg font-semibold text-text-primary">策略参数</h2>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label className="block text-sm text-text-muted mb-2">最小市值 (亿元)</label>
                <input
                  type="number"
                  defaultValue={1000}
                  className="w-full px-3 py-2 bg-background-main border border-background-border rounded-lg text-text-primary focus:outline-none focus:ring-2 focus:ring-accent-primary"
                />
              </div>

              <div>
                <label className="block text-sm text-text-muted mb-2">最小股息率 (%)</label>
                <input
                  type="number"
                  step="0.1"
                  defaultValue={4.0}
                  className="w-full px-3 py-2 bg-background-main border border-background-border rounded-lg text-text-primary focus:outline-none focus:ring-2 focus:ring-accent-primary"
                />
              </div>

              <div>
                <label className="block text-sm text-text-muted mb-2">最大股息支付率 (%)</label>
                <input
                  type="number"
                  defaultValue={70}
                  className="w-full px-3 py-2 bg-background-main border border-background-border rounded-lg text-text-primary focus:outline-none focus:ring-2 focus:ring-accent-primary"
                />
              </div>

              <div>
                <label className="block text-sm text-text-muted mb-2">止损比例 (%)</label>
                <input
                  type="number"
                  defaultValue={15}
                  className="w-full px-3 py-2 bg-background-main border border-background-border rounded-lg text-text-primary focus:outline-none focus:ring-2 focus:ring-accent-primary"
                />
              </div>
            </div>
          </div>

          {/* Database Settings */}
          <div className="card">
            <div className="flex items-center gap-3 mb-6">
              <div className="p-2 rounded-lg bg-accent-success/20">
                <Database className="w-5 h-5 text-accent-success" />
              </div>
              <h2 className="text-lg font-semibold text-text-primary">数据库</h2>
            </div>

            <div className="space-y-4">
              <div className="flex items-center justify-between py-3 border-b border-background-border">
                <div>
                  <div className="font-medium text-text-primary">数据库引擎</div>
                  <div className="text-sm text-text-muted">当前使用 SQLite</div>
                </div>
                <select className="px-3 py-2 bg-background-main border border-background-border rounded-lg text-text-primary">
                  <option value="sqlite">SQLite</option>
                  <option value="duckdb" disabled>DuckDB (预留)</option>
                </select>
              </div>

              <div className="flex items-center justify-between py-3 border-b border-background-border">
                <div>
                  <div className="font-medium text-text-primary">数据更新</div>
                  <div className="text-sm text-text-muted">上次更新: 2025-03-14 10:30</div>
                </div>
                <button className="px-4 py-2 bg-accent-primary text-white rounded-lg hover:bg-blue-600 transition-colors">
                  立即更新
                </button>
              </div>
            </div>
          </div>

          {/* Notification Settings */}
          <div className="card">
            <div className="flex items-center gap-3 mb-6">
              <div className="p-2 rounded-lg bg-accent-warning/20">
                <Bell className="w-5 h-5 text-accent-warning" />
              </div>
              <h2 className="text-lg font-semibold text-text-primary">通知设置</h2>
            </div>

            <div className="space-y-4">
              {[
                { label: '新信号提醒', desc: '当系统生成新的交易信号时通知', default: true },
                { label: '价格预警', desc: '股票价格达到设定阈值时通知', default: true },
                { label: '财报更新', desc: '持仓股票发布财报时通知', default: false },
                { label: '系统更新', desc: '数据更新完成时通知', default: true },
              ].map((item) => (
                <div key={item.label} className="flex items-center justify-between py-3 border-b border-background-border last:border-0">
                  <div>
                    <div className="font-medium text-text-primary">{item.label}</div>
                    <div className="text-sm text-text-muted">{item.desc}</div>
                  </div>
                  <label className="relative inline-flex items-center cursor-pointer">
                    <input type="checkbox" defaultChecked={item.default} className="sr-only peer" />
                    <div className="w-11 h-6 bg-background-hover peer-focus:outline-none peer-focus:ring-2 peer-focus:ring-accent-primary rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-accent-primary"></div>
                  </label>
                </div>
              ))}
            </div>
          </div>

          {/* Save Button */}
          <div className="flex justify-end">
            <button className="flex items-center gap-2 px-6 py-3 bg-accent-success text-white rounded-lg font-medium hover:bg-green-600 transition-colors">
              <Save className="w-4 h-4" />
              保存设置
            </button>
          </div>
        </div>
      </div>
    </Layout>
  );
}
