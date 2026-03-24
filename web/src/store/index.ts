import { useAppStore } from './appStore';

// Re-export for convenience
export { useAppStore };

// Derived selectors
export const useActiveSignals = () => {
  const signals = useAppStore((state) => state.signals);
  return signals.filter(s => s.isActive && !s.isExecuted);
};

export const useSignalStats = () => {
  const signals = useAppStore((state) => state.signals);
  const active = signals.filter(s => s.isActive && !s.isExecuted);
  
  return {
    total: signals.length,
    active: active.length,
    yuexiaxi: active.filter(s => s.signalType === '月下吸').length,
    longhuitou: active.filter(s => s.signalType === '龙回头').length,
    takeProfit: active.filter(s => s.signalType === '止盈卖出').length,
    stopLoss: active.filter(s => s.signalType === '止损卖出').length,
  };
};

export const usePortfolioValue = () => {
  const summary = useAppStore((state) => state.portfolioSummary);
  return summary?.totalAsset ?? 0;
};
