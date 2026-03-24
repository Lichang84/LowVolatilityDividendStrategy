import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Signals API
export const signalsApi = {
  getSignals: (params?: { signal_type?: string; active?: boolean }) =>
    api.get('/signals', { params }),
  
  scanSignals: () =>
    api.post('/signals/scan'),
  
  executeSignal: (id: number, data: { executed_price: number; shares: number }) =>
    api.post(`/signals/${id}/execute`, data),
};

// Portfolio API
export const portfolioApi = {
  getSummary: () =>
    api.get('/portfolio/summary'),
  
  getHoldings: () =>
    api.get('/portfolio/holdings'),
  
  executeTrade: (data: {
    code: string;
    action: '买入' | '卖出';
    shares: number;
    price: number;
    position_type: '底仓' | '波段';
  }) =>
    api.post('/portfolio/trade', data),
};

// Stocks API
export const stocksApi = {
  getStocks: (params?: { sector?: string; limit?: number; search?: string }) =>
    api.get('/stocks', { params }),
  
  getStockDetail: (code: string) =>
    api.get(`/stocks/${code}`),
  
  getStockPrices: (code: string, period?: string) =>
    api.get(`/stocks/${code}/prices`, { params: { period } }),
};
