import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { ThemeProvider, CssBaseline } from '@mui/material';
import { SnackbarProvider } from 'notistack';
import theme from './theme';
import { AuthProvider } from './contexts/AuthContext';
import { ProtectedRoute } from './components/common';
import {
  Landing,
  Register,
  Login,
  Dashboard,
  Leaderboard,
  Admin,
  RAGTask,
  MCPTask,
  TokenTask,
} from './pages';

function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <SnackbarProvider
        maxSnack={3}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'right' }}
        autoHideDuration={3000}
      >
        <BrowserRouter>
          <AuthProvider>
            <Routes>
              {/* Public Routes */}
              <Route path="/" element={<Landing />} />
              <Route path="/register" element={<Register />} />
              <Route path="/login" element={<Login />} />
              <Route path="/leaderboard" element={<Leaderboard />} />
              <Route path="/admin" element={<Admin />} />

              {/* Protected Routes */}
              <Route
                path="/dashboard"
                element={
                  <ProtectedRoute>
                    <Dashboard />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/tasks/rag"
                element={
                  <ProtectedRoute>
                    <RAGTask />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/tasks/mcp"
                element={
                  <ProtectedRoute>
                    <MCPTask />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/tasks/tokens"
                element={
                  <ProtectedRoute>
                    <TokenTask />
                  </ProtectedRoute>
                }
              />

              {/* Fallback */}
              <Route path="*" element={<Landing />} />
            </Routes>
          </AuthProvider>
        </BrowserRouter>
      </SnackbarProvider>
    </ThemeProvider>
  );
}

export default App;
