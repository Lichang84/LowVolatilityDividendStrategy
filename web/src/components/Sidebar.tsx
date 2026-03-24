import { 
  Bell, 
  PieChart, 
  LineChart, 
  Settings,
  Menu,
  X,
  TrendingUp,
  Activity
} from 'lucide-react';
import { NavLink, useLocation } from 'react-router-dom';
import { useAppStore } from '../store';

const navItems = [
  { path: '/', label: '信号看板', icon: Bell },
  { path: '/portfolio', label: '投资组合', icon: PieChart },
  { path: '/research', label: '回测研究', icon: LineChart },
  { path: '/settings', label: '设置', icon: Settings },
];

export function Sidebar() {
  const { sidebarCollapsed, toggleSidebar, activeSignalCount } = useAppStore();
  const location = useLocation();

  return (
    <aside 
      className={`
        fixed left-0 top-0 h-full bg-background-card border-r border-background-border
        transition-all duration-300 ease-in-out z-50
        ${sidebarCollapsed ? 'w-16' : 'w-64'}
      `}
    >
      {/* Logo */}
      <div className="h-16 flex items-center justify-between px-4 border-b border-background-border">
        {!sidebarCollapsed && (
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-500 to-green-500 flex items-center justify-center">
              <TrendingUp className="w-5 h-5 text-white" />
            </div>
            <span className="font-semibold text-text-primary">低波红利</span>
          </div>
        )}
        <button 
          onClick={toggleSidebar}
          className="p-2 rounded-lg hover:bg-background-hover text-text-secondary hover:text-text-primary transition-colors"
        >
          {sidebarCollapsed ? <Menu className="w-5 h-5" /> : <X className="w-5 h-5" />}
        </button>
      </div>

      {/* Navigation */}
      <nav className="p-2 space-y-1">
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = location.pathname === item.path;
          
          return (
            <NavLink
              key={item.path}
              to={item.path}
              className={`
                flex items-center gap-3 px-3 py-2.5 rounded-lg transition-all duration-200
                ${isActive 
                  ? 'bg-accent-primary/20 text-accent-primary border border-accent-primary/30' 
                  : 'text-text-secondary hover:text-text-primary hover:bg-background-hover'
                }
                ${sidebarCollapsed ? 'justify-center' : ''}
              `}
            >
              <div className="relative">
                <Icon className="w-5 h-5" />
                {item.path === '/' && activeSignalCount > 0 && (
                  <span className="absolute -top-1 -right-1 w-4 h-4 bg-accent-danger rounded-full text-[10px] flex items-center justify-center text-white font-medium">
                    {activeSignalCount > 9 ? '9+' : activeSignalCount}
                  </span>
                )}
              </div>
              {!sidebarCollapsed && (
                <span className="font-medium text-sm">{item.label}</span>
              )}
            </NavLink>
          );
        })}
      </nav>

      {/* Market Status Footer */}
      {!sidebarCollapsed && (
        <div className="absolute bottom-0 left-0 right-0 p-4 border-t border-background-border">
          <div className="bg-background-main rounded-lg p-3">
            <div className="flex items-center justify-between mb-2">
              <span className="text-small text-text-muted">股债利差</span>
              <Activity className="w-4 h-4 text-accent-success" />
            </div>
            <div className="text-title font-mono text-accent-success">2.35%</div>
            <div className="text-small text-text-muted mt-1">市场状态: 积极</div>
          </div>
        </div>
      )}
    </aside>
  );
}
