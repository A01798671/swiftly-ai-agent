import { BrowserRouter, Routes, Route } from 'react-router-dom';
import SubmitTicket from './pages/SubmitTicket';
import Results from './pages/Results';
import './index.css';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<SubmitTicket />} />
        <Route path="/results" element={<Results />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
