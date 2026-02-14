import { useState, useEffect } from 'react';
import {
  Box,
  Container,
  Typography,
  Button,
  Paper,
  Chip,
  Alert,
  LinearProgress,
  Grid,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Stepper,
  Step,
  StepLabel,
  StepContent,
} from '@mui/material';
import {
  Search as TokenIcon,
  ArrowBack as BackIcon,
  Star as StarIcon,
  CheckCircle as CheckIcon,
  ContentCopy as CopyIcon,
  Code as CodeIcon,
  EmojiEvents as TrophyIcon,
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

const TokenTask = () => {
  const [taskStatus, setTaskStatus] = useState(null);
  const [loading, setLoading] = useState(true);
  const [showConfetti, setShowConfetti] = useState(false);

  const navigate = useNavigate();
  const { enqueueSnackbar } = useSnackbar();
  const { team } = useAuth();

  useEffect(() => {
    fetchData();
    // Auto-refresh every 30 seconds
    const interval = setInterval(fetchData, 30000);
    return () => clearInterval(interval);
  }, []);

  const fetchData = async () => {
    try {
      const statusRes = await tasksAPI.getAllTasksStatus();
      const task3Status = statusRes.data?.tasks?.find(t => t.task_number === 3);
      setTaskStatus(task3Status);

      // Check if newly completed
      if (task3Status?.is_completed && !loading) {
        setShowConfetti(true);
        setTimeout(() => setShowConfetti(false), 5000);
      }
    } catch (error) {
      console.error('Failed to fetch token status:', error);
    } finally {
      setLoading(false);
    }
  };

  const copyToClipboard = (text) => {
    navigator.clipboard.writeText(text);
    enqueueSnackbar('Copied to clipboard!', { variant: 'info' });
  };

  if (loading) {
    return <LoadingSpinner fullScreen message="Loading token hunt..." />;
  }

  const isCompleted = taskStatus?.is_completed;
  const currentPoints = taskStatus?.current_points || 0;
  const tokensFound = Math.floor(currentPoints / 2); // Each token = 2 points

  // API endpoint and examples
  const apiUrl = import.meta.env.VITE_API_URL || 'https://zqeg5dyhyh.ap-south-1.awsapprunner.com/api';
  const apiEndpoint = `${apiUrl}/tasks/tokens/claim`;
  
  const curlExample = `curl -X POST "${apiEndpoint}" \\
  -H "Content-Type: application/json" \\
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \\
  -d '{
    "team_id": "${team?.id}",
    "team_name": "${team?.team_name}",
    "token": "TOKEN_1_XXXXX"
  }'`;

  const pythonExample = `import requests

url = "${apiEndpoint}"
headers = {
    "Content-Type": "application/json",
    "Authorization": "Bearer YOUR_TOKEN_HERE"
}
data = {
    "team_id": "${team?.id}",
    "team_name": "${team?.team_name}",
    "token": "TOKEN_1_XXXXX"
}

response = requests.post(url, json=data, headers=headers)
print(response.json())`;

  const jsExample = `fetch('${apiEndpoint}', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'Authorization': 'Bearer YOUR_TOKEN_HERE'
  },
  body: JSON.stringify({
    team_id: '${team?.id}',
    team_name: '${team?.team_name}',
    token: 'TOKEN_1_XXXXX'
  })
})
.then(res => res.json())
.then(data => console.log(data));`;

  return (
    <Box sx={{ minHeight: '100vh' }}>
      <AnimatedBackground />
      <Navbar />
      {showConfetti && <Confetti recycle={false} numberOfPieces={500} />}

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
                background: 'linear-gradient(135deg, #f59e0b 0%, #fbbf24 100%)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                flexShrink: 0,
              }}
            >
              <TokenIcon sx={{ color: 'white', fontSize: 28 }} />
            </Box>
            <Box sx={{ flex: 1, minWidth: 0 }}>
              <Typography variant="overline" color="text.secondary">
                Task 3
              </Typography>
              <Typography variant="h4" sx={{ fontWeight: 700, fontSize: { xs: '1.25rem', sm: '1.5rem', md: '2.125rem' } }}>
                Token Hunt Challenge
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

          <Typography variant="body1" color="text.secondary" sx={{ mb: 2 }}>
            Use your RAG system to find 5 hidden tokens in the knowledge base, then submit them via API calls. 
            This is a code-driven challenge - write scripts to automate your token claims!
          </Typography>

          {/* Progress */}
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
            <LinearProgress
              variant="determinate"
              value={(tokensFound / 5) * 100}
              sx={{
                flex: 1,
                height: 8,
                borderRadius: 4,
                bgcolor: 'rgba(255, 255, 255, 0.1)',
                '& .MuiLinearProgress-bar': {
                  borderRadius: 4,
                  background: 'linear-gradient(90deg, #f59e0b 0%, #fbbf24 100%)',
                },
              }}
            />
            <Typography variant="body2" color="text.secondary">
              {tokensFound}/5 tokens found
            </Typography>
          </Box>
        </MotionBox>

        {isCompleted && (
          <Alert severity="success" icon={<TrophyIcon />} sx={{ mb: 4 }}>
            <Typography variant="body1" sx={{ fontWeight: 600 }}>
              🎉 Amazing! You've found all 5 tokens and earned 10 points!
            </Typography>
          </Alert>
        )}

        <Grid container spacing={{ xs: 2, md: 3 }}>
          {/* Challenge Instructions */}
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
              <Typography variant="h5" sx={{ fontWeight: 600, mb: 3, display: 'flex', alignItems: 'center', gap: 1 }}>
                <TokenIcon sx={{ color: 'warning.main' }} /> How to Hunt Tokens
              </Typography>

              <Stepper orientation="vertical" activeStep={-1}>
                <Step expanded>
                  <StepLabel>
                    <Typography variant="h6">Find Tokens in the Knowledge Base</Typography>
                  </StepLabel>
                  <StepContent>
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                      Use your RAG system (Task 1) to search the knowledge base. Tokens are hidden as special codes in the format:
                    </Typography>
                    <Paper
                      sx={{
                        p: 2,
                        bgcolor: 'rgba(0, 0, 0, 0.4)',
                        fontFamily: 'monospace',
                        textAlign: 'center',
                        mb: 2
                      }}
                    >
                      <Typography variant="h6" sx={{ color: '#fbbf24', fontFamily: 'monospace' }}>
                        TOKEN_X_ABCDE
                      </Typography>
                    </Paper>
                    <Typography variant="body2" color="text.secondary">
                      Where X is the token number (1-5) and ABCDE is a unique code. Each token is worth 2 points!
                    </Typography>
                  </StepContent>
                </Step>

                <Step expanded>
                  <StepLabel>
                    <Typography variant="h6">Claim Tokens via API</Typography>
                  </StepLabel>
                  <StepContent>
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                      Once you find a token, submit it using a POST request to the API endpoint:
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
                        onClick={() => copyToClipboard(apiEndpoint)}
                        sx={{ position: 'absolute', top: 8, right: 8, fontSize: '0.75rem' }}
                      >
                        Copy
                      </Button>
                      <Typography variant="body2" sx={{ color: '#10b981', fontFamily: 'monospace' }}>
                        POST {apiEndpoint}
                      </Typography>
                    </Paper>
                    <Alert severity="info" sx={{ mb: 2 }}>
                      <Typography variant="body2">
                        <strong>Authentication Required:</strong> Get your auth token from the login response or browser localStorage.
                      </Typography>
                    </Alert>
                  </StepContent>
                </Step>

                <Step expanded>
                  <StepLabel>
                    <Typography variant="h6">Automate with Scripts</Typography>
                  </StepLabel>
                  <StepContent>
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                      Write scripts to automatically claim tokens as you find them. Examples below!
                    </Typography>
                  </StepContent>
                </Step>
              </Stepper>
            </MotionPaper>
          </Grid>

          {/* Your Credentials */}
          <Grid item xs={12} md={6}>
            <MotionPaper
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
              sx={{
                p: 3,
                borderRadius: 3,
                background: 'linear-gradient(135deg, rgba(245, 158, 11, 0.15) 0%, rgba(30, 41, 59, 0.9) 100%)',
                border: '1px solid rgba(245, 158, 11, 0.3)',
              }}
            >
              <Typography variant="h6" sx={{ fontWeight: 600, mb: 2 }}>
                📋 Your Team Info
              </Typography>
              <Box sx={{ mb: 2 }}>
                <Typography variant="body2" color="text.secondary">Team ID:</Typography>
                <Paper
                  sx={{
                    p: 1.5,
                    bgcolor: 'rgba(0, 0, 0, 0.3)',
                    fontFamily: 'monospace',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                  }}
                >
                  <Typography variant="body2" sx={{ color: '#fbbf24', fontFamily: 'monospace' }}>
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
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                  }}
                >
                  <Typography variant="body2" sx={{ color: '#fbbf24', fontFamily: 'monospace' }}>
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

          {/* Progress Tracker */}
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
              <Typography variant="h6" sx={{ fontWeight: 600, mb: 2 }}>
                🏆 Your Progress
              </Typography>
              <List>
                {[1, 2, 3, 4, 5].map((tokenNum) => {
                  const found = tokenNum <= tokensFound;
                  return (
                    <ListItem key={tokenNum}>
                      <ListItemIcon>
                        {found ? 
                          <CheckIcon sx={{ color: 'success.main' }} /> : 
                          <Box sx={{ width: 24, height: 24, borderRadius: '50%', border: '2px solid', borderColor: 'text.secondary' }} />
                        }
                      </ListItemIcon>
                      <ListItemText
                        primary={`Token #${tokenNum}`}
                        secondary={found ? "Found!" : "+2 points"}
                        primaryTypographyProps={{ fontWeight: 600 }}
                      />
                    </ListItem>
                  );
                })}
              </List>
            </MotionPaper>
          </Grid>

          {/* Code Examples */}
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
              <Typography variant="h6" sx={{ fontWeight: 600, mb: 2, display: 'flex', alignItems: 'center', gap: 1 }}>
                <CodeIcon /> Code Examples
              </Typography>

              <Grid container spacing={2}>
                {/* cURL Example */}
                <Grid item xs={12} sm={6} md={4}>
                  <Typography variant="subtitle2" sx={{ mb: 1, color: 'primary.main' }}>
                    cURL
                  </Typography>
                  <Paper
                    sx={{
                      p: 2,
                      bgcolor: 'rgba(0, 0, 0, 0.4)',
                      fontFamily: 'monospace',
                      position: 'relative',
                      maxHeight: 300,
                      overflow: 'auto',
                    }}
                  >
                    <Button
                      size="small"
                      startIcon={<CopyIcon />}
                      onClick={() => copyToClipboard(curlExample)}
                      sx={{ position: 'absolute', top: 8, right: 8, fontSize: '0.75rem' }}
                    >
                      Copy
                    </Button>
                    <Typography variant="caption" sx={{ color: '#10b981', fontFamily: 'monospace', whiteSpace: 'pre-wrap', display: 'block', mt: 4 }}>
                      {curlExample}
                    </Typography>
                  </Paper>
                </Grid>

                {/* Python Example */}
                <Grid item xs={12} sm={6} md={4}>
                  <Typography variant="subtitle2" sx={{ mb: 1, color: 'primary.main' }}>
                    Python
                  </Typography>
                  <Paper
                    sx={{
                      p: 2,
                      bgcolor: 'rgba(0, 0, 0, 0.4)',
                      fontFamily: 'monospace',
                      position: 'relative',
                      maxHeight: 300,
                      overflow: 'auto',
                    }}
                  >
                    <Button
                      size="small"
                      startIcon={<CopyIcon />}
                      onClick={() => copyToClipboard(pythonExample)}
                      sx={{ position: 'absolute', top: 8, right: 8, fontSize: '0.75rem' }}
                    >
                      Copy
                    </Button>
                    <Typography variant="caption" sx={{ color: '#10b981', fontFamily: 'monospace', whiteSpace: 'pre-wrap', display: 'block', mt: 4 }}>
                      {pythonExample}
                    </Typography>
                  </Paper>
                </Grid>

                {/* JavaScript Example */}
                <Grid item xs={12} sm={6} md={4}>
                  <Typography variant="subtitle2" sx={{ mb: 1, color: 'primary.main' }}>
                    JavaScript
                  </Typography>
                  <Paper
                    sx={{
                      p: 2,
                      bgcolor: 'rgba(0, 0, 0, 0.4)',
                      fontFamily: 'monospace',
                      position: 'relative',
                      maxHeight: 300,
                      overflow: 'auto',
                    }}
                  >
                    <Button
                      size="small"
                      startIcon={<CopyIcon />}
                      onClick={() => copyToClipboard(jsExample)}
                      sx={{ position: 'absolute', top: 8, right: 8, fontSize: '0.75rem' }}
                    >
                      Copy
                    </Button>
                    <Typography variant="caption" sx={{ color: '#10b981', fontFamily: 'monospace', whiteSpace: 'pre-wrap', display: 'block', mt: 4 }}>
                      {jsExample}
                    </Typography>
                  </Paper>
                </Grid>
              </Grid>
            </MotionPaper>
          </Grid>

          {/* Tips */}
          <Grid item xs={12}>
            <MotionPaper
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.5 }}
              sx={{
                p: 3,
                borderRadius: 3,
                background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.15) 0%, rgba(30, 41, 59, 0.9) 100%)',
                border: '1px solid rgba(99, 102, 241, 0.3)',
              }}
            >
              <Typography variant="h6" sx={{ fontWeight: 600, mb: 2 }}>
                💡 Tips & Hints
              </Typography>
              <Typography variant="body2" color="text.secondary" component="div">
                <ul style={{ margin: 0, paddingLeft: 20 }}>
                  <li>Tokens are hidden in the RAG knowledge base documents</li>
                  <li>Use semantic search queries related to AI, RAG, transformers, embeddings, etc.</li>
                  <li>Token format: <code style={{ background: 'rgba(0,0,0,0.3)', padding: '2px 6px', borderRadius: 4 }}>TOKEN_X_XXXXX</code> where X is 1-5</li>
                  <li>Each token can only be claimed once per team</li>
                  <li>You need to be authenticated - include your Bearer token in the Authorization header</li>
                  <li>The API will return success/error messages to guide you</li>
                </ul>
              </Typography>
            </MotionPaper>
          </Grid>
        </Grid>
      </Container>
    </Box>
  );
};

export default TokenTask;
