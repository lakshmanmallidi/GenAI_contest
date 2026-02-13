import { useEffect } from 'react';
import { Box, Container, Typography, Button, Paper, Chip, Grid } from '@mui/material';
import { motion } from 'framer-motion';
import { Link, useNavigate } from 'react-router-dom';
import {
  RocketLaunch as RocketIcon,
  EmojiEvents as TrophyIcon,
  Psychology as BrainIcon,
  Code as CodeIcon,
  Search as SearchIcon,
  Groups as TeamIcon,
  ArrowForward as ArrowIcon,
  Star as StarIcon,
} from '@mui/icons-material';
import { AnimatedBackground } from '../components/common';
import { useAuth } from '../contexts/AuthContext';

const MotionBox = motion.create(Box);
const MotionPaper = motion.create(Paper);
const MotionTypography = motion.create(Typography);

const features = [
  {
    icon: BrainIcon,
    title: 'RAG Challenge',
    description: 'Test your Retrieval-Augmented Generation skills with real AI questions',
    points: 10,
    gradient: 'linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%)',
  },
  {
    icon: CodeIcon,
    title: 'MCP Tools',
    description: 'Master Model Context Protocol by using AI-powered tools',
    points: 10,
    gradient: 'linear-gradient(135deg, #10b981 0%, #34d399 100%)',
  },
  {
    icon: SearchIcon,
    title: 'Token Hunt',
    description: 'Find hidden tokens throughout the RAG knowledge base',
    points: 10,
    gradient: 'linear-gradient(135deg, #f59e0b 0%, #fbbf24 100%)',
  },
];

const Landing = () => {
  const navigate = useNavigate();
  const { isAuthenticated } = useAuth();

  // Redirect to dashboard if already logged in
  useEffect(() => {
    if (isAuthenticated) {
      navigate('/dashboard');
    }
  }, [isAuthenticated, navigate]);

  return (
    <Box sx={{ minHeight: '100vh', position: 'relative' }}>
      <AnimatedBackground variant="gradient" />

      {/* Hero Section */}
      <Container maxWidth="lg" sx={{ pt: { xs: 4, sm: 6, md: 12 }, pb: { xs: 4, md: 8 }, px: { xs: 2, sm: 3 } }}>
        <Box sx={{ textAlign: 'center', mb: 10 }}>
          {/* Badge */}
          <MotionBox
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
            sx={{ mb: 3 }}
          >
            <Chip
              icon={<RocketIcon sx={{ fontSize: 18 }} />}
              label="GenAI Workshop 2024"
              sx={{
                background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.2) 0%, rgba(139, 92, 246, 0.2) 100%)',
                border: '1px solid rgba(99, 102, 241, 0.3)',
                color: 'white',
                fontWeight: 600,
                py: 2,
                px: 1,
              }}
            />
          </MotionBox>

          {/* Main Title */}
          <MotionTypography
            variant="h1"
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.1 }}
            sx={{
              fontSize: { xs: '2.5rem', md: '4rem', lg: '5rem' },
              fontWeight: 800,
              mb: 3,
              lineHeight: 1.1,
            }}
          >
            <Box
              component="span"
              sx={{
                background: 'linear-gradient(135deg, #ffffff 0%, #e2e8f0 100%)',
                WebkitBackgroundClip: 'text',
                WebkitTextFillColor: 'transparent',
              }}
            >
              Master AI Tools.
            </Box>
            <br />
            <Box
              component="span"
              sx={{
                background: 'linear-gradient(135deg, #6366f1 0%, #a855f7 50%, #ec4899 100%)',
                WebkitBackgroundClip: 'text',
                WebkitTextFillColor: 'transparent',
              }}
            >
              Win the Contest.
            </Box>
          </MotionTypography>

          {/* Subtitle */}
          <MotionTypography
            variant="h5"
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.2 }}
            sx={{
              color: 'text.secondary',
              maxWidth: 600,
              mx: 'auto',
              mb: 5,
              fontWeight: 400,
              lineHeight: 1.6,
            }}
          >
            Put your GenAI knowledge to the test with RAG, MCP tools, and a thrilling token hunt. 
            Compete with your team for the top spot!
          </MotionTypography>

          {/* CTA Buttons */}
          <MotionBox
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.3 }}
            sx={{ display: 'flex', gap: 2, justifyContent: 'center', flexWrap: 'wrap' }}
          >
            <Button
              component={Link}
              to="/register"
              variant="contained"
              size="large"
              endIcon={<ArrowIcon />}
              sx={{
                py: 2,
                px: 4,
                fontSize: '1.1rem',
                fontWeight: 600,
                borderRadius: 3,
                background: 'linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%)',
                boxShadow: '0 8px 32px rgba(99, 102, 241, 0.4)',
                '&:hover': {
                  background: 'linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%)',
                  transform: 'translateY(-2px)',
                  boxShadow: '0 12px 40px rgba(99, 102, 241, 0.5)',
                },
                transition: 'all 0.3s ease',
              }}
            >
              Register Your Team
            </Button>
            <Button
              component={Link}
              to="/leaderboard"
              variant="outlined"
              size="large"
              startIcon={<TrophyIcon />}
              sx={{
                py: 2,
                px: 4,
                fontSize: '1.1rem',
                fontWeight: 600,
                borderRadius: 3,
                borderColor: 'rgba(255, 255, 255, 0.3)',
                color: 'white',
                '&:hover': {
                  borderColor: 'primary.main',
                  backgroundColor: 'rgba(99, 102, 241, 0.1)',
                },
              }}
            >
              View Leaderboard
            </Button>
          </MotionBox>
        </Box>

        {/* Features Grid */}
        <MotionBox
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.4 }}
        >
          <Grid container spacing={{ xs: 2, md: 3 }}>
            {features.map((feature, index) => (
              <Grid item xs={12} sm={6} md={4} key={feature.title}>
                <MotionPaper
                  whileHover={{ y: -8, scale: 1.02 }}
                  transition={{ duration: 0.3 }}
                  sx={{
                    p: 4,
                    height: '100%',
                    borderRadius: 4,
                    background: 'linear-gradient(135deg, rgba(30, 41, 59, 0.8) 0%, rgba(15, 23, 42, 0.9) 100%)',
                    border: '1px solid rgba(255, 255, 255, 0.1)',
                    backdropFilter: 'blur(10px)',
                    position: 'relative',
                    overflow: 'hidden',
                    cursor: 'pointer',
                    '&::before': {
                      content: '""',
                      position: 'absolute',
                      top: 0,
                      left: 0,
                      right: 0,
                      height: 4,
                      background: feature.gradient,
                    },
                  }}
                >
                  {/* Icon */}
                  <Box
                    sx={{
                      width: 64,
                      height: 64,
                      borderRadius: 3,
                      background: feature.gradient,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      mb: 3,
                      boxShadow: `0 8px 24px ${feature.gradient.includes('#6366f1') ? 'rgba(99, 102, 241, 0.3)' : feature.gradient.includes('#10b981') ? 'rgba(16, 185, 129, 0.3)' : 'rgba(245, 158, 11, 0.3)'}`,
                    }}
                  >
                    <feature.icon sx={{ color: 'white', fontSize: 32 }} />
                  </Box>

                  {/* Content */}
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 2, flexWrap: 'wrap', gap: 1 }}>
                    <Typography variant="h5" sx={{ fontWeight: 700 }}>
                      {feature.title}
                    </Typography>
                    <Chip
                      icon={<StarIcon sx={{ fontSize: 14 }} />}
                      label={`${feature.points} pts`}
                      size="small"
                      sx={{
                        background: 'rgba(255, 255, 255, 0.1)',
                        fontWeight: 600,
                      }}
                    />
                  </Box>

                  <Typography variant="body1" color="text.secondary" sx={{ lineHeight: 1.7 }}>
                    {feature.description}
                  </Typography>
                </MotionPaper>
              </Grid>
            ))}
          </Grid>
        </MotionBox>

        {/* Stats Section */}
        <MotionBox
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.5 }}
          sx={{ mt: 10, textAlign: 'center' }}
        >
          <Grid container spacing={{ xs: 2, md: 4 }} justifyContent="center">
            {[
              { value: '30', label: 'Total Points' },
              { value: '3', label: 'Challenges' },
              { value: '∞', label: 'Fun Guaranteed' },
            ].map((stat, index) => (
              <Grid item xs={6} sm={4} md={3} key={stat.label}>
                <MotionBox
                  initial={{ scale: 0 }}
                  animate={{ scale: 1 }}
                  transition={{ delay: 0.6 + index * 0.1, type: 'spring' }}
                >
                  <Typography
                    variant="h2"
                    sx={{
                      fontWeight: 800,
                      background: 'linear-gradient(135deg, #6366f1 0%, #a855f7 100%)',
                      WebkitBackgroundClip: 'text',
                      WebkitTextFillColor: 'transparent',
                    }}
                  >
                    {stat.value}
                  </Typography>
                  <Typography variant="body1" color="text.secondary" sx={{ fontWeight: 500 }}>
                    {stat.label}
                  </Typography>
                </MotionBox>
              </Grid>
            ))}
          </Grid>
        </MotionBox>

        {/* Team Callout */}
        <MotionBox
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.7 }}
          sx={{ mt: 10 }}
        >
          <Paper
            sx={{
              p: { xs: 3, md: 5 },
              borderRadius: 4,
              background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.15) 0%, rgba(139, 92, 246, 0.1) 100%)',
              border: '1px solid rgba(99, 102, 241, 0.3)',
              textAlign: 'center',
            }}
          >
            <TeamIcon sx={{ fontSize: 48, color: 'primary.main', mb: 2 }} />
            <Typography variant="h4" sx={{ fontWeight: 700, mb: 2 }}>
              Form Your Team
            </Typography>
            <Typography variant="body1" color="text.secondary" sx={{ mb: 3, maxWidth: 500, mx: 'auto' }}>
              Register with up to 4 team members and compete together. 
              Share your team code with your teammates to join the contest!
            </Typography>
            <Button
              component={Link}
              to="/register"
              variant="contained"
              size="large"
              sx={{
                py: 1.5,
                px: 4,
                fontWeight: 600,
                borderRadius: 2,
                background: 'linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%)',
              }}
            >
              Get Started
            </Button>
          </Paper>
        </MotionBox>
      </Container>

      {/* Footer */}
      <Box
        sx={{
          py: 4,
          borderTop: '1px solid rgba(255, 255, 255, 0.1)',
          textAlign: 'center',
        }}
      >
        <Typography variant="body2" color="text.secondary">
          Built with ❤️ for GenAI Workshop 2024
        </Typography>
      </Box>
    </Box>
  );
};

export default Landing;
