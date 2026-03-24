import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { SignalsPage } from './pages/Signals';
import { PortfolioPage } from './pages/Portfolio';
import { ResearchPage } from './pages/Research';
import { SettingsPage } from './pages/Settings';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<SignalsPage />} />
        <Route path="/portfolio" element={<PortfolioPage />} />
        <Route path="/research" element={<ResearchPage />} />
        <Route path="/settings" element={<SettingsPage />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
