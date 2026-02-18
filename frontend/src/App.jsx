import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import LandingPageWelcome from './pages/LandingPageWelcome';
import SellerAllocationPage from './pages/SellerAllocationPage';
import MainPageInfographics from './pages/MainPageInfographics';

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<LandingPageWelcome />} />
        <Route path="/dashboard" element={<LandingPageWelcome />} />
        <Route path="/allocation" element={<SellerAllocationPage />} />
        <Route path="/mainpage" element={<MainPageInfographics />} />
        <Route path="/mainpage-infographics" element={<MainPageInfographics />} />
      </Routes>
    </Router>
  );
}

export default App;
