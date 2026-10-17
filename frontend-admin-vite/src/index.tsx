import React from 'react';
import ReactDOM from 'react-dom/client';
import { BrowserRouter } from 'react-router-dom'; // 1. استيراد BrowserRouter
import './index.css';
import App from './App';
import { reportWebVitals } from './reportWebVitals';
import './index.css';

const root = ReactDOM.createRoot(
  document.getElementById('root') as HTMLElement
);

root.render(
  <React.StrictMode>
    {/* 2. تغليف App بـ BrowserRouter */}
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </React.StrictMode>
);

// يمكنك الاحتفاظ بقياس الأداء أو إزالته
reportWebVitals();