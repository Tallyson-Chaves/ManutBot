// frontend/src/main.jsx

import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App.jsx';
import './index.css';
// Importações do MUI
import { ThemeProvider } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import theme from './theme'; // Importa o tema criado

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    {/* 1. Aplica o tema customizado */}
    <ThemeProvider theme={theme}>
      {/* 2. CssBaseline reseta o CSS para um padrão consistente (como um normalize.css) */}
      <CssBaseline />
      <App />
    </ThemeProvider>
  </React.StrictMode>,
);
