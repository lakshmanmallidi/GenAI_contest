import { useState, useEffect } from 'react';
import {
  Box,
  Container,
  Typography,
  TextField,
  Button,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  IconButton,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Alert,
  Card,
  CardContent,
  Tooltip,
  LinearProgress,
  Tabs,
  Tab,
  Grid,
} from '@mui/material';
import {
  AdminPanelSettings as AdminIcon,
  Refresh as RefreshIcon,
  Delete as DeleteIcon,
  Visibility as ViewIcon,
  RestartAlt as ResetIcon,
  Groups as TeamsIcon,
  EmojiEvents as TrophyIcon,
  Assignment as TasksIcon,
  TrendingUp as StatsIcon,
} from '@mui/icons-material';
import { motion, AnimatePresence } from 'framer-motion';
import { useSnackbar } from 'notistack';
import { adminAPI } from '../services/api';
import { AnimatedBackground, LoadingSpinner } from '../components/common';

const MotionBox = motion.create(Box);
const MotionPaper = motion.create(Paper);

const Admin = () => {
  const [authenticated, setAuthenticated] = useState(false);
  const [secretKey, setSecretKey] = useState('');
  const [loading, setLoading] = useState(false);
  const [dashboard, setDashboard] = useState(null);
  const [teams, setTeams] = useState([]);
  const [selectedTeam, setSelectedTeam] = useState(null);
  const [teamDialogOpen, setTeamDialogOpen] = useState(false);
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false);
  const [tabValue, setTabValue] = useState(0);
  const [error, setError] = useState('');

  useEffect(() => {
    const token = localStorage.getItem('admin_token');
    if (token) {
      setAuthenticated(true);
      fetchDashboardData();
    }
  }, []);

  const { enqueueSnackbar } = useSnackbar();

  const handleLogin = async () => {
    setLoading(true);
    setError('');

    try {
      const response = await adminAPI.login(secretKey);
      localStorage.setItem('admin_token', response.data.access_token);
      setAuthenticated(true);
      fetchDashboardData();
      enqueueSnackbar('Admin login successful', { variant: 'success' });
    } catch (err) {
      setError('Invalid admin secret key');
    } finally {
      setLoading(false);
    }
  };

  const fetchDashboardData = async () => {
    setLoading(true);
    try {
      const [dashboardRes, teamsRes] = await Promise.all([
        adminAPI.getDashboard(),
        adminAPI.getTeams(),
      ]);

      setDashboard(dashboardRes.data);
      setTeams(teamsRes.data);
    } catch (error) {
      console.error('Failed to fetch dashboard data:', error);
      if (error.response?.status === 401) {
        localStorage.removeItem('admin_token');
        setAuthenticated(false);
      }
    } finally {
      setLoading(false);
    }
  };

  const handleViewTeam = async (teamId) => {
    try {
      const response = await adminAPI.getTeam(teamId);
      setSelectedTeam(response.data);
      setTeamDialogOpen(true);
    } catch (error) {
      enqueueSnackbar('Failed to fetch team details', { variant: 'error' });
    }
  };

  const handleResetTeam = async (teamId) => {
    try {
      await adminAPI.resetTeam(teamId, { reset_all: true });
      enqueueSnackbar('Team progress reset successfully', { variant: 'success' });
      fetchDashboardData();
      setTeamDialogOpen(false);
    } catch (error) {
      enqueueSnackbar('Failed to reset team', { variant: 'error' });
    }
  };

  const handleDeleteTeam = async () => {
    if (!selectedTeam) return;

    try {
      await adminAPI.deleteTeam(selectedTeam.id);
      enqueueSnackbar('Team deleted successfully', { variant: 'success' });
      setDeleteDialogOpen(false);
      setTeamDialogOpen(false);
      fetchDashboardData();
    } catch (error) {
      enqueueSnackbar('Failed to delete team', { variant: 'error' });
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('admin_token');
    setAuthenticated(false);
    setDashboard(null);
    setTeams([]);
  };

  if (!authenticated) {
    return (
      <Box sx={{ minHeight: '100vh' }}>
        <AnimatedBackground />
        <Container maxWidth="sm" sx={{ pt: 12 }}>
          <MotionBox
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
          >
            <Box sx={{ textAlign: 'center', mb: 4 }}>
              <Box
                sx={{
                  width: 80,
                  height: 80,
                  borderRadius: 4,
                  background: 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  mx: 'auto',
                  mb: 3,
                }}
              >
                <AdminIcon sx={{ fontSize: 40, color: 'white' }} />
              </Box>
              <Typography variant="h3" sx={{ fontWeight: 700, mb: 1 }}>
                Admin Panel
              </Typography>
              <Typography variant="body1" color="text.secondary">
                Enter admin secret key to continue
              </Typography>
            </Box>

            <MotionPaper
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 }}
              sx={{
                p: 4,
                borderRadius: 4,
                background: 'rgba(30, 41, 59, 0.9)',
                border: '1px solid rgba(255, 255, 255, 0.1)',
              }}
            >
              {error && (
                <Alert severity="error" sx={{ mb: 3 }}>
                  {error}
                </Alert>
              )}

              <TextField
                fullWidth
                type="password"
                label="Admin Secret Key"
                value={secretKey}
                onChange={(e) => setSecretKey(e.target.value)}
                sx={{ mb: 3 }}
                onKeyPress={(e) => e.key === 'Enter' && handleLogin()}
              />

              <Button
                fullWidth
                variant="contained"
                onClick={handleLogin}
                disabled={loading || !secretKey}
                sx={{
                  py: 1.5,
                  background: 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)',
                }}
              >
                {loading ? 'Authenticating...' : 'Login'}
              </Button>
            </MotionPaper>
          </MotionBox>
        </Container>
      </Box>
    );
  }

  if (loading && !dashboard) {
    return <LoadingSpinner fullScreen message="Loading admin dashboard..." />;
  }

  return (
    <Box sx={{ minHeight: '100vh' }}>
      <AnimatedBackground />

      <Container maxWidth="lg" sx={{ pt: { xs: 2, sm: 3, md: 4 }, pb: { xs: 4, md: 8 }, px: { xs: 1, sm: 2, md: 3 } }}>
        {/* Header */}
        <MotionBox
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          sx={{ mb: 4 }}
        >
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
              <Box
                sx={{
                  width: 56,
                  height: 56,
                  borderRadius: 3,
                  background: 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                }}
              >
                <AdminIcon sx={{ color: 'white', fontSize: 28 }} />
              </Box>
              <Box>
                <Typography variant="h4" sx={{ fontWeight: 700, fontSize: { xs: '1.25rem', sm: '1.5rem', md: '2.125rem' } }}>
                  Admin Dashboard
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Manage teams and monitor contest progress
                </Typography>
              </Box>
            </Box>
            <Box sx={{ display: 'flex', gap: 1 }}>
              <Button
                startIcon={<RefreshIcon />}
                onClick={fetchDashboardData}
                variant="outlined"
              >
                Refresh
              </Button>
              <Button
                onClick={handleLogout}
                color="error"
                variant="outlined"
              >
                Logout
              </Button>
            </Box>
          </Box>
        </MotionBox>

        {/* Stats Cards */}
        {dashboard && (
          <Grid container spacing={{ xs: 2, md: 3 }} sx={{ mb: 4 }}>
            <Grid item xs={6} md={3}>
              <MotionPaper
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.1 }}
                sx={{
                  p: 3,
                  borderRadius: 3,
                  background: 'rgba(99, 102, 241, 0.15)',
                  border: '1px solid rgba(99, 102, 241, 0.3)',
                }}
              >
                <TeamsIcon sx={{ color: 'primary.main', mb: 1 }} />
                <Typography variant="h3" sx={{ fontWeight: 700, color: 'primary.main', fontSize: { xs: '1.5rem', md: '3rem' } }}>
                  {dashboard.total_teams}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Total Teams
                </Typography>
              </MotionPaper>
            </Grid>

            <Grid item xs={6} md={3}>
              <MotionPaper
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.2 }}
                sx={{
                  p: 3,
                  borderRadius: 3,
                  background: 'rgba(16, 185, 129, 0.15)',
                  border: '1px solid rgba(16, 185, 129, 0.3)',
                }}
              >
                <TasksIcon sx={{ color: 'secondary.main', mb: 1 }} />
                <Typography variant="h3" sx={{ fontWeight: 700, color: 'secondary.main', fontSize: { xs: '1.5rem', md: '3rem' } }}>
                  {dashboard.total_submissions}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Submissions
                </Typography>
              </MotionPaper>
            </Grid>

            <Grid item xs={6} md={3}>
              <MotionPaper
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.3 }}
                sx={{
                  p: 3,
                  borderRadius: 3,
                  background: 'rgba(245, 158, 11, 0.15)',
                  border: '1px solid rgba(245, 158, 11, 0.3)',
                }}
              >
                <StatsIcon sx={{ color: 'warning.main', mb: 1 }} />
                <Typography variant="h3" sx={{ fontWeight: 700, color: 'warning.main', fontSize: { xs: '1.5rem', md: '3rem' } }}>
                  {dashboard.average_score?.toFixed(1) || 0}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Avg Score
                </Typography>
              </MotionPaper>
            </Grid>

            <Grid item xs={6} md={3}>
              <MotionPaper
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.4 }}
                sx={{
                  p: 3,
                  borderRadius: 3,
                  background: 'rgba(139, 92, 246, 0.15)',
                  border: '1px solid rgba(139, 92, 246, 0.3)',
                }}
              >
                <TrophyIcon sx={{ color: '#8b5cf6', mb: 1 }} />
                <Typography variant="h3" sx={{ fontWeight: 700, color: '#8b5cf6', fontSize: { xs: '1.5rem', md: '3rem' } }}>
                  {dashboard.top_score || 0}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Top Score
                </Typography>
              </MotionPaper>
            </Grid>
          </Grid>
        )}

        {/* Teams Table */}
        <MotionPaper
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.5 }}
          sx={{
            borderRadius: 3,
            background: 'rgba(30, 41, 59, 0.9)',
            border: '1px solid rgba(255, 255, 255, 0.1)',
            overflow: 'hidden',
          }}
        >
          <Box sx={{ p: 3, borderBottom: '1px solid rgba(255, 255, 255, 0.1)' }}>
            <Typography variant="h6" sx={{ fontWeight: 600 }}>
              Registered Teams
            </Typography>
          </Box>

          <TableContainer>
            <Table sx={{ minWidth: 700 }}>
              <TableHead>
                <TableRow>
                  <TableCell>Rank</TableCell>
                  <TableCell>Team Name</TableCell>
                  <TableCell>Team Code</TableCell>
                  <TableCell align="center">Members</TableCell>
                  <TableCell align="center">Task 1</TableCell>
                  <TableCell align="center">Task 2</TableCell>
                  <TableCell align="center">Task 3</TableCell>
                  <TableCell align="center">Total</TableCell>
                  <TableCell align="center">Actions</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {teams
                  .sort((a, b) => b.total_score - a.total_score)
                  .map((team, index) => (
                    <TableRow key={team.id} hover>
                      <TableCell>
                        {index + 1 <= 3 ? (
                          <Typography variant="h6">
                            {index === 0 ? '🥇' : index === 1 ? '🥈' : '🥉'}
                          </Typography>
                        ) : (
                          index + 1
                        )}
                      </TableCell>
                      <TableCell>
                        <Typography variant="body1" sx={{ fontWeight: 600 }}>
                          {team.team_name}
                        </Typography>
                      </TableCell>
                      <TableCell>
                        <Chip
                          label={team.team_code}
                          size="small"
                          sx={{ fontFamily: 'monospace' }}
                        />
                      </TableCell>
                      <TableCell align="center">{team.participant_count}</TableCell>
                      <TableCell align="center">
                        <Chip
                          label={`${team.task1_score}/10`}
                          size="small"
                          color={team.task1_score === 10 ? 'success' : 'default'}
                        />
                      </TableCell>
                      <TableCell align="center">
                        <Chip
                          label={`${team.task2_score}/10`}
                          size="small"
                          color={team.task2_score === 10 ? 'success' : 'default'}
                        />
                      </TableCell>
                      <TableCell align="center">
                        <Chip
                          label={`${team.task3_score}/10`}
                          size="small"
                          color={team.task3_score === 10 ? 'success' : 'default'}
                        />
                      </TableCell>
                      <TableCell align="center">
                        <Typography variant="h6" sx={{ fontWeight: 700, color: 'primary.main' }}>
                          {team.total_score}
                        </Typography>
                      </TableCell>
                      <TableCell align="center">
                        <Tooltip title="View Details">
                          <IconButton
                            size="small"
                            onClick={() => handleViewTeam(team.id)}
                          >
                            <ViewIcon />
                          </IconButton>
                        </Tooltip>
                        <Tooltip title="Reset Progress">
                          <IconButton
                            size="small"
                            onClick={() => handleResetTeam(team.id)}
                            color="warning"
                          >
                            <ResetIcon />
                          </IconButton>
                        </Tooltip>
                      </TableCell>
                    </TableRow>
                  ))}
              </TableBody>
            </Table>
          </TableContainer>
        </MotionPaper>

        {/* Team Details Dialog */}
        <Dialog
          open={teamDialogOpen}
          onClose={() => setTeamDialogOpen(false)}
          maxWidth="sm"
          fullWidth
          PaperProps={{
            sx: {
              background: 'rgba(30, 41, 59, 0.95)',
              backdropFilter: 'blur(10px)',
            },
          }}
        >
          {selectedTeam && (
            <>
              <DialogTitle>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <Typography variant="h6">{selectedTeam.team_name}</Typography>
                  <Chip label={selectedTeam.team_code} sx={{ fontFamily: 'monospace' }} />
                </Box>
              </DialogTitle>
              <DialogContent>
                <Typography variant="subtitle2" color="text.secondary" sx={{ mb: 2 }}>
                  Participants
                </Typography>
                <Box sx={{ mb: 3 }}>
                  {selectedTeam.participants?.map((p, i) => (
                    <Chip key={i} label={p.name} sx={{ mr: 1, mb: 1 }} />
                  ))}
                </Box>

                <Typography variant="subtitle2" color="text.secondary" sx={{ mb: 2 }}>
                  Progress
                </Typography>
                <Grid container spacing={2}>
                  <Grid item xs={4}>
                    <Card sx={{ bgcolor: 'rgba(99, 102, 241, 0.15)' }}>
                      <CardContent>
                        <Typography variant="h4" sx={{ fontWeight: 700 }}>
                          {selectedTeam.task1_score}/10
                        </Typography>
                        <Typography variant="body2" color="text.secondary">
                          RAG
                        </Typography>
                      </CardContent>
                    </Card>
                  </Grid>
                  <Grid item xs={4}>
                    <Card sx={{ bgcolor: 'rgba(16, 185, 129, 0.15)' }}>
                      <CardContent>
                        <Typography variant="h4" sx={{ fontWeight: 700 }}>
                          {selectedTeam.task2_score}/10
                        </Typography>
                        <Typography variant="body2" color="text.secondary">
                          MCP
                        </Typography>
                      </CardContent>
                    </Card>
                  </Grid>
                  <Grid item xs={4}>
                    <Card sx={{ bgcolor: 'rgba(245, 158, 11, 0.15)' }}>
                      <CardContent>
                        <Typography variant="h4" sx={{ fontWeight: 700 }}>
                          {selectedTeam.task3_score}/10
                        </Typography>
                        <Typography variant="body2" color="text.secondary">
                          Tokens
                        </Typography>
                      </CardContent>
                    </Card>
                  </Grid>
                </Grid>
              </DialogContent>
              <DialogActions>
                <Button
                  color="error"
                  startIcon={<DeleteIcon />}
                  onClick={() => setDeleteDialogOpen(true)}
                >
                  Delete Team
                </Button>
                <Button onClick={() => setTeamDialogOpen(false)}>Close</Button>
              </DialogActions>
            </>
          )}
        </Dialog>

        {/* Delete Confirmation Dialog */}
        <Dialog
          open={deleteDialogOpen}
          onClose={() => setDeleteDialogOpen(false)}
          PaperProps={{
            sx: {
              background: 'rgba(30, 41, 59, 0.95)',
            },
          }}
        >
          <DialogTitle>Confirm Delete</DialogTitle>
          <DialogContent>
            <Typography>
              Are you sure you want to delete team "{selectedTeam?.team_name}"? 
              This action cannot be undone.
            </Typography>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setDeleteDialogOpen(false)}>Cancel</Button>
            <Button color="error" variant="contained" onClick={handleDeleteTeam}>
              Delete
            </Button>
          </DialogActions>
        </Dialog>
      </Container>
    </Box>
  );
};

export default Admin;
