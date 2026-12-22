import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { CssBaseline, ThemeProvider, createTheme } from '@mui/material';
import App from './App.tsx';

const theme = createTheme({ colorSchemes: { dark: true } });

const root = document.getElementById('root');
if (!root) {
  throw new Error('The page has no root element.');
}

// The service worker makes the app installable and usable offline. The development server is
// left without one so hot reloads are never served from a stale cache.
if (import.meta.env.PROD && 'serviceWorker' in navigator) {
  void navigator.serviceWorker.register('sw.js');
}

createRoot(root).render(
  <StrictMode>
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <App />
    </ThemeProvider>
  </StrictMode>,
);
