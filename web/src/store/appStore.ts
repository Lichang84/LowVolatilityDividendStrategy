import { create } from 'zustand';
import type { Signal, PortfolioPosition, PortfolioSummary, MarketIndicator } from '../types';

interface AppState {
  // Market status
  marketIndicator: MarketIndicator | null;
  setMarketIndicator: (indicator: MarketIndicator) => void;
  
  // Signals
  signals: Signal[];
  setSignals: (signals: Signal[]) => void;
  activeSignalCount: number;
  
  // Portfolio
  portfolio: PortfolioPosition[];
  setPortfolio: (positions: PortfolioPosition[]) => void;
  portfolioSummary: PortfolioSummary | null;
  setPortfolioSummary: (summary: PortfolioSummary) => void;
  
  // UI State
  sidebarCollapsed: boolean;
  toggleSidebar: () => void;
  
  // Loading states
  isLoadingSignals: boolean;
  setIsLoadingSignals: (loading: boolean) => void;
  isLoadingPortfolio: boolean;
  setIsLoadingPortfolio: (loading: boolean) => void;
}

export const useAppStore = create<AppState>((set) => ({
  // Market status
  marketIndicator: null,
  setMarketIndicator: (indicator) => set({ marketIndicator: indicator }),
  
  // Signals
  signals: [],
  setSignals: (signals) => set({ 
    signals,
    activeSignalCount: signals.filter(s => s.isActive && !s.isExecuted).length
  }),
  activeSignalCount: 0,
  
  // Portfolio
  portfolio: [],
  setPortfolio: (portfolio) => set({ portfolio }),
  portfolioSummary: null,
  setPortfolioSummary: (summary) => set({ portfolioSummary: summary }),
  
  // UI State
  sidebarCollapsed: false,
  toggleSidebar: () => set((state) => ({ sidebarCollapsed: !state.sidebarCollapsed })),
  
  // Loading states
  isLoadingSignals: false,
  setIsLoadingSignals: (loading) => set({ isLoadingSignals: loading }),
  isLoadingPortfolio: false,
  setIsLoadingPortfolio: (loading) => set({ isLoadingPortfolio: loading }),
}));
