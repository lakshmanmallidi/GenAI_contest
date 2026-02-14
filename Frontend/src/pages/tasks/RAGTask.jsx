import { useState, useEffect } from 'react';
import {
  Box,
  Container,
  Typography,
  Button,
  Paper,
  Stepper,
  Step,
  StepLabel,
  StepContent,
  Alert,
  Chip,
  LinearProgress,
  Grid,
  List,
  ListItem,
  ListItemText,
  IconButton,
} from '@mui/material';
import {
  Psychology as RAGIcon,
  CheckCircle as CheckIcon,
  ArrowBack as BackIcon,
  Star as StarIcon,
  ContentCopy as CopyIcon,
  Code as CodeIcon,
  EmojiEvents as TrophyIcon,
  CloudDownload as DownloadIcon,
  Visibility as VisibilityIcon,
  VisibilityOff as VisibilityOffIcon,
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

const RAGTask = () => {
  const [questions, setQuestions] = useState([]);
  const [taskStatus, setTaskStatus] = useState(null);
  const [loading, setLoading] = useState(true);
  const [showConfetti, setShowConfetti] = useState(false);
  const [showToken, setShowToken] = useState(false);

  const navigate = useNavigate();
  const { enqueueSnackbar } = useSnackbar();
  const { team } = useAuth();

  const authToken = localStorage.getItem('token') || '';

  const maskToken = (token) => {
    if (!token || token.length < 20) return '***';
    return token.substring(0, 15) + '...' + token.substring(token.length - 15);
  };

  useEffect(() => {
    fetchQuestions();
    fetchStatus();
    // Auto-refresh status every 30 seconds
    const interval = setInterval(fetchStatus, 30000);
    return () => clearInterval(interval);
  }, []);

  const fetchQuestions = async () => {
    try {
      const response = await tasksAPI.getRAGQuestions();
      setQuestions(response.data.questions || []);
    } catch (error) {
      enqueueSnackbar('Failed to load questions', { variant: 'error' });
    } finally {
      setLoading(false);
    }
  };

  const fetchStatus = async () => {
    try {
      const response = await tasksAPI.getAllTasksStatus();
      const task1 = response.data?.tasks?.find(t => t.task_number === 1);
      setTaskStatus(task1);

      // Check if newly completed
      if (task1?.is_completed && !loading) {
        setShowConfetti(true);
        setTimeout(() => setShowConfetti(false), 5000);
      }
    } catch (error) {
      console.error('Failed to check status:', error);
    }
  };

  const copyToClipboard = (text) => {
    navigator.clipboard.writeText(text);
    enqueueSnackbar('Copied to clipboard!', { variant: 'info' });
  };

  const downloadDatabase = async () => {
    try {
      enqueueSnackbar('Preparing database download...', { variant: 'info' });
      
      const apiUrl = import.meta.env.VITE_API_URL || 'https://zqeg5dyhyh.ap-south-1.awsapprunner.com/api';
      const response = await fetch(`${apiUrl}/tasks/rag/download-database`, {
        method: 'GET',
      });

      if (!response.ok) {
        throw new Error('Download failed');
      }

      // Get the blob from response
      const blob = await response.blob();
      
      // Create download link
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'company_policies_db.zip';
      document.body.appendChild(a);
      a.click();
      
      // Cleanup
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
      
      enqueueSnackbar('Database downloaded successfully!', { variant: 'success' });
    } catch (error) {
      console.error('Download error:', error);
      enqueueSnackbar('Failed to download database', { variant: 'error' });
    }
  };

  if (loading) {
    return <LoadingSpinner fullScreen message="Loading questions..." />;
  }

  const isCompleted = taskStatus?.is_completed;
  const currentPoints = taskStatus?.current_points || 0;

  // API endpoint and examples
  const apiUrl = import.meta.env.VITE_API_URL || 'https://zqeg5dyhyh.ap-south-1.awsapprunner.com/api';
  const apiEndpoint = `${apiUrl}/tasks/rag/submit`;
  
  const curlExample = `curl -X POST "${apiEndpoint}" \\
  -H "Content-Type: application/json" \\
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \\
  -d '{
    "team_id": "${team?.id}",
    "team_name": "${team?.team_name}",
    "answers": [
      {"question": "What is RAG?", "answer": "Your answer here"},
      {"question": "...", "answer": "..."}
    ]
  }'`;

  const pythonExample = `import requests

url = "${apiEndpoint}"
headers = {
    "Content-Type": "application/json",
    "Authorization": "Bearer YOUR_TOKEN_HERE"
}

# Prepare answers for all 20 questions
answers = []
for q in questions:
    answer = get_rag_answer(q)  # Your RAG logic
    answers.append({
        "question": q["question"],
        "answer": answer
    })

data = {
    "team_id": "${team?.id}",
    "team_name": "${team?.team_name}",
    "answers": answers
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
    answers: [
      {question: "What is RAG?", answer: "Your answer"},
      // ... all 15 question-answer pairs
    ]
  })
})
.then(res => res.json())
.then(data => console.log(data));`;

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
                background: 'linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                flexShrink: 0,
              }}
            >
              <RAGIcon sx={{ color: 'white', fontSize: 28 }} />
            </Box>
            <Box sx={{ flex: 1, minWidth: 0 }}>
              <Typography variant="overline" color="text.secondary">
                Task 1
              </Typography>
              <Typography variant="h4" sx={{ fontWeight: 700, fontSize: { xs: '1.25rem', sm: '1.5rem', md: '2.125rem' } }}>
                RAG Evaluation Challenge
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
            Build a RAG system to answer 20 questions about historical stories and Swecha activities. Submit your answers via API for scoring. 
            This is a code-driven challenge - automate your RAG pipeline!
          </Typography>
        </MotionBox>

        {isCompleted && (
          <Alert severity="success" icon={<TrophyIcon />} sx={{ mb: 4 }}>
            <Typography variant="body1" sx={{ fontWeight: 600 }}>
              🎉 Perfect! You've completed the RAG challenge with {currentPoints} points!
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
                <RAGIcon sx={{ color: 'primary.main' }} /> How It Works
              </Typography>

              <Stepper orientation="vertical" activeStep={-1}>
                <Step expanded>
                  <StepLabel>
                    <Typography variant="h6">Download the Knowledge Base</Typography>
                  </StepLabel>
                  <StepContent>
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                      Download the ChromaDB database containing company policy documents. This database is pre-embedded using nomic-embed-text model via Ollama.
                    </Typography>
                    <Button
                      variant="contained"
                      startIcon={<DownloadIcon />}
                      onClick={downloadDatabase}
                      sx={{
                        mb: 2,
                        background: 'linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%)',
                        '&:hover': {
                          background: 'linear-gradient(135deg, #5558e3 0%, #7c4ee8 100%)',
                        }
                      }}
                    >
                      Download Database (ZIP)
                    </Button>
                    <Alert severity="info" sx={{ mb: 2 }}>
                      <Typography variant="body2">
                        <strong>Database Details:</strong>
                      </Typography>
                      <Typography variant="body2" component="div">
                        <ul style={{ margin: '8px 0', paddingLeft: 20 }}>
                          <li>Format: ChromaDB persistent storage</li>
                          <li>Collection: company_policies</li>
                          <li>Embedding Model: nomic-embed-text</li>
                          <li>Documents: TechCorp company policies</li>
                        </ul>
                      </Typography>
                    </Alert>
                    <Typography variant="body2" color="text.secondary">
                      Extract the ZIP file and use it in your RAG application to answer the questions.
                    </Typography>
                  </StepContent>
                </Step>

                <Step expanded>
                  <StepLabel>
                    <Typography variant="h6">Get the Questions</Typography>
                  </StepLabel>
                  <StepContent>
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                      Fetch the 20 RAG questions from the API endpoint:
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
                        onClick={() => copyToClipboard(`${apiUrl}/tasks/rag/questions`)}
                        sx={{ position: 'absolute', top: 8, right: 8, fontSize: '0.75rem' }}
                      >
                        Copy
                      </Button>
                      <Typography variant="body2" sx={{ color: '#10b981', fontFamily: 'monospace' }}>
                        GET {apiUrl}/tasks/rag/questions
                      </Typography>
                    </Paper>
                    <Typography variant="body2" color="text.secondary">
                      No authentication required for getting questions.
                    </Typography>
                  </StepContent>
                </Step>

                <Step expanded>
                  <StepLabel>
                    <Typography variant="h6">Build Your RAG System</Typography>
                  </StepLabel>
                  <StepContent>
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                      Create a Retrieval-Augmented Generation system using the downloaded database:
                    </Typography>
                    <Typography variant="body2" color="text.secondary" component="div">
                      <ul style={{ margin: 0, paddingLeft: 20 }}>
                        <li>Connect to the downloaded ChromaDB database</li>
                        <li>Use the same embedding model (nomic-embed-text via Ollama)</li>
                        <li>Query the knowledge base for each question</li>
                        <li>Generate answers using an LLM with retrieved context</li>
                        <li>Format into API submission structure</li>
                      </ul>
                    </Typography>
                  </StepContent>
                </Step>

                <Step expanded>
                  <StepLabel>
                    <Typography variant="h6">Submit Your Answers via API</Typography>
                  </StepLabel>
                  <StepContent>
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                      Send all 15 answers in a single POST request:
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
                    <Alert severity="info">
                      <Typography variant="body2">
                        <strong>Authentication Required:</strong> Include your Bearer token in the Authorization header.
                      </Typography>
                    </Alert>
                  </StepContent>
                </Step>
              </Stepper>
            </MotionPaper>
          </Grid>

          {/* Questions List */}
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
                maxHeight: 600,
                overflow: 'auto',
              }}
            >
              <Typography variant="h6" sx={{ fontWeight: 600, mb: 2 }}>
                📝 The Questions ({questions.length})
              </Typography>
              <List>
                {questions.map((q, index) => (
                  <ListItem key={index} sx={{ display: 'block', mb: 1, px: 2, py: 1, borderRadius: 1, bgcolor: 'rgba(0,0,0,0.2)' }}>
                    <Typography variant="caption" color="primary.main" sx={{ fontWeight: 600 }}>
                      Q{q.number || index + 1}
                    </Typography>
                    <ListItemText
                      primary={typeof q === 'object' ? q.question : q}
                      primaryTypographyProps={{ variant: 'body2', mt: 0.5 }}
                    />
                  </ListItem>
                ))}
              </List>
            </MotionPaper>
          </Grid>

          {/* Your Credentials */}
          <Grid item xs={12} md={6}>
            <MotionPaper
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 }}
              sx={{
                p: 3,
                borderRadius: 3,
                background: 'linear-gradient(135deg, rgba(139, 92, 246, 0.15) 0%, rgba(30, 41, 59, 0.9) 100%)',
                border: '1px solid rgba(139, 92, 246, 0.3)',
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
                  <Typography variant="body2" sx={{ color: '#8b5cf6', fontFamily: 'monospace' }}>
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
              <Box sx={{ mb: 2 }}>
                <Typography variant="body2" color="text.secondary">Auth Token:</Typography>
                <Paper
                  sx={{
                    p: 1.5,
                    bgcolor: 'rgba(0, 0, 0, 0.3)',
                    fontFamily: 'monospace',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    gap: 1,
                  }}
                >
                  <Typography 
                    variant="body2" 
                    sx={{ 
                      color: '#8b5cf6', 
                      fontFamily: 'monospace',
                      flex: 1,
                      wordBreak: 'break-all',
                      fontSize: '0.75rem',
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
                    startIcon={<CopyIcon />}
                    onClick={() => copyToClipboard(authToken)}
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
                  <Typography variant="body2" sx={{ color: '#8b5cf6', fontFamily: 'monospace' }}>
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

              <Alert severity="warning" sx={{ mt: 2 }}>
                <Typography variant="body2">
                  <strong>Scoring:</strong> Each question is evaluated using semantic similarity. 
                  Aim for accurate, comprehensive answers!
                </Typography>
              </Alert>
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
                background: 'linear-gradient(135deg, rgba(16, 185, 129, 0.15) 0%, rgba(30, 41, 59, 0.9) 100%)',
                border: '1px solid rgba(16, 185, 129, 0.3)',
              }}
            >
              <Typography variant="h6" sx={{ fontWeight: 600, mb: 2 }}>
                💡 Tips for Success
              </Typography>
              <Typography variant="body2" color="text.secondary" component="div">
                <ul style={{ margin: 0, paddingLeft: 20 }}>
                  <li><strong>Use a good embedding model:</strong> OpenAI embeddings or HuggingFace models work well</li>
                  <li><strong>Chunk your documents effectively:</strong> 500-1000 tokens per chunk is a good starting point</li>
                  <li><strong>Retrieve enough context:</strong> Top 3-5 relevant chunks usually provide good results</li>
                  <li><strong>Include source information:</strong> Reference the documents you used in your answers</li>
                  <li><strong>Be comprehensive:</strong> Scoring is based on semantic similarity - detailed answers score better</li>
                  <li><strong>Test your pipeline:</strong> Try a few questions manually before submitting all 15</li>
                </ul>
              </Typography>
            </MotionPaper>
          </Grid>
        </Grid>
      </Container>
    </Box>
  );
};

export default RAGTask;
