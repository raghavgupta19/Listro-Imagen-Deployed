import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import LandingPageWelcome from './pages/LandingPageWelcome';
import SellerAllocationPage from './pages/SellerAllocationPage';
import MainPageInfographics from './pages/MainPageInfographics';
import ImageOnlyPage from './pages/ImageOnlyPage';

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<LandingPageWelcome />} />
        <Route path="/dashboard" element={<LandingPageWelcome />} />
        <Route path="/allocation" element={<SellerAllocationPage />} />
        <Route path="/mainpage" element={<MainPageInfographics />} />
        <Route path="/mainpage-infographics" element={<MainPageInfographics />} />
        <Route path="/image-only" element={<ImageOnlyPage />} />
      </Routes>
    </Router>
  );
}

export default App;
