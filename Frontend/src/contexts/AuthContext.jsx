import { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../services/api';

const AuthContext = createContext(null);

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

export const AuthProvider = ({ children }) => {
  const [team, setTeam] = useState(null);
  const [loading, setLoading] = useState(true);
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const navigate = useNavigate();

  // Check if user is logged in on mount
  useEffect(() => {
    const token = localStorage.getItem('token');
    if (token) {
      fetchTeamInfo();
    } else {
      setLoading(false);
    }
  }, []);

  const fetchTeamInfo = useCallback(async () => {
    try {
      const response = await api.get('/auth/me');
      setTeam(response.data);
      setIsAuthenticated(true);
    } catch (error) {
      console.error('Failed to fetch team info:', error);
      localStorage.removeItem('token');
      setIsAuthenticated(false);
    } finally {
      setLoading(false);
    }
  }, []);

  const login = async (teamCode) => {
    try {
      const response = await api.post('/auth/login', { team_code: teamCode });
      const { access_token, team_id, team_name } = response.data;
      
      localStorage.setItem('token', access_token);
      
      // Fetch full team info
      await fetchTeamInfo();
      
      return { success: true, team_name };
    } catch (error) {
      const message = error.response?.data?.detail || 'Login failed';
      return { success: false, error: message };
    }
  };

  const register = async (teamName, participants) => {
    try {
      const response = await api.post('/auth/register', {
        team_name: teamName,
        participants: participants.map(name => ({ name })),
      });
      
      return { 
        success: true, 
        teamCode: response.data.team_code,
        teamId: response.data.id,
        teamName: response.data.team_name,
      };
    } catch (error) {
      const message = error.response?.data?.detail || 'Registration failed';
      return { success: false, error: message };
    }
  };

  const logout = () => {
    localStorage.removeItem('token');
    setTeam(null);
    setIsAuthenticated(false);
    navigate('/');
  };

  const refreshTeamInfo = async () => {
    await fetchTeamInfo();
  };

  const value = {
    team,
    loading,
    isAuthenticated,
    login,
    register,
    logout,
    refreshTeamInfo,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};

export default AuthContext;
