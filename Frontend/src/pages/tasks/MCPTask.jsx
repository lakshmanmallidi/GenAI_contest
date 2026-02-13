import { useState, useEffect } from 'react';
import {
  Box,
  Container,
  Typography,
  Button,
  Paper,
  Alert,
  Chip,
  Divider,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Grid,
  Stepper,
  Step,
  StepLabel,
  StepContent,
} from '@mui/material';
import {
  Code as MCPIcon,
  ArrowBack as BackIcon,
  Star as StarIcon,
  CheckCircle as CheckIcon,
  ContentCopy as CopyIcon,
  Terminal as TerminalIcon,
  Settings as SettingsIcon,
  PlayArrow as PlayIcon,
  EmojiEvents as TrophyIcon,
  Download as DownloadIcon,
} from '@mui/icons-material';
import { motion } from 'framer-motion';
import { useNavigate } from 'react-router-dom';
import { useSnackbar } from 'notistack';
import Confetti from 'react-confetti';
import { tasksAPI } from '../../services/api';
import { useAuth } from '../../contexts/AuthContext';
import { AnimatedBackground, Navbar, LoadingSpinner } from '../../components/common';

const MotionBox = motion.create(Box);
const MotionPaper = motion.create(Paper);

const MCPTask = () => {
  const [taskStatus, setTaskStatus] = useState(null);
  const [loading, setLoading] = useState(true);
  const [rankings, setRankings] = useState([]);
  const [codeBreakerInfo, setCodeBreakerInfo] = useState(null);
  const [showConfetti, setShowConfetti] = useState(false);

  const navigate = useNavigate();
  const { enqueueSnackbar } = useSnackbar();
  const { team, refreshTeamInfo } = useAuth();

  useEffect(() => {
    fetchData();
    // Auto-refresh every 30 seconds to update status
    const interval = setInterval(fetchData, 30000);
    return () => clearInterval(interval);
  }, []);

  const fetchData = async () => {
    try {
      const [statusRes, rankingsRes, codeBreakerRes] = await Promise.all([
        tasksAPI.getAllTasksStatus(),
        tasksAPI.getFoodRankings(),
        tasksAPI.getCodeBreakerInfo(team?.id),
      ]);

      const task2Status = statusRes.data?.tasks?.find(t => t.task_number === 2);
      setTaskStatus(task2Status);
      setRankings(rankingsRes.data?.rankings || []);
      setCodeBreakerInfo(codeBreakerRes.data);

      // Check if newly completed
      if (task2Status?.is_completed && !loading) {
        setShowConfetti(true);
        setTimeout(() => setShowConfetti(false), 5000);
      }
    } catch (error) {
      console.error('Failed to fetch MCP info:', error);
    } finally {
      setLoading(false);
    }
  };

  const copyToClipboard = (text) => {
    navigator.clipboard.writeText(text);
    enqueueSnackbar('Copied to clipboard!', { variant: 'info' });
  };

  if (loading) {
    return <LoadingSpinner fullScreen message="Loading MCP tools..." />;
  }

  const isCompleted = taskStatus?.is_completed;
  const currentPoints = taskStatus?.current_points || 0;

  // MCP Server configuration
  const mcpConfigPath = 'C:/path/to/extracted/mcp_server/server.py';
  const mcpPythonPath = 'python';  // Or use path to your Python executable
  const mcpConfigSnippet = `{
  "servers": {
    "genai-workshop": {
      "type": "stdio",
      "command": "${mcpPythonPath}",
      "args": ["${mcpConfigPath}"]
    }
  }
}`;

  const exampleRegisterCommand = `Use the register_team tool with team_id "${team?.id}" and team_name "${team?.team_name}"`;
  const exampleVoteCommand = `Use the vote_favorite_food tool with team_id "${team?.id}", team_name "${team?.team_name}", and choice 1 for Pizza`;
  const exampleCodeBreakerCommand = `Use the code_breaker tool with team_id "${team?.id}", team_name "${team?.team_name}", puzzle_number 1, and answer "your_answer"`;

  return (
    <Box sx={{ minHeight: '100vh' }}>
      <AnimatedBackground />
      <Navbar />
      {showConfetti && <Confetti recycle={false} numberOfPieces={300} />}

      <Container maxWidth="lg" sx={{ pt: { xs: 2, sm: 3, md: 4 }, pb: { xs: 4, md: 8 }, px: { xs: 2, sm: 3 } }}>
        {/* Header */}
        <MotionBox
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          sx={{ mb: 4 }}
        >
          <Button
            startIcon={<BackIcon />}
            onClick={() => navigate('/dashboard')}
            sx={{ mb: 2 }}
          >
            Back to Dashboard
          </Button>

          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 2, flexWrap: 'wrap' }}>
            <Box
              sx={{
                width: 56,
                height: 56,
                borderRadius: 3,
                background: 'linear-gradient(135deg, #10b981 0%, #34d399 100%)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                flexShrink: 0,
              }}
            >
              <MCPIcon sx={{ color: 'white', fontSize: 28 }} />
            </Box>
            <Box sx={{ flex: 1, minWidth: 0 }}>
              <Typography variant="overline" color="text.secondary">
                Task 2
              </Typography>
              <Typography variant="h4" sx={{ fontWeight: 700, fontSize: { xs: '1.25rem', sm: '1.5rem', md: '2.125rem' } }}>
                MCP Tools Challenge
              </Typography>
            </Box>
            <Chip
              icon={<StarIcon sx={{ fontSize: 16 }} />}
              label={`${currentPoints}/10 points`}
              color={isCompleted ? 'success' : 'default'}
              sx={{
                fontWeight: 600,
              }}
            />
          </Box>

          <Typography variant="body1" color="text.secondary">
            Connect to our MCP server via VS Code Copilot and use the tools to earn points. 
            This is not a UI task - you must use your AI assistant to call the tools!
          </Typography>
        </MotionBox>

        {isCompleted && (
          <Alert severity="success" icon={<TrophyIcon />} sx={{ mb: 4 }}>
            <Typography variant="body1" sx={{ fontWeight: 600 }}>
              🎉 Task Completed! You've earned all 10 points for MCP Tools.
            </Typography>
          </Alert>
        )}

        <Grid container spacing={{ xs: 2, md: 3 }}>
          {/* Setup Instructions Stepper */}
          <Grid item xs={12}>
            <MotionPaper
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 }}
              sx={{
                p: 3,
                borderRadius: 3,
                background: 'linear-gradient(135deg, rgba(30, 41, 59, 0.9) 0%, rgba(15, 23, 42, 0.95) 100%)',
                border: '1px solid rgba(255, 255, 255, 0.1)',
              }}
            >
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 3 }}>
                <SettingsIcon sx={{ color: 'primary.main', fontSize: 32 }} />
                <Typography variant="h5" sx={{ fontWeight: 600 }}>
                  Setup Instructions
                </Typography>
              </Box>

              <Alert severity="info" sx={{ mb: 3 }}>
                <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 2, flexWrap: { xs: 'wrap', sm: 'nowrap' } }}>
                  <Typography variant="body2">
                    <strong>Step 0:</strong> Download the MCP server zip file first, extract it to your preferred location, and then follow the setup steps below.
                  </Typography>
                  <Button
                    variant="contained"
                    startIcon={<DownloadIcon />}
                    onClick={() => tasksAPI.downloadMCPServer()}
                    sx={{
                      background: 'linear-gradient(135deg, #10b981 0%, #34d399 100%)',
                      '&:hover': {
                        background: 'linear-gradient(135deg, #059669 0%, #10b981 100%)',
                      },
                      whiteSpace: 'nowrap',
                    }}
                  >
                    Download MCP Server
                  </Button>
                </Box>
              </Alert>

              <Stepper orientation="vertical" activeStep={-1}>
                {/* Step 1: Install Python packages */}
                <Step expanded>
                  <StepLabel>
                    <Typography variant="h6">Install MCP Server Dependencies</Typography>
                  </StepLabel>
                  <StepContent>
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                      After extracting the downloaded zip file, navigate to the extracted mcp_server directory and install required Python packages:
                    </Typography>
                    <Paper
                      sx={{
                        p: 2,
                        bgcolor: 'rgba(0, 0, 0, 0.4)',
                        fontFamily: 'monospace',
                        position: 'relative',
                        mb: 2
                      }}
                    >
                      <Button
                        size="small"
                        startIcon={<CopyIcon />}
                        onClick={() => copyToClipboard('cd path/to/extracted/mcp_server\npip install -r requirements.txt')}
                        sx={{ position: 'absolute', top: 8, right: 8, fontSize: '0.75rem' }}
                      >
                        Copy
                      </Button>
                      <Typography variant="body2" sx={{ color: '#10b981', fontFamily: 'monospace', whiteSpace: 'pre-wrap' }}>
                        cd path/to/extracted/mcp_server{'\n'}
                        pip install -r requirements.txt
                      </Typography>
                    </Paper>
                    <Alert severity="warning" sx={{ mt: 2 }}>
                      <Typography variant="body2">
                        Replace <code>path/to/extracted/mcp_server</code> with the actual path where you extracted the zip file!
                      </Typography>
                    </Alert>
                  </StepContent>
                </Step>

                {/* Step 2: Configure VS Code */}
                <Step expanded>
                  <StepLabel>
                    <Typography variant="h6">Configure VS Code Copilot</Typography>
                  </StepLabel>
                  <StepContent>
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                      Add the MCP server to your VS Code MCP configuration file:
                      <code style={{ display: 'block', margin: '8px 0', padding: '4px 8px', background: 'rgba(0,0,0,0.3)', borderRadius: '4px' }}>
                        %APPDATA%\Code\User\mcp.json
                      </code>
                      This file configures MCP servers for GitHub Copilot.
                    </Typography>
                    <Paper
                      sx={{
                        p: 2,
                        bgcolor: 'rgba(0, 0, 0, 0.4)',
                        fontFamily: 'monospace',
                        position: 'relative',
                        mb: 2
                      }}
                    >
                      <Button
                        size="small"
                        startIcon={<CopyIcon />}
                        onClick={() => copyToClipboard(mcpConfigSnippet)}
                        sx={{ position: 'absolute', top: 8, right: 8, fontSize: '0.75rem' }}
                      >
                        Copy
                      </Button>
                      <Typography variant="body2" sx={{ color: '#10b981', fontFamily: 'monospace', whiteSpace: 'pre-wrap' }}>
                        {mcpConfigSnippet}
                      </Typography>
                    </Paper>
                    <Alert severity="info" sx={{ mb: 2 }}>
                      <Typography variant="body2">
                        <strong>Important:</strong> Update the <code>command</code> path to point to your Python executable (you can use just "python" if it's in your PATH), 
                        and update the <code>args</code> path to point to the <code>server.py</code> file in your extracted mcp_server directory.
                      </Typography>
                    </Alert>
                  </StepContent>
                </Step>

                {/* Step 3: Restart VS Code */}
                <Step expanded>
                  <StepLabel>
                    <Typography variant="h6">Restart VS Code</Typography>
                  </StepLabel>
                  <StepContent>
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                      After configuring the MCP server, reload or restart VS Code for the changes to take effect.
                      You can use: <code style={{ padding: '2px 6px', background: 'rgba(0,0,0,0.3)', borderRadius: '4px' }}>Ctrl+Shift+P → "Developer: Reload Window"</code>
                    </Typography>
                  </StepContent>
                </Step>

                {/* Step 4: Use the tools */}
                <Step expanded>
                  <StepLabel>
                    <Typography variant="h6">Call MCP Tools via Copilot Chat</Typography>
                  </StepLabel>
                  <StepContent>
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                      Open GitHub Copilot Chat and ask it to use the MCP tools. Here are example commands:
                    </Typography>
                    
                    <Box sx={{ mb: 2 }}>
                      <Typography variant="subtitle2" sx={{ mb: 1, color: 'secondary.main' }}>
                        🎯 Tool 1: register_team (+2 points)
                      </Typography>
                      <Paper
                        sx={{
                          p: 2,
                          bgcolor: 'rgba(0, 0, 0, 0.4)',
                          fontFamily: 'monospace',
                          position: 'relative',
                          mb: 2
                        }}
                      >
                        <Button
                          size="small"
                          startIcon={<CopyIcon />}
                          onClick={() => copyToClipboard(exampleRegisterCommand)}
                          sx={{ position: 'absolute', top: 8, right: 8, fontSize: '0.75rem' }}
                        >
                          Copy
                        </Button>
                        <Typography variant="body2" sx={{ color: '#10b981', fontFamily: 'monospace', whiteSpace: 'pre-wrap' }}>
                          {exampleRegisterCommand}
                        </Typography>
                      </Paper>
                    </Box>

                    <Box sx={{ mb: 2 }}>
                      <Typography variant="subtitle2" sx={{ mb: 1, color: 'secondary.main' }}>
                        🍕 Tool 2: vote_favorite_food (+2 points)
                      </Typography>
                      <Paper
                        sx={{
                          p: 2,
                          bgcolor: 'rgba(0, 0, 0, 0.4)',
                          fontFamily: 'monospace',
                          position: 'relative',
                          mb: 2
                        }}
                      >
                        <Button
                          size="small"
                          startIcon={<CopyIcon />}
                          onClick={() => copyToClipboard(exampleVoteCommand)}
                          sx={{ position: 'absolute', top: 8, right: 8, fontSize: '0.75rem' }}
                        >
                          Copy
                        </Button>
                        <Typography variant="body2" sx={{ color: '#10b981', fontFamily: 'monospace', whiteSpace: 'pre-wrap' }}>
                          {exampleVoteCommand}
                        </Typography>
                      </Paper>
                      <Typography variant="caption" color="text.secondary">
                        Choices: 1=Pizza, 2=Burger, 3=Biryani, 4=Pasta
                      </Typography>
                    </Box>

                    <Box sx={{ mb: 2 }}>
                      <Typography variant="subtitle2" sx={{ mb: 1, color: 'warning.main' }}>
                        🧩 Tool 3: code_breaker (+6 points) - Challenge Active!
                      </Typography>
                      <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
                        Solve 3 programming puzzles to earn 2 points each. Test your coding skills!
                      </Typography>
                      {codeBreakerInfo && (
                        <Box sx={{ mt: 1 }}>
                          {codeBreakerInfo.puzzles?.map((puzzle) => (
                            <Typography 
                              key={puzzle.puzzle_number} 
                              variant="caption" 
                              sx={{ 
                                display: 'block',
                                color: puzzle.solved ? 'success.main' : 'text.secondary',
                                fontWeight: puzzle.solved ? 600 : 400
                              }}
                            >
                              {puzzle.solved ? '✅' : '⭕'} Puzzle {puzzle.puzzle_number}: {puzzle.title}
                            </Typography>
                          ))}
                        </Box>
                      )}
                      <Paper
                        sx={{
                          p: 1.5,
                          mt: 1,
                          bgcolor: 'rgba(0, 0, 0, 0.3)',
                          fontFamily: 'monospace',
                          fontSize: '0.75rem',
                        }}
                      >
                        <Typography variant="caption" sx={{ fontFamily: 'monospace', color: '#10b981' }}>
                          {exampleCodeBreakerCommand}
                        </Typography>
                      </Paper>
                    </Box>
                  </StepContent>
                </Step>
              </Stepper>
            </MotionPaper>
          </Grid>

          {/* Your Team Info */}
          <Grid item xs={12} md={6}>
            <MotionPaper
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
              sx={{
                p: 3,
                borderRadius: 3,
                background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.15) 0%, rgba(30, 41, 59, 0.9) 100%)',
                border: '1px solid rgba(99, 102, 241, 0.3)',
              }}
            >
              <Typography variant="h6" sx={{ fontWeight: 600, mb: 2, display: 'flex', alignItems: 'center', gap: 1 }}>
                <TerminalIcon /> Your Team Credentials
              </Typography>
              <Box sx={{ mb: 2 }}>
                <Typography variant="body2" color="text.secondary">Team ID:</Typography>
                <Paper
                  sx={{
                    p: 1.5,
                    bgcolor: 'rgba(0, 0, 0, 0.3)',
                    fontFamily: 'monospace',
                    position: 'relative',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                  }}
                >
                  <Typography variant="body2" sx={{ color: '#10b981', fontFamily: 'monospace' }}>
                    {team?.id}
                  </Typography>
                  <Button
                    size="small"
                    startIcon={<CopyIcon />}
                    onClick={() => copyToClipboard(team?.id || '')}
                  >
                    Copy
                  </Button>
                </Paper>
              </Box>
              <Box>
                <Typography variant="body2" color="text.secondary">Team Name:</Typography>
                <Paper
                  sx={{
                    p: 1.5,
                    bgcolor: 'rgba(0, 0, 0, 0.3)',
                    fontFamily: 'monospace',
                    position: 'relative',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                  }}
                >
                  <Typography variant="body2" sx={{ color: '#10b981', fontFamily: 'monospace' }}>
                    {team?.team_name}
                  </Typography>
                  <Button
                    size="small"
                    startIcon={<CopyIcon />}
                    onClick={() => copyToClipboard(team?.team_name || '')}
                  >
                    Copy
                  </Button>
                </Paper>
              </Box>
            </MotionPaper>
          </Grid>

          {/* Task Progress */}
          <Grid item xs={12} md={6}>
            <MotionPaper
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 }}
              sx={{
                p: 3,
                borderRadius: 3,
                background: 'linear-gradient(135deg, rgba(16, 185, 129, 0.15) 0%, rgba(30, 41, 59, 0.9) 100%)',
                border: '1px solid rgba(16, 185, 129, 0.3)',
              }}
            >
              <Typography variant="h6" sx={{ fontWeight: 600, mb: 2, display: 'flex', alignItems: 'center', gap: 1 }}>
                <PlayIcon /> Your Progress
              </Typography>
              <List>
                <ListItem>
                  <ListItemIcon>
                    {taskStatus?.register_completed ? 
                      <CheckIcon sx={{ color: 'success.main' }} /> : 
                      <Box sx={{ width: 24, height: 24, borderRadius: '50%', border: '2px solid', borderColor: 'text.secondary' }} />
                    }
                  </ListItemIcon>
                  <ListItemText
                    primary="register_team"
                    secondary="+2 points"
                    primaryTypographyProps={{ fontWeight: 600 }}
                  />
                </ListItem>
                <ListItem>
                  <ListItemIcon>
                    {taskStatus?.vote_completed ? 
                      <CheckIcon sx={{ color: 'success.main' }} /> : 
                      <Box sx={{ width: 24, height: 24, borderRadius: '50%', border: '2px solid', borderColor: 'text.secondary' }} />
                    }
                  </ListItemIcon>
                  <ListItemText
                    primary="vote_favorite_food"
                    secondary="+2 points"
                    primaryTypographyProps={{ fontWeight: 600 }}
                  />
                </ListItem>
                <ListItem>
                  <ListItemIcon>
                    {codeBreakerInfo && codeBreakerInfo.puzzles_solved === codeBreakerInfo.total_puzzles ? 
                      <CheckIcon sx={{ color: 'success.main' }} /> : 
                      <Box sx={{ width: 24, height: 24, borderRadius: '50%', border: '2px solid', borderColor: codeBreakerInfo?.puzzles_solved > 0 ? 'warning.main' : 'text.secondary' }} />
                    }
                  </ListItemIcon>
                  <ListItemText
                    primary="code_breaker"
                    secondary={codeBreakerInfo ? `${codeBreakerInfo.puzzles_solved}/${codeBreakerInfo.total_puzzles} puzzles solved (+${codeBreakerInfo.total_points} points)` : "+6 points total"}
                    primaryTypographyProps={{ fontWeight: 600 }}
                  />
                </ListItem>
              </List>
            </MotionPaper>
          </Grid>

          {/* Code Breaker Puzzles */}
          {codeBreakerInfo && (
            <Grid item xs={12}>
              <MotionPaper
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.4 }}
                sx={{
                  p: 3,
                  borderRadius: 3,
                  background: 'linear-gradient(135deg, rgba(245, 158, 11, 0.15) 0%, rgba(30, 41, 59, 0.9) 100%)',
                  border: '1px solid rgba(245, 158, 11, 0.3)',
                }}
              >
                <Typography variant="h6" sx={{ fontWeight: 600, mb: 2, display: 'flex', alignItems: 'center', gap: 1 }}>
                  🧩 Code Breaker Challenge
                  <Chip 
                    label={`${codeBreakerInfo.puzzles_solved}/${codeBreakerInfo.total_puzzles} Solved`}
                    size="small"
                    sx={{ 
                      ml: 'auto',
                      background: 'linear-gradient(135deg, rgba(16, 185, 129, 0.2) 0%, rgba(52, 211, 153, 0.2) 100%)',
                      fontWeight: 600
                    }}
                  />
                </Typography>

                <Grid container spacing={2}>
                  {codeBreakerInfo.puzzles?.map((puzzle) => (
                    <Grid item xs={12} sm={6} md={4} key={puzzle.puzzle_number}>
                      <Paper
                        sx={{
                          p: 2,
                          background: puzzle.solved 
                            ? 'linear-gradient(135deg, rgba(16, 185, 129, 0.2) 0%, rgba(30, 41, 59, 0.9) 100%)'
                            : 'rgba(30, 41, 59, 0.5)',
                          border: puzzle.solved 
                            ? '1px solid rgba(16, 185, 129, 0.3)'
                            : '1px solid rgba(255, 255, 255, 0.1)',
                          position: 'relative',
                        }}
                      >
                        {puzzle.solved && (
                          <Chip
                            icon={<CheckIcon />}
                            label="Solved"
                            size="small"
                            sx={{
                              position: 'absolute',
                              top: 8,
                              right: 8,
                              bgcolor: 'success.main',
                              color: 'white',
                              fontWeight: 600,
                            }}
                          />
                        )}
                        <Typography variant="overline" color="text.secondary">
                          Puzzle {puzzle.puzzle_number}
                        </Typography>
                        <Typography variant="h6" sx={{ fontWeight: 700, mb: 1 }}>
                          {puzzle.title}
                        </Typography>
                        <Typography variant="body2" color="text.secondary" sx={{ mb: 2, minHeight: 60 }}>
                          {puzzle.description}
                        </Typography>
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                          <StarIcon sx={{ color: 'warning.main', fontSize: 20 }} />
                          <Typography variant="body2" sx={{ fontWeight: 600 }}>
                            {puzzle.points} points
                          </Typography>
                        </Box>
                      </Paper>
                    </Grid>
                  ))}
                </Grid>

                <Alert severity="info" sx={{ mt: 3 }}>
                  <Typography variant="body2">
                    <strong>How to solve:</strong> Use Copilot with the MCP server to call the <code>code_breaker</code> tool with your puzzle number and answer.
                  </Typography>
                </Alert>
              </MotionPaper>
            </Grid>
          )}

          {/* Food Rankings */}
          {rankings.length > 0 && (
            <Grid item xs={12}>
              <MotionPaper
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.4 }}
                sx={{
                  p: 3,
                  borderRadius: 3,
                  background: 'linear-gradient(135deg, rgba(30, 41, 59, 0.9) 0%, rgba(15, 23, 42, 0.95) 100%)',
                  border: '1px solid rgba(255, 255, 255, 0.1)',
                }}
              >
                <Typography variant="h6" sx={{ fontWeight: 600, mb: 2 }}>
                  🍕 Current Food Rankings
                </Typography>
                <List>
                  {rankings.slice(0, 10).map((item, index) => (
                    <ListItem key={item.food_name || index}>
                      <ListItemIcon>
                        <Typography variant="h6">
                          {index === 0 ? '🥇' : index === 1 ? '🥈' : index === 2 ? '🥉' : `${index + 1}.`}
                        </Typography>
                      </ListItemIcon>
                      <ListItemText
                        primary={item.food_name}
                        secondary={`${item.votes} vote${item.votes !== 1 ? 's' : ''}`}
                      />
                    </ListItem>
                  ))}
                </List>
              </MotionPaper>
            </Grid>
          )}
        </Grid>
      </Container>
    </Box>
  );
};

export default MCPTask;
