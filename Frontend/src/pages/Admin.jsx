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
        <AnimatedBackground variant="light" />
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
              <Typography variant="h3" sx={{ fontWeight: 700, mb: 1, color: '#1e293b' }}>
                Admin Panel
              </Typography>
              <Typography variant="body1" sx={{ color: '#64748b' }}>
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
                background: '#ffffff',
                border: '1px solid rgba(0, 0, 0, 0.1)',
                boxShadow: '0 4px 20px rgba(0, 0, 0, 0.08)',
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
                sx={{ 
                  mb: 3,
                  '& .MuiInputLabel-root': { color: '#64748b' },
                  '& .MuiOutlinedInput-root': {
                    '& fieldset': { borderColor: '#cbd5e1' },
                    '&:hover fieldset': { borderColor: '#6366f1' },
                  },
                  '& .MuiInputBase-input': { color: '#1e293b' },
                }}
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
      <AnimatedBackground variant="light" />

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
                <Typography variant="h4" sx={{ fontWeight: 700, color: '#1e293b', fontSize: { xs: '1.25rem', sm: '1.5rem', md: '2.125rem' } }}>
                  Admin Dashboard
                </Typography>
                <Typography variant="body2" sx={{ color: '#64748b' }}>
                  Manage teams and monitor contest progress
                </Typography>
              </Box>
            </Box>
            <Box sx={{ display: 'flex', gap: 1 }}>
              <Button
                startIcon={<RefreshIcon />}
                onClick={fetchDashboardData}
                variant="outlined"
                sx={{ color: '#1e293b', borderColor: '#cbd5e1' }}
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
                  background: '#ffffff',
                  border: '2px solid #6366f1',
                  boxShadow: '0 4px 12px rgba(0, 0, 0, 0.08)',
                }}
              >
                <TeamsIcon sx={{ color: '#6366f1', mb: 1 }} />
                <Typography variant="h3" sx={{ fontWeight: 700, color: '#1e293b', fontSize: { xs: '1.5rem', md: '3rem' } }}>
                  {dashboard.total_teams}
                </Typography>
                <Typography variant="body2" sx={{ color: '#64748b' }}>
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
                  background: '#ffffff',
                  border: '2px solid #10b981',
                  boxShadow: '0 4px 12px rgba(0, 0, 0, 0.08)',
                }}
              >
                <TasksIcon sx={{ color: '#10b981', mb: 1 }} />
                <Typography variant="h3" sx={{ fontWeight: 700, color: '#1e293b', fontSize: { xs: '1.5rem', md: '3rem' } }}>
                  {dashboard.total_submissions}
                </Typography>
                <Typography variant="body2" sx={{ color: '#64748b' }}>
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
                  background: '#ffffff',
                  border: '2px solid #f59e0b',
                  boxShadow: '0 4px 12px rgba(0, 0, 0, 0.08)',
                }}
              >
                <StatsIcon sx={{ color: '#f59e0b', mb: 1 }} />
                <Typography variant="h3" sx={{ fontWeight: 700, color: '#1e293b', fontSize: { xs: '1.5rem', md: '3rem' } }}>
                  {dashboard.average_score?.toFixed(1) || 0}
                </Typography>
                <Typography variant="body2" sx={{ color: '#64748b' }}>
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
                  background: '#ffffff',
                  border: '2px solid #8b5cf6',
                  boxShadow: '0 4px 12px rgba(0, 0, 0, 0.08)',
                }}
              >
                <TrophyIcon sx={{ color: '#8b5cf6', mb: 1 }} />
                <Typography variant="h3" sx={{ fontWeight: 700, color: '#1e293b', fontSize: { xs: '1.5rem', md: '3rem' } }}>
                  {dashboard.top_score || 0}
                </Typography>
                <Typography variant="body2" sx={{ color: '#64748b' }}>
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
            background: '#ffffff',
            border: '1px solid rgba(0, 0, 0, 0.1)',
            boxShadow: '0 4px 20px rgba(0, 0, 0, 0.08)',
            overflow: 'hidden',
          }}
        >
          <Box sx={{ p: 3, borderBottom: '1px solid rgba(0, 0, 0, 0.1)' }}>
            <Typography variant="h6" sx={{ fontWeight: 600, color: '#1e293b' }}>
              Registered Teams
            </Typography>
          </Box>

          <TableContainer>
            <Table sx={{ minWidth: 700 }}>
              <TableHead>
                <TableRow sx={{ bgcolor: '#f8fafc' }}>
                  <TableCell sx={{ color: '#1e293b', fontWeight: 600, fontSize: '1.25rem' }}>Rank</TableCell>
                  <TableCell sx={{ color: '#1e293b', fontWeight: 600, fontSize: '1.25rem' }}>Team Name</TableCell>
                  <TableCell sx={{ color: '#1e293b', fontWeight: 600, fontSize: '1.25rem' }}>Team Code</TableCell>
                  <TableCell align="center" sx={{ color: '#1e293b', fontWeight: 600, fontSize: '1.25rem' }}>Members</TableCell>
                  <TableCell align="center" sx={{ color: '#1e293b', fontWeight: 600, fontSize: '1.25rem' }}>Submissions</TableCell>
                  <TableCell align="center" sx={{ color: '#1e293b', fontWeight: 600, fontSize: '1.25rem' }}>Task 1</TableCell>
                  <TableCell align="center" sx={{ color: '#1e293b', fontWeight: 600, fontSize: '1.25rem' }}>Task 2</TableCell>
                  <TableCell align="center" sx={{ color: '#1e293b', fontWeight: 600, fontSize: '1.25rem' }}>Task 3</TableCell>
                  <TableCell align="center" sx={{ color: '#1e293b', fontWeight: 600, fontSize: '1.25rem' }}>Total</TableCell>
                  <TableCell align="center" sx={{ color: '#1e293b', fontWeight: 600, fontSize: '1.25rem' }}>Actions</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {teams
                  .sort((a, b) => {
                    if (b.total_score !== a.total_score) {
                      return b.total_score - a.total_score;
                    }
                    return (b.submission_count || 0) - (a.submission_count || 0);
                  })
                  .map((team, index) => (
                    <TableRow key={team.id} hover sx={{ '&:hover': { bgcolor: '#f8fafc' } }}>
                      <TableCell sx={{ color: '#1e293b', fontSize: '1.25rem' }}>
                        {index + 1 <= 3 ? (
                          <Typography sx={{ fontSize: '1.5rem' }}>
                            {index === 0 ? '🥇' : index === 1 ? '🥈' : '🥉'}
                          </Typography>
                        ) : (
                          index + 1
                        )}
                      </TableCell>
                      <TableCell>
                        <Typography sx={{ fontWeight: 600, color: '#1e293b', fontSize: '1.25rem' }}>
                          {team.team_name}
                        </Typography>
                      </TableCell>
                      <TableCell>
                        <Chip
                          label={team.team_code}
                          sx={{ fontFamily: 'monospace', bgcolor: '#f1f5f9', color: '#1e293b', fontSize: '1.1rem', height: 36 }}
                        />
                      </TableCell>
                      <TableCell align="center" sx={{ color: '#1e293b', fontSize: '1.25rem' }}>{team.participant_names?.length || 0}</TableCell>
                      <TableCell align="center">
                        <Chip
                          label={team.submission_count || 0}
                          sx={{ 
                            bgcolor: team.submission_count > 0 ? '#dbeafe' : '#f1f5f9',
                            color: team.submission_count > 0 ? '#1e40af' : '#64748b',
                            fontWeight: 600,
                            fontSize: '1.1rem',
                            height: 36
                          }}
                        />
                      </TableCell>
                      <TableCell align="center">
                        <Chip
                          label={`${team.task1_score}/10`}
                          sx={{ 
                            bgcolor: team.task1_score === 10 ? '#dcfce7' : '#f1f5f9',
                            color: team.task1_score === 10 ? '#166534' : '#1e293b',
                            fontWeight: 600,
                            fontSize: '1.1rem',
                            height: 36
                          }}
                        />
                      </TableCell>
                      <TableCell align="center">
                        <Chip
                          label={`${team.task2_score}/10`}
                          sx={{ 
                            bgcolor: team.task2_score === 10 ? '#dcfce7' : '#f1f5f9',
                            color: team.task2_score === 10 ? '#166534' : '#1e293b',
                            fontWeight: 600,
                            fontSize: '1.1rem',
                            height: 36
                          }}
                        />
                      </TableCell>
                      <TableCell align="center">
                        <Chip
                          label={`${team.task3_score}/10`}
                          sx={{ 
                            bgcolor: team.task3_score === 10 ? '#dcfce7' : '#f1f5f9',
                            color: team.task3_score === 10 ? '#166534' : '#1e293b',
                            fontWeight: 600,
                            fontSize: '1.1rem',
                            height: 36
                          }}
                        />
                      </TableCell>
                      <TableCell align="center">
                        <Typography sx={{ fontWeight: 700, color: '#6366f1', fontSize: '1.5rem' }}>
                          {team.total_score}
                        </Typography>
                      </TableCell>
                      <TableCell align="center">
                        <Tooltip title="View Details">
                          <IconButton
                            size="small"
                            onClick={() => handleViewTeam(team.id)}
                            sx={{ color: '#6366f1' }}
                          >
                            <ViewIcon />
                          </IconButton>
                        </Tooltip>
                        <Tooltip title="Reset Progress">
                          <IconButton
                            size="small"
                            onClick={() => handleResetTeam(team.id)}
                            sx={{ color: '#f59e0b' }}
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
              background: '#ffffff',
              boxShadow: '0 8px 32px rgba(0, 0, 0, 0.12)',
            },
          }}
        >
          {selectedTeam && (
            <>
              <DialogTitle>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <Typography variant="h6" sx={{ color: '#1e293b' }}>{selectedTeam.team_name}</Typography>
                  <Chip label={selectedTeam.team_code} sx={{ fontFamily: 'monospace', bgcolor: '#f1f5f9', color: '#1e293b' }} />
                </Box>
              </DialogTitle>
              <DialogContent>
                <Typography variant="subtitle2" sx={{ mb: 2, color: '#64748b' }}>
                  Participants
                </Typography>
                <Box sx={{ mb: 3 }}>
                  {selectedTeam.participants?.map((p, i) => (
                    <Chip key={i} label={p.name} sx={{ mr: 1, mb: 1, bgcolor: '#e0e7ff', color: '#3730a3' }} />
                  ))}
                </Box>

                <Typography variant="subtitle2" sx={{ mb: 2, color: '#64748b' }}>
                  Progress
                </Typography>
                <Grid container spacing={2}>
                  <Grid item xs={4}>
                    <Card sx={{ bgcolor: '#ffffff', border: '2px solid #6366f1' }}>
                      <CardContent>
                        <Typography variant="h4" sx={{ fontWeight: 700, color: '#1e293b' }}>
                          {selectedTeam.task1_score}/10
                        </Typography>
                        <Typography variant="body2" sx={{ color: '#64748b' }}>
                          RAG
                        </Typography>
                      </CardContent>
                    </Card>
                  </Grid>
                  <Grid item xs={4}>
                    <Card sx={{ bgcolor: '#ffffff', border: '2px solid #10b981' }}>
                      <CardContent>
                        <Typography variant="h4" sx={{ fontWeight: 700, color: '#1e293b' }}>
                          {selectedTeam.task2_score}/10
                        </Typography>
                        <Typography variant="body2" sx={{ color: '#64748b' }}>
                          MCP
                        </Typography>
                      </CardContent>
                    </Card>
                  </Grid>
                  <Grid item xs={4}>
                    <Card sx={{ bgcolor: '#ffffff', border: '2px solid #f59e0b' }}>
                      <CardContent>
                        <Typography variant="h4" sx={{ fontWeight: 700, color: '#1e293b' }}>
                          {selectedTeam.task3_score}/10
                        </Typography>
                        <Typography variant="body2" sx={{ color: '#64748b' }}>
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
                <Button onClick={() => setTeamDialogOpen(false)} sx={{ color: '#1e293b' }}>Close</Button>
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
              background: '#ffffff',
              boxShadow: '0 8px 32px rgba(0, 0, 0, 0.12)',
            },
          }}
        >
          <DialogTitle sx={{ color: '#1e293b' }}>Confirm Delete</DialogTitle>
          <DialogContent>
            <Typography sx={{ color: '#1e293b' }}>
              Are you sure you want to delete team "{selectedTeam?.team_name}"? 
              This action cannot be undone.
            </Typography>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setDeleteDialogOpen(false)} sx={{ color: '#1e293b' }}>Cancel</Button>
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
