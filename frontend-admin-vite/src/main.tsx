import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { BrowserRouter } from 'react-router-dom'; // ⬅️ هذا هو المطلوب
import './index.css';
import App from './App.tsx';

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <BrowserRouter>        {/* ✅ غلاف إلزامي لعمل Routes */}
      <App />
    </BrowserRouter>
  </StrictMode>
);
