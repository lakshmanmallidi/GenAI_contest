import { useState, useEffect, useCallback } from 'react';
import {
  Box,
  Container,
  Typography,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  Avatar,
  LinearProgress,
  Tooltip,
} from '@mui/material';
import {
  EmojiEvents as TrophyIcon,
  TrendingUp as TrendingIcon,
  Timer as TimerIcon,
} from '@mui/icons-material';
import { motion, AnimatePresence } from 'framer-motion';
import { leaderboardAPI } from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import { AnimatedBackground, Navbar, LoadingSpinner } from '../components/common';
import Confetti from 'react-confetti';

const MotionBox = motion.create(Box);
const MotionTableRow = motion.create(TableRow);

const getRankColor = (rank) => {
  switch (rank) {
    case 1: return '#ffd700';
    case 2: return '#c0c0c0';
    case 3: return '#cd7f32';
    default: return null;
  }
};

const getRankEmoji = (rank) => {
  switch (rank) {
    case 1: return '🥇';
    case 2: return '🥈';
    case 3: return '🥉';
    default: return null;
  }
};

const Leaderboard = () => {
  const [teams, setTeams] = useState([]);
  const [loading, setLoading] = useState(true);
  const [lastUpdated, setLastUpdated] = useState(null);
  const [showConfetti, setShowConfetti] = useState(false);
  const { team: currentTeam, isAuthenticated } = useAuth();

  const fetchLeaderboard = useCallback(async () => {
    try {
      const response = await leaderboardAPI.getLive(50);
      const newTeams = response.data.entries || [];

      // Check if current team moved to top 3
      if (isAuthenticated && currentTeam) {
        const currentRank = newTeams.findIndex((t) => t.team_id === currentTeam.id) + 1;
        if (currentRank > 0 && currentRank <= 3) {
          const previousRank = teams.findIndex((t) => t.team_id === currentTeam.id) + 1;
          if (previousRank > 3 || previousRank === 0) {
            setShowConfetti(true);
            setTimeout(() => setShowConfetti(false), 5000);
          }
        }
      }

      setTeams(newTeams);
      setLastUpdated(new Date());
    } catch (error) {
      console.error('Failed to fetch leaderboard:', error);
    } finally {
      setLoading(false);
    }
  }, [currentTeam, isAuthenticated, teams]);

  useEffect(() => {
    fetchLeaderboard();
      const interval = setInterval(fetchLeaderboard, 5000); // Poll every 5 seconds
    return () => clearInterval(interval);
  }, []);

  if (loading) {
    return <LoadingSpinner fullScreen message="Loading leaderboard..." />;
  }

  const maxScore = 30;

  return (
    <Box sx={{ minHeight: '100vh' }}>
      <AnimatedBackground />
      <Navbar />
      {showConfetti && <Confetti recycle={false} numberOfPieces={300} />}

      <Container maxWidth="lg" sx={{ pt: { xs: 2, sm: 3, md: 4 }, pb: { xs: 4, md: 8 }, px: { xs: 1, sm: 2, md: 3 } }}>
        {/* Header */}
        <MotionBox
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          sx={{ textAlign: 'center', mb: 4 }}
        >
          <Box
            sx={{
              width: 80,
              height: 80,
              borderRadius: 4,
              background: 'linear-gradient(135deg, #ffd700 0%, #ffed4a 100%)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              mx: 'auto',
              mb: 3,
              boxShadow: '0 8px 32px rgba(255, 215, 0, 0.4)',
            }}
          >
            <TrophyIcon sx={{ fontSize: 40, color: '#1a1a2e' }} />
          </Box>
          <Typography variant="h3" sx={{ fontWeight: 700, mb: 1, fontSize: { xs: '1.5rem', sm: '2rem', md: '3rem' } }}>
            Live Leaderboard
          </Typography>
          <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 1 }}>
            <TimerIcon sx={{ fontSize: 16, color: 'text.secondary' }} />
            <Typography variant="body2" color="text.secondary">
              Auto-updating every 3 seconds
              {lastUpdated && ` • Last updated: ${lastUpdated.toLocaleTimeString()}`}
            </Typography>
          </Box>
        </MotionBox>

        {/* Top 3 Podium */}
        {teams.length >= 3 && (
          <MotionBox
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            sx={{ mb: 4 }}
          >
            <Box
              sx={{
                display: 'flex',
                justifyContent: 'center',
                alignItems: 'flex-end',
                gap: { xs: 1, sm: 2 },
                px: { xs: 0, sm: 2 },
                flexWrap: { xs: 'wrap', sm: 'nowrap' },
              }}
            >
              {/* 2nd Place */}
              <MotionBox
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
                transition={{ delay: 0.3, type: 'spring' }}
                sx={{ textAlign: 'center', flex: 1, maxWidth: 200, minWidth: { xs: 120, sm: 150 }, order: { xs: 1, sm: 0 } }}
              >
                <Paper
                  sx={{
                    p: 3,
                    borderRadius: 3,
                    background: 'linear-gradient(135deg, rgba(192, 192, 192, 0.2) 0%, rgba(30, 41, 59, 0.9) 100%)',
                    border: '2px solid rgba(192, 192, 192, 0.5)',
                    height: 160,
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    justifyContent: 'center',
                  }}
                >
                  <Typography variant="h3" sx={{ mb: 1 }}>🥈</Typography>
                  <Typography variant="h6" sx={{ fontWeight: 600, mb: 0.5 }} noWrap>
                    {teams[1].team_name}
                  </Typography>
                  <Chip
                    label={`${teams[1].total_score} pts`}
                    sx={{
                      bgcolor: 'rgba(192, 192, 192, 0.3)',
                      fontWeight: 600,
                    }}
                  />
                </Paper>
              </MotionBox>

              {/* 1st Place */}
              <MotionBox
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
                transition={{ delay: 0.2, type: 'spring' }}
                sx={{ textAlign: 'center', flex: 1, maxWidth: 220, minWidth: { xs: '100%', sm: 160 }, order: { xs: 0, sm: 0 } }}
              >
                <Paper
                  sx={{
                    p: 4,
                    borderRadius: 3,
                    background: 'linear-gradient(135deg, rgba(255, 215, 0, 0.25) 0%, rgba(30, 41, 59, 0.9) 100%)',
                    border: '2px solid rgba(255, 215, 0, 0.6)',
                    height: 200,
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    justifyContent: 'center',
                    position: 'relative',
                    overflow: 'hidden',
                    '&::before': {
                      content: '""',
                      position: 'absolute',
                      top: 0,
                      left: 0,
                      right: 0,
                      height: 4,
                      background: 'linear-gradient(90deg, transparent, #ffd700, transparent)',
                    },
                  }}
                >
                  <Typography variant="h2" sx={{ mb: 1 }}>🥇</Typography>
                  <Typography variant="h5" sx={{ fontWeight: 700, mb: 0.5 }} noWrap>
                    {teams[0].team_name}
                  </Typography>
                  <Chip
                    label={`${teams[0].total_score} pts`}
                    sx={{
                      bgcolor: 'rgba(255, 215, 0, 0.3)',
                      fontWeight: 700,
                      fontSize: '1rem',
                    }}
                  />
                </Paper>
              </MotionBox>

              {/* 3rd Place */}
              <MotionBox
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
                transition={{ delay: 0.4, type: 'spring' }}
                sx={{ textAlign: 'center', flex: 1, maxWidth: 200, minWidth: { xs: 120, sm: 150 }, order: { xs: 2, sm: 0 } }}
              >
                <Paper
                  sx={{
                    p: 3,
                    borderRadius: 3,
                    background: 'linear-gradient(135deg, rgba(205, 127, 50, 0.2) 0%, rgba(30, 41, 59, 0.9) 100%)',
                    border: '2px solid rgba(205, 127, 50, 0.5)',
                    height: 140,
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    justifyContent: 'center',
                  }}
                >
                  <Typography variant="h3" sx={{ mb: 1 }}>🥉</Typography>
                  <Typography variant="h6" sx={{ fontWeight: 600, mb: 0.5 }} noWrap>
                    {teams[2].team_name}
                  </Typography>
                  <Chip
                    label={`${teams[2].total_score} pts`}
                    sx={{
                      bgcolor: 'rgba(205, 127, 50, 0.3)',
                      fontWeight: 600,
                    }}
                  />
                </Paper>
              </MotionBox>
            </Box>
          </MotionBox>
        )}

        {/* Full Leaderboard Table */}
        <MotionBox
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
        >
          <TableContainer
            component={Paper}
            sx={{
              borderRadius: 3,
              background: 'linear-gradient(135deg, rgba(30, 41, 59, 0.9) 0%, rgba(15, 23, 42, 0.95) 100%)',
              border: '1px solid rgba(255, 255, 255, 0.1)',
              overflowX: 'auto',
            }}
          >
            <Table sx={{ minWidth: { xs: 500, md: 'auto' } }}>
              <TableHead>
                <TableRow>
                  <TableCell sx={{ fontWeight: 700, width: 80 }}>Rank</TableCell>
                  <TableCell sx={{ fontWeight: 700 }}>Team</TableCell>
                  <TableCell sx={{ fontWeight: 700, width: { xs: 80, md: 120 }, display: { xs: 'none', sm: 'table-cell' } }} align="center">RAG</TableCell>
                  <TableCell sx={{ fontWeight: 700, width: { xs: 80, md: 120 }, display: { xs: 'none', sm: 'table-cell' } }} align="center">MCP</TableCell>
                  <TableCell sx={{ fontWeight: 700, width: { xs: 80, md: 120 }, display: { xs: 'none', sm: 'table-cell' } }} align="center">Tokens</TableCell>
                  <TableCell sx={{ fontWeight: 700, width: { xs: 100, md: 150 } }} align="right">Total Score</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                <AnimatePresence>
                  {teams.map((team, index) => {
                    const rank = index + 1;
                    const isCurrentTeam = isAuthenticated && currentTeam && team.team_id === currentTeam.id;
                    const rankColor = getRankColor(rank);
                    const emoji = getRankEmoji(rank);

                    return (
                      <MotionTableRow
                        key={team.team_id}
                        initial={{ opacity: 0, x: -20 }}
                        animate={{ opacity: 1, x: 0 }}
                        exit={{ opacity: 0, x: 20 }}
                        transition={{ delay: index * 0.02 }}
                        sx={{
                          bgcolor: isCurrentTeam 
                            ? 'rgba(99, 102, 241, 0.15)' 
                            : rank <= 3 
                            ? `${rankColor}10`
                            : 'transparent',
                          borderLeft: isCurrentTeam ? '3px solid' : 'none',
                          borderLeftColor: 'primary.main',
                          '&:hover': {
                            bgcolor: 'rgba(99, 102, 241, 0.1)',
                          },
                        }}
                      >
                        <TableCell>
                          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                            {emoji ? (
                              <Typography variant="h6">{emoji}</Typography>
                            ) : (
                              <Typography
                                variant="body1"
                                sx={{
                                  fontWeight: 600,
                                  color: 'text.secondary',
                                  width: 28,
                                  textAlign: 'center',
                                }}
                              >
                                {rank}
                              </Typography>
                            )}
                          </Box>
                        </TableCell>
                        <TableCell>
                          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                            <Avatar
                              sx={{
                                bgcolor: rankColor || 'primary.main',
                                width: 36,
                                height: 36,
                                fontWeight: 600,
                              }}
                            >
                              {team.team_name[0].toUpperCase()}
                            </Avatar>
                            <Box>
                              <Typography variant="body1" sx={{ fontWeight: 600 }}>
                                {team.team_name}
                                {isCurrentTeam && (
                                  <Chip
                                    label="You"
                                    size="small"
                                    sx={{
                                      ml: 1,
                                      height: 20,
                                      bgcolor: 'primary.main',
                                      fontWeight: 600,
                                      fontSize: '0.65rem',
                                    }}
                                  />
                                )}
                              </Typography>
                            </Box>
                          </Box>
                        </TableCell>
                        <TableCell align="center">
                          <Tooltip title="RAG Challenge">
                            <Chip
                              label={`${team.task1_score}/10`}
                              size="small"
                              sx={{
                                bgcolor: team.task1_score === 10 
                                  ? 'rgba(16, 185, 129, 0.3)'
                                  : 'rgba(255, 255, 255, 0.1)',
                                fontWeight: 500,
                                display: { xs: 'none', sm: 'inline-flex' },
                              }}
                            />
                          </Tooltip>
                        </TableCell>
                        <TableCell align="center">
                          <Tooltip title="MCP Tools">
                            <Chip
                              label={`${team.task2_score}/10`}
                              size="small"
                              sx={{
                                bgcolor: team.task2_score === 10 
                                  ? 'rgba(16, 185, 129, 0.3)'
                                  : 'rgba(255, 255, 255, 0.1)',
                                fontWeight: 500,
                                display: { xs: 'none', sm: 'inline-flex' },
                              }}
                            />
                          </Tooltip>
                        </TableCell>
                        <TableCell align="center">
                          <Tooltip title="Token Hunt">
                            <Chip
                              label={`${team.task3_score}/10`}
                              size="small"
                              sx={{
                                bgcolor: team.task3_score === 10 
                                  ? 'rgba(16, 185, 129, 0.3)'
                                  : 'rgba(255, 255, 255, 0.1)',
                                fontWeight: 500,
                                display: { xs: 'none', sm: 'inline-flex' },
                              }}
                            />
                          </Tooltip>
                        </TableCell>
                        <TableCell align="right">
                          <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'flex-end', gap: 2 }}>
                            <Box sx={{ flex: 1, maxWidth: 80 }}>
                              <LinearProgress
                                variant="determinate"
                                value={(team.total_score / maxScore) * 100}
                                sx={{
                                  height: 6,
                                  borderRadius: 3,
                                  bgcolor: 'rgba(255, 255, 255, 0.1)',
                                  '& .MuiLinearProgress-bar': {
                                    borderRadius: 3,
                                    bgcolor: rankColor || 'primary.main',
                                  },
                                }}
                              />
                            </Box>
                            <Typography
                              variant="h6"
                              sx={{
                                fontWeight: 700,
                                color: rankColor || 'primary.main',
                                minWidth: 50,
                                textAlign: 'right',
                              }}
                            >
                              {team.total_score}
                            </Typography>
                          </Box>
                        </TableCell>
                      </MotionTableRow>
                    );
                  })}
                </AnimatePresence>
              </TableBody>
            </Table>
          </TableContainer>
        </MotionBox>

        {teams.length === 0 && (
          <Box sx={{ textAlign: 'center', py: 8 }}>
            <Typography variant="h6" color="text.secondary">
              No teams registered yet. Be the first!
            </Typography>
          </Box>
        )}
      </Container>
    </Box>
  );
};

export default Leaderboard;
