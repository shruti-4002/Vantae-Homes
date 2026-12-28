import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { Navbar } from './Navbar';
import { HomePage } from './HomePage';
import { PropertyDetailPage } from './PropertyDetailPage';
import { DashboardPage } from './DashboardPage';
import { ChatWidget } from './ChatWidget';

function App() {
  return (
    <BrowserRouter>
      <Navbar />
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/properties/:slug" element={<PropertyDetailPage />} />
        <Route path="/dashboard" element={<DashboardPage />} />
      </Routes>
      <ChatWidget />
    </BrowserRouter>
  );
}

export default App;
