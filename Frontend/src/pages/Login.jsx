import { useState, useEffect } from 'react';
import {
  Box,
  Container,
  Typography,
  TextField,
  Button,
  Paper,
  InputAdornment,
  Alert,
} from '@mui/material';
import {
  VpnKey as KeyIcon,
  Login as LoginIcon,
} from '@mui/icons-material';
import { motion } from 'framer-motion';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { useSnackbar } from 'notistack';
import { useAuth } from '../contexts/AuthContext';
import { AnimatedBackground, Navbar, LoadingSpinner } from '../components/common';

const MotionBox = motion.create(Box);
const MotionPaper = motion.create(Paper);

const Login = () => {
  const [teamCode, setTeamCode] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const { login, isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const { enqueueSnackbar } = useSnackbar();

  // Pre-fill team code if passed from registration
  useEffect(() => {
    if (location.state?.teamCode) {
      setTeamCode(location.state.teamCode);
    }
  }, [location.state]);

  // Redirect if already authenticated
  useEffect(() => {
    if (isAuthenticated) {
      navigate('/dashboard');
    }
  }, [isAuthenticated, navigate]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    if (!teamCode.trim()) {
      setError('Team code is required');
      return;
    }

    if (teamCode.length !== 6) {
      setError('Team code must be 6 characters');
      return;
    }

    setLoading(true);

    try {
      const result = await login(teamCode.toUpperCase());

      if (result.success) {
        enqueueSnackbar(`Welcome back, ${result.team_name}!`, { variant: 'success' });
        const from = location.state?.from?.pathname || '/dashboard';
        navigate(from);
      } else {
        setError(result.error);
      }
    } catch (err) {
      setError('Login failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <LoadingSpinner fullScreen message="Logging in..." />;
  }

  return (
    <Box sx={{ minHeight: '100vh' }}>
      <AnimatedBackground />
      <Navbar />

      <Container maxWidth="sm" sx={{ pt: 12, pb: 4 }}>
        <MotionBox
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <Box sx={{ textAlign: 'center', mb: 4 }}>
            <MotionBox
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              transition={{ type: 'spring', delay: 0.1 }}
              sx={{
                width: 80,
                height: 80,
                borderRadius: 4,
                background: 'linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                mx: 'auto',
                mb: 3,
                boxShadow: '0 8px 32px rgba(99, 102, 241, 0.4)',
              }}
            >
              <LoginIcon sx={{ fontSize: 40, color: 'white' }} />
            </MotionBox>
            <Typography variant="h3" sx={{ fontWeight: 700, mb: 1 }}>
              Welcome Back
            </Typography>
            <Typography variant="body1" color="text.secondary">
              Enter your team code to continue
            </Typography>
          </Box>

          <MotionPaper
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            sx={{
              p: 4,
              borderRadius: 4,
              background: 'linear-gradient(135deg, rgba(30, 41, 59, 0.9) 0%, rgba(15, 23, 42, 0.95) 100%)',
              border: '1px solid rgba(255, 255, 255, 0.1)',
              backdropFilter: 'blur(10px)',
            }}
          >
            {error && (
              <Alert severity="error" sx={{ mb: 3 }}>
                {error}
              </Alert>
            )}

            <form onSubmit={handleSubmit}>
              <TextField
                fullWidth
                label="Team Code"
                value={teamCode}
                onChange={(e) => setTeamCode(e.target.value.toUpperCase())}
                sx={{ mb: 3 }}
                placeholder="Enter 6-character code"
                inputProps={{
                  maxLength: 6,
                  style: {
                    textTransform: 'uppercase',
                    letterSpacing: 8,
                    fontSize: '1.5rem',
                    textAlign: 'center',
                    fontFamily: 'monospace',
                  },
                }}
                InputProps={{
                  startAdornment: (
                    <InputAdornment position="start">
                      <KeyIcon sx={{ color: 'text.secondary' }} />
                    </InputAdornment>
                  ),
                }}
              />

              <Button
                fullWidth
                type="submit"
                variant="contained"
                size="large"
                startIcon={<LoginIcon />}
                sx={{
                  py: 1.5,
                  fontWeight: 600,
                  borderRadius: 2,
                  background: 'linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%)',
                  boxShadow: '0 8px 24px rgba(99, 102, 241, 0.4)',
                  '&:hover': {
                    background: 'linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%)',
                  },
                }}
              >
                Login
              </Button>
            </form>

            <Box sx={{ mt: 3, textAlign: 'center' }}>
              <Typography variant="body2" color="text.secondary">
                Don't have a team?{' '}
                <Button
                  component={Link}
                  to="/register"
                  sx={{ fontWeight: 600 }}
                >
                  Register here
                </Button>
              </Typography>
            </Box>
          </MotionPaper>

          {/* Help text */}
          <MotionBox
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.4 }}
            sx={{ mt: 4, textAlign: 'center' }}
          >
            <Typography variant="body2" color="text.secondary">
              Your team code was provided when you registered.
              <br />
              Ask your team lead if you don't have it.
            </Typography>
          </MotionBox>
        </MotionBox>
      </Container>
    </Box>
  );
};

export default Login;
