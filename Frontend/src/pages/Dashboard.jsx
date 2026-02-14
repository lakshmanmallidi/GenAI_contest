import { useState, useEffect } from 'react';
import {
  Box,
  Container,
  Typography,
  Paper,
  Chip,
  LinearProgress,
  Avatar,
  AvatarGroup,
  Tooltip,
  Grid,
  Button,
  IconButton,
  Alert,
} from '@mui/material';
import {
  Psychology as RAGIcon,
  Code as MCPIcon,
  Search as TokenIcon,
  EmojiEvents as TrophyIcon,
  TrendingUp as TrendingIcon,
  Star as StarIcon,
  ContentCopy as CopyIcon,
  Key as KeyIcon,
  Visibility as VisibilityIcon,
  VisibilityOff as VisibilityOffIcon,
} from '@mui/icons-material';
import { useSnackbar } from 'notistack';
import { motion } from 'framer-motion';
import { useAuth } from '../contexts/AuthContext';
import { tasksAPI, leaderboardAPI } from '../services/api';
import { AnimatedBackground, Navbar, TaskCard, LoadingSpinner } from '../components/common';

const MotionBox = motion.create(Box);
const MotionPaper = motion.create(Paper);

const Dashboard = () => {
  const { team, refreshTeamInfo } = useAuth();
  const [taskStatus, setTaskStatus] = useState(null);
  const [rank, setRank] = useState(null);
  const [loading, setLoading] = useState(true);
  const [showToken, setShowToken] = useState(false);
  const { enqueueSnackbar } = useSnackbar();

  const authToken = localStorage.getItem('token') || '';

  const copyToken = () => {
    navigator.clipboard.writeText(authToken);
    enqueueSnackbar('Auth token copied to clipboard!', { variant: 'success' });
  };

  const maskToken = (token) => {
    if (!token || token.length < 20) return '***';
    return token.substring(0, 10) + '...' + token.substring(token.length - 10);
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 10000); // Refresh every 10 seconds
    return () => clearInterval(interval);
  }, []);

  const fetchData = async () => {
    try {
      const [statusRes, leaderboardRes] = await Promise.all([
        tasksAPI.getAllTasksStatus(),
        leaderboardAPI.get(100),
      ]);

      setTaskStatus(statusRes.data);

      // Find team's rank
      const teams = leaderboardRes.data.entries || [];
      const teamIndex = teams.findIndex((t) => t.team_id === team?.id);
      if (teamIndex !== -1) {
        setRank(teamIndex + 1);
      }

      refreshTeamInfo();
    } catch (error) {
      console.error('Failed to fetch data:', error);
    } finally {
      setLoading(false);
    }
  };

  const getTaskStatus = (taskNumber) => {
    if (!taskStatus || !taskStatus.tasks) return 'available';
    const task = taskStatus.tasks.find(t => t.task_number === taskNumber);
    if (!task) return 'available';
    if (task.is_completed) return 'completed';
    if (task.current_points > 0) return 'in-progress';
    return 'available';
  };

  const getTaskPoints = (taskNumber) => {
    if (!taskStatus || !taskStatus.tasks) return 0;
    const task = taskStatus.tasks.find(t => t.task_number === taskNumber);
    return task?.current_points || 0;
  };

  const tasks = [
    {
      taskNumber: 1,
      title: 'RAG Challenge',
      description: 'Test your understanding of Retrieval-Augmented Generation by answering 20 questions about historical stories and Swecha activities. Your answers will be evaluated using semantic similarity.',
      icon: RAGIcon,
      maxPoints: 10,
      route: '/tasks/rag',
      gradient: 'linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%)',
    },
    {
      taskNumber: 2,
      title: 'MCP Tools',
      description: 'Master the Model Context Protocol by using AI-powered tools. Register your team and vote for your favorite food using MCP tools.',
      icon: MCPIcon,
      maxPoints: 10,
      route: '/tasks/mcp',
      gradient: 'linear-gradient(135deg, #10b981 0%, #34d399 100%)',
    },
    {
      taskNumber: 3,
      title: 'Token Hunt',
      description: 'Search through the RAG knowledge base to find 5 hidden tokens. Each token is worth 2 points. Use your detective skills!',
      icon: TokenIcon,
      maxPoints: 10,
      route: '/tasks/tokens',
      gradient: 'linear-gradient(135deg, #f59e0b 0%, #fbbf24 100%)',
    },
  ];

  if (loading) {
    return <LoadingSpinner fullScreen message="Loading dashboard..." />;
  }

  const totalPoints = team?.total_score || 0;
  const maxPoints = 30;
  const progressPercent = (totalPoints / maxPoints) * 100;

  return (
    <Box sx={{ minHeight: '100vh' }}>
      <AnimatedBackground />
      <Navbar />

      <Container maxWidth="lg" sx={{ pt: { xs: 2, sm: 3, md: 4 }, pb: { xs: 4, md: 8 }, px: { xs: 2, sm: 3 } }}>
        {/* Welcome Header */}
        <MotionBox
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          sx={{ mb: 4 }}
        >
          <Grid container spacing={3} alignItems="center">
            <Grid item xs={12} md={8}>
              <Typography variant="h3" sx={{ fontWeight: 700, mb: 1, fontSize: { xs: '1.75rem', sm: '2.25rem', md: '3rem' } }}>
                Welcome,{' '}
                <Box
                  component="span"
                  sx={{
                    background: 'linear-gradient(135deg, #6366f1 0%, #a855f7 100%)',
                    WebkitBackgroundClip: 'text',
                    WebkitTextFillColor: 'transparent',
                  }}
                >
                  {team?.team_name}!
                </Box>
              </Typography>
              <Typography variant="body1" color="text.secondary">
                Complete all three tasks to maximize your score. Good luck!
              </Typography>
            </Grid>

            <Grid item xs={12} md={4}>
              {/* Team members */}
              {team?.participants && team.participants.length > 0 && (
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, justifyContent: { xs: 'flex-start', md: 'flex-end' } }}>
                  <AvatarGroup max={4}>
                    {team.participants.map((p, i) => (
                      <Tooltip key={i} title={p.name}>
                        <Avatar
                          sx={{
                            bgcolor: `hsl(${i * 60}, 70%, 50%)`,
                            fontWeight: 600,
                          }}
                        >
                          {p.name[0].toUpperCase()}
                        </Avatar>
                      </Tooltip>
                    ))}
                  </AvatarGroup>
                  <Typography variant="body2" color="text.secondary">
                    {team.participants.length} member{team.participants.length !== 1 ? 's' : ''}
                  </Typography>
                </Box>
              )}
            </Grid>
          </Grid>
        </MotionBox>

        {/* API Token Section */}
        <MotionPaper
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.05 }}
          sx={{
            p: 3,
            mb: 4,
            borderRadius: 3,
            background: 'linear-gradient(135deg, rgba(139, 92, 246, 0.15) 0%, rgba(30, 41, 59, 0.9) 100%)',
            border: '1px solid rgba(139, 92, 246, 0.3)',
          }}
        >
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 2, flexWrap: 'wrap' }}>            <Box
              sx={{
                width: 48,
                height: 48,
                borderRadius: 2,
                background: 'linear-gradient(135deg, #8b5cf6 0%, #a855f7 100%)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <KeyIcon sx={{ color: 'white' }} />
            </Box>
            <Box sx={{ flex: 1 }}>
              <Typography variant="h6" sx={{ fontWeight: 600, mb: 0.5 }}>
                API Authentication Token
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Use this token in your scripts to authenticate API requests
              </Typography>
            </Box>
          </Box>

          <Alert severity="info" sx={{ mb: 2 }}>
            <Typography variant="body2">
              <strong>For Python scripts:</strong> Set <code>AUTH_TOKEN = "your_token_here"</code>
            </Typography>
            <Typography variant="body2" sx={{ mt: 0.5 }}>
              <strong>For HTTP requests:</strong> Add header <code>Authorization: Bearer your_token_here</code>
            </Typography>
          </Alert>

          <Box
            sx={{
              display: 'flex',
              alignItems: 'center',
              gap: 1,
              p: 2,
              bgcolor: 'rgba(0, 0, 0, 0.4)',
              borderRadius: 2,
              fontFamily: 'monospace',
              flexWrap: { xs: 'wrap', sm: 'nowrap' },
            }}
          >
            <Typography
              variant="body2"
              sx={{
                flex: 1,
                fontFamily: 'monospace',
                color: '#a855f7',
                wordBreak: 'break-all',
                fontSize: '0.875rem',
              }}
            >
              {showToken ? authToken : maskToken(authToken)}
            </Typography>
            <IconButton
              size="small"
              onClick={() => setShowToken(!showToken)}
              sx={{ color: 'text.secondary' }}
            >
              {showToken ? <VisibilityOffIcon fontSize="small" /> : <VisibilityIcon fontSize="small" />}
            </IconButton>
            <Button
              size="small"
              variant="contained"
              startIcon={<CopyIcon />}
              onClick={copyToken}
              sx={{
                background: 'linear-gradient(135deg, #8b5cf6 0%, #a855f7 100%)',
                '&:hover': {
                  background: 'linear-gradient(135deg, #7c4ee8 0%, #9845e8 100%)',
                },
              }}
            >
              Copy
            </Button>
          </Box>
        </MotionPaper>

        {/* Stats Cards */}
        <Grid container spacing={{ xs: 2, md: 3 }} sx={{ mb: 4 }}>
          {/* Total Score */}
          <Grid item xs={12} sm={6} md={4}>
            <MotionPaper
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 }}
              sx={{
                p: 3,
                borderRadius: 3,
                background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.15) 0%, rgba(30, 41, 59, 0.9) 100%)',
                border: '1px solid rgba(99, 102, 241, 0.3)',
              }}
            >
              <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', mb: 2, gap: 2 }}>
                <Box sx={{ textAlign: 'center' }}>
                  <Typography variant="overline" color="text.secondary">
                    Total Score
                  </Typography>
                  <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 1 }}>
                    <Typography variant="h2" sx={{ fontWeight: 800, color: 'primary.main' }}>
                      {totalPoints}
                    </Typography>
                    <Typography variant="h5" color="text.secondary">
                      / {maxPoints}
                    </Typography>
                  </Box>
                </Box>
                <Box
                  sx={{
                    width: 48,
                    height: 48,
                    borderRadius: 2,
                    background: 'linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                  }}
                >
                  <StarIcon sx={{ color: 'white' }} />
                </Box>
              </Box>
              <LinearProgress
                variant="determinate"
                value={progressPercent}
                sx={{
                  height: 8,
                  borderRadius: 4,
                  backgroundColor: 'rgba(255, 255, 255, 0.1)',
                  '& .MuiLinearProgress-bar': {
                    borderRadius: 4,
                    background: 'linear-gradient(90deg, #6366f1 0%, #a855f7 100%)',
                  },
                }}
              />
            </MotionPaper>
          </Grid>

          {/* Rank */}
          <Grid item xs={12} sm={6} md={4}>
            <MotionPaper
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
              sx={{
                p: 3,
                borderRadius: 3,
                background: 'linear-gradient(135deg, rgba(16, 185, 129, 0.15) 0%, rgba(30, 41, 59, 0.9) 100%)',
                border: '1px solid rgba(16, 185, 129, 0.3)',
              }}
            >
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                <Box>
                  <Typography variant="overline" color="text.secondary">
                    Current Rank
                  </Typography>
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <Typography variant="h2" sx={{ fontWeight: 800, color: 'secondary.main' }}>
                      #{rank || '-'}
                    </Typography>
                    {rank && rank <= 3 && (
                      <TrophyIcon sx={{ color: rank === 1 ? '#ffd700' : rank === 2 ? '#c0c0c0' : '#cd7f32', fontSize: 32 }} />
                    )}
                  </Box>
                </Box>
                <Box
                  sx={{
                    width: 48,
                    height: 48,
                    borderRadius: 2,
                    background: 'linear-gradient(135deg, #10b981 0%, #34d399 100%)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                  }}
                >
                  <TrendingIcon sx={{ color: 'white' }} />
                </Box>
              </Box>
            </MotionPaper>
          </Grid>

          {/* Tasks Completed */}
          <Grid item xs={12} sm={6} md={4}>
            <MotionPaper
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 }}
              sx={{
                p: 3,
                borderRadius: 3,
                background: 'linear-gradient(135deg, rgba(245, 158, 11, 0.15) 0%, rgba(30, 41, 59, 0.9) 100%)',
                border: '1px solid rgba(245, 158, 11, 0.3)',
              }}
            >
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                <Box sx={{ textAlign: 'center' }}>
                  <Typography variant="overline" color="text.secondary">
                    Tasks Completed
                  </Typography>
                  <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 1 }}>
                    <Typography variant="h2" sx={{ fontWeight: 800, color: 'warning.main' }}>
                      {[1, 2, 3].filter((t) => getTaskStatus(t) === 'completed').length}
                    </Typography>
                    <Typography variant="h5" color="text.secondary">
                      / 3
                    </Typography>
                  </Box>
                </Box>
                <Box sx={{ display: 'flex', gap: 0.5, alignItems: 'center' }}>
                  {[1, 2, 3].map((t) => (
                    <Chip
                      key={t}
                      label={t}
                      size="small"
                      sx={{
                        bgcolor: getTaskStatus(t) === 'completed' 
                          ? 'rgba(16, 185, 129, 0.3)'
                          : getTaskStatus(t) === 'in-progress'
                          ? 'rgba(245, 158, 11, 0.3)'
                          : 'rgba(255, 255, 255, 0.1)',
                        fontWeight: 600,
                        minWidth: 32,
                        textAlign: 'center',
                      }}
                    />
                  ))}
                </Box>
              </Box>
            </MotionPaper>
          </Grid>
        </Grid>

        {/* Task Cards */}
        <Typography variant="h5" sx={{ fontWeight: 700, mb: 3 }}>
          Your Tasks
        </Typography>
        <Grid container spacing={{ xs: 2, md: 3 }}>
          {tasks.map((task, index) => (
            <Grid item xs={12} sm={6} md={4} key={task.taskNumber}>
              <TaskCard
                {...task}
                earnedPoints={getTaskPoints(task.taskNumber)}
                status={getTaskStatus(task.taskNumber)}
                delay={0.1 * (index + 1)}
              />
            </Grid>
          ))}
        </Grid>
      </Container>
    </Box>
  );
};

export default Dashboard;
