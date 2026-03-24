import { Bell, Search, User, RefreshCw } from 'lucide-react';
import { useAppStore } from '../store';

export function Header() {
  const { sidebarCollapsed } = useAppStore();

  return (
    <header 
      className={`
        fixed top-0 right-0 h-16 bg-background-card border-b border-background-border
        transition-all duration-300 ease-in-out z-40
        ${sidebarCollapsed ? 'left-16' : 'left-64'}
      `}
    >
      <div className="h-full flex items-center justify-between px-6">
        {/* Left: Page Title & Breadcrumb */}
        <div className="flex items-center gap-4">
          <h1 className="text-lg font-semibold text-text-primary">低波红利量化策略</h1>
          <span className="text-text-muted">/</span>
          <span className="text-text-secondary">信号看板</span>
        </div>

        {/* Right: Actions */}
        <div className="flex items-center gap-3">
          {/* Search */}
          <div className="relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-text-muted" />
            <input
              type="text"
              placeholder="搜索股票代码或名称..."
              className="w-64 pl-10 pr-4 py-2 bg-background-main border border-background-border rounded-lg text-sm text-text-primary placeholder:text-text-muted focus:outline-none focus:ring-2 focus:ring-accent-primary focus:border-transparent"
            />
          </div>

          {/* Refresh Button */}
          <button className="p-2 rounded-lg hover:bg-background-hover text-text-secondary hover:text-text-primary transition-colors">
            <RefreshCw className="w-5 h-5" />
          </button>

          {/* Notifications */}
          <button className="relative p-2 rounded-lg hover:bg-background-hover text-text-secondary hover:text-text-primary transition-colors">
            <Bell className="w-5 h-5" />
            <span className="absolute top-1 right-1 w-2 h-2 bg-accent-danger rounded-full"></span>
          </button>

          {/* User */}
          <button className="flex items-center gap-2 p-2 rounded-lg hover:bg-background-hover text-text-secondary hover:text-text-primary transition-colors">
            <div className="w-8 h-8 rounded-full bg-accent-primary/20 flex items-center justify-center">
              <User className="w-4 h-4 text-accent-primary" />
            </div>
          </button>
        </div>
      </div>
    </header>
  );
}
