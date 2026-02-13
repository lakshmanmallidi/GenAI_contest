import { useState } from 'react';
import {
  Box,
  Container,
  Typography,
  TextField,
  Button,
  Paper,
  IconButton,
  InputAdornment,
  Alert,
  Divider,
  Chip,
} from '@mui/material';
import {
  Add as AddIcon,
  Remove as RemoveIcon,
  ContentCopy as CopyIcon,
  CheckCircle as CheckIcon,
  Groups as TeamIcon,
  Person as PersonIcon,
} from '@mui/icons-material';
import { motion, AnimatePresence } from 'framer-motion';
import { Link, useNavigate } from 'react-router-dom';
import { useSnackbar } from 'notistack';
import Confetti from 'react-confetti';
import { useAuth } from '../contexts/AuthContext';
import { AnimatedBackground, Navbar, LoadingSpinner } from '../components/common';

const MotionBox = motion.create(Box);
const MotionPaper = motion.create(Paper);

const Register = () => {
  const [teamName, setTeamName] = useState('');
  const [participants, setParticipants] = useState(['']);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState(null);
  const [copied, setCopied] = useState(false);

  const { register } = useAuth();
  const navigate = useNavigate();
  const { enqueueSnackbar } = useSnackbar();

  const addParticipant = () => {
    if (participants.length < 4) {
      setParticipants([...participants, '']);
    }
  };

  const removeParticipant = (index) => {
    if (participants.length > 1) {
      setParticipants(participants.filter((_, i) => i !== index));
    }
  };

  const updateParticipant = (index, value) => {
    const updated = [...participants];
    updated[index] = value;
    setParticipants(updated);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    // Validation
    if (!teamName.trim()) {
      setError('Team name is required');
      return;
    }

    const validParticipants = participants.filter((p) => p.trim());
    if (validParticipants.length === 0) {
      setError('At least one participant is required');
      return;
    }

    setLoading(true);

    try {
      const result = await register(teamName.trim(), validParticipants);

      if (result.success) {
        setSuccess({
          teamCode: result.teamCode,
          teamName: result.teamName,
        });
        enqueueSnackbar('Team registered successfully!', { variant: 'success' });
      } else {
        setError(result.error);
      }
    } catch (err) {
      setError('Registration failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const copyTeamCode = () => {
    if (success?.teamCode) {
      navigator.clipboard.writeText(success.teamCode);
      setCopied(true);
      enqueueSnackbar('Team code copied to clipboard!', { variant: 'info' });
      setTimeout(() => setCopied(false), 2000);
    }
  };

  const proceedToLogin = () => {
    navigate('/login', { state: { teamCode: success.teamCode } });
  };

  if (loading) {
    return <LoadingSpinner fullScreen message="Creating your team..." />;
  }

  return (
    <Box sx={{ minHeight: '100vh' }}>
      <AnimatedBackground />
      <Navbar />

      {success && <Confetti recycle={false} numberOfPieces={500} />}

      <Container maxWidth="sm" sx={{ pt: 8, pb: 4 }}>
        <AnimatePresence mode="wait">
          {!success ? (
            <MotionBox
              key="form"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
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
                  <TeamIcon sx={{ fontSize: 40, color: 'white' }} />
                </MotionBox>
                <Typography variant="h3" sx={{ fontWeight: 700, mb: 1 }}>
                  Register Your Team
                </Typography>
                <Typography variant="body1" color="text.secondary">
                  Form a team of up to 4 members and compete together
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
                    label="Team Name"
                    value={teamName}
                    onChange={(e) => setTeamName(e.target.value)}
                    sx={{ mb: 3 }}
                    placeholder="Enter a creative team name"
                    InputProps={{
                      startAdornment: (
                        <InputAdornment position="start">
                          <TeamIcon sx={{ color: 'text.secondary' }} />
                        </InputAdornment>
                      ),
                    }}
                  />

                  <Divider sx={{ my: 3 }}>
                    <Chip label="Team Members" size="small" />
                  </Divider>

                  <Box sx={{ mb: 3 }}>
                    <AnimatePresence>
                      {participants.map((participant, index) => (
                        <MotionBox
                          key={index}
                          initial={{ opacity: 0, x: -20 }}
                          animate={{ opacity: 1, x: 0 }}
                          exit={{ opacity: 0, x: 20 }}
                          transition={{ duration: 0.2 }}
                          sx={{ display: 'flex', gap: 1, mb: 2 }}
                        >
                          <TextField
                            fullWidth
                            label={`Member ${index + 1}`}
                            value={participant}
                            onChange={(e) => updateParticipant(index, e.target.value)}
                            placeholder="Enter participant name"
                            InputProps={{
                              startAdornment: (
                                <InputAdornment position="start">
                                  <PersonIcon sx={{ color: 'text.secondary' }} />
                                </InputAdornment>
                              ),
                            }}
                          />
                          {participants.length > 1 && (
                            <IconButton
                              onClick={() => removeParticipant(index)}
                              sx={{
                                color: 'error.main',
                                '&:hover': {
                                  backgroundColor: 'rgba(239, 68, 68, 0.1)',
                                },
                              }}
                            >
                              <RemoveIcon />
                            </IconButton>
                          )}
                        </MotionBox>
                      ))}
                    </AnimatePresence>

                    {participants.length < 4 && (
                      <Button
                        startIcon={<AddIcon />}
                        onClick={addParticipant}
                        sx={{
                          color: 'primary.main',
                          '&:hover': {
                            backgroundColor: 'rgba(99, 102, 241, 0.1)',
                          },
                        }}
                      >
                        Add Member ({participants.length}/4)
                      </Button>
                    )}
                  </Box>

                  <Button
                    fullWidth
                    type="submit"
                    variant="contained"
                    size="large"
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
                    Create Team
                  </Button>
                </form>

                <Box sx={{ mt: 3, textAlign: 'center' }}>
                  <Typography variant="body2" color="text.secondary">
                    Already have a team?{' '}
                    <Button
                      component={Link}
                      to="/login"
                      sx={{ fontWeight: 600 }}
                    >
                      Login here
                    </Button>
                  </Typography>
                </Box>
              </MotionPaper>
            </MotionBox>
          ) : (
            <MotionBox
              key="success"
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ type: 'spring' }}
            >
              <MotionPaper
                sx={{
                  p: 5,
                  borderRadius: 4,
                  background: 'linear-gradient(135deg, rgba(16, 185, 129, 0.15) 0%, rgba(30, 41, 59, 0.9) 100%)',
                  border: '1px solid rgba(16, 185, 129, 0.3)',
                  textAlign: 'center',
                }}
              >
                <MotionBox
                  initial={{ scale: 0 }}
                  animate={{ scale: 1 }}
                  transition={{ type: 'spring', delay: 0.2 }}
                  sx={{
                    width: 80,
                    height: 80,
                    borderRadius: '50%',
                    background: 'linear-gradient(135deg, #10b981 0%, #34d399 100%)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    mx: 'auto',
                    mb: 3,
                  }}
                >
                  <CheckIcon sx={{ fontSize: 40, color: 'white' }} />
                </MotionBox>

                <Typography variant="h4" sx={{ fontWeight: 700, mb: 1 }}>
                  Team Created! 🎉
                </Typography>
                <Typography variant="body1" color="text.secondary" sx={{ mb: 4 }}>
                  Welcome, <strong>{success.teamName}</strong>! Share your team code with your teammates.
                </Typography>

                <Box
                  sx={{
                    p: 3,
                    borderRadius: 3,
                    backgroundColor: 'rgba(0, 0, 0, 0.3)',
                    border: '2px dashed rgba(99, 102, 241, 0.5)',
                    mb: 4,
                  }}
                >
                  <Typography variant="overline" color="text.secondary">
                    Your Team Code
                  </Typography>
                  <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 2 }}>
                    <Typography
                      variant="h3"
                      sx={{
                        fontFamily: 'monospace',
                        fontWeight: 700,
                        letterSpacing: 4,
                        background: 'linear-gradient(135deg, #6366f1 0%, #a855f7 100%)',
                        WebkitBackgroundClip: 'text',
                        WebkitTextFillColor: 'transparent',
                      }}
                    >
                      {success.teamCode}
                    </Typography>
                    <IconButton
                      onClick={copyTeamCode}
                      sx={{
                        color: copied ? 'secondary.main' : 'primary.main',
                        transition: 'color 0.3s',
                      }}
                    >
                      {copied ? <CheckIcon /> : <CopyIcon />}
                    </IconButton>
                  </Box>
                </Box>

                <Button
                  fullWidth
                  variant="contained"
                  size="large"
                  onClick={proceedToLogin}
                  sx={{
                    py: 1.5,
                    fontWeight: 600,
                    borderRadius: 2,
                    background: 'linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%)',
                  }}
                >
                  Proceed to Login
                </Button>
              </MotionPaper>
            </MotionBox>
          )}
        </AnimatePresence>
      </Container>
    </Box>
  );
};

export default Register;
