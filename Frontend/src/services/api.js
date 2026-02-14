import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'https://zqeg5dyhyh.ap-south-1.awsapprunner.com/api';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    // Check if this is an admin route
    if (config.url.startsWith('/admin/')) {
      const adminToken = localStorage.getItem('admin_token');
      if (adminToken) {
        config.headers.Authorization = `Bearer ${adminToken}`;
      }
    } else {
      const token = localStorage.getItem('token');
      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Token expired or invalid
      const isAdminRoute = error.config?.url?.startsWith('/admin/');
      if (isAdminRoute) {
        localStorage.removeItem('admin_token');
        if (window.location.pathname.startsWith('/admin')) {
          window.location.href = '/admin';
        }
      } else {
        localStorage.removeItem('token');
        if (window.location.pathname !== '/login' && window.location.pathname !== '/') {
          window.location.href = '/login';
        }
      }
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  me: () => api.get('/auth/me'),
  verify: () => api.get('/auth/verify'),
};

// Tasks API
export const tasksAPI = {
  // RAG Task
  getRAGQuestions: () => api.get('/tasks/rag/questions'),
  submitRAGAnswers: (data) => api.post('/tasks/rag/submit', data),
  downloadRAGDatabase: () => {
    const url = `${API_URL}/tasks/rag/download-database`;
    return url; // Return URL for download
  },
  
  // MCP Task
  getMCPInfo: () => api.get('/tasks/mcp/info'),
  downloadMCPServer: () => {
    const url = `${API_URL}/tasks/mcp/download`;
    window.open(url, '_blank');
  },
  mcpRegister: (data) => api.post('/tasks/mcp/register', data),
  mcpVote: (data) => api.post('/tasks/mcp/vote', data),
  getFoodRankings: () => api.get('/tasks/mcp/rankings'),
  getCodeBreakerInfo: (teamId) => api.get(`/tasks/mcp/codebreaker/info?team_id=${teamId}`),
  submitCodeBreaker: (data) => api.post('/tasks/mcp/codebreaker', data),
  
  // Token Hunt
  getTokenInfo: () => api.get('/tasks/tokens/info'),
  claimToken: (data) => api.post('/tasks/tokens/claim', data),
  getTokenStatus: () => api.get('/tasks/tokens/status'),
  getTokenHint: (num) => api.get(`/tasks/tokens/hint/${num}`),
  
  // Status
  getAllTasksStatus: () => api.get('/tasks/status'),
};

// Leaderboard API
export const leaderboardAPI = {
  get: (limit = 50) => api.get(`/leaderboard?limit=${limit}`),
  getLive: (limit = 50) => api.get(`/leaderboard/live?limit=${limit}`),
  getTop3: () => api.get('/leaderboard/top3'),
};

// Admin API
export const adminAPI = {
  login: (secretKey) => api.post('/admin/login', { secret_key: secretKey }),
  getDashboard: () => api.get('/admin/dashboard'),
  getTeams: () => api.get('/admin/teams'),
  getTeam: (id) => api.get(`/admin/teams/${id}`),
  getSubmissions: (taskNumber) => api.get(`/admin/submissions${taskNumber ? `?task_number=${taskNumber}` : ''}`),
  resetTeam: (id, options) => api.post(`/admin/teams/${id}/reset`, options),
  deleteTeam: (id) => api.delete(`/admin/teams/${id}`),
};

export default api;
