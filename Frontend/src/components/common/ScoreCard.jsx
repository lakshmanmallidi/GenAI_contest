import { Box, Typography, LinearProgress, Paper, Chip } from '@mui/material';
import { motion } from 'framer-motion';
import {
  CheckCircle as CheckIcon,
  HourglassEmpty as PendingIcon,
  Lock as LockIcon,
} from '@mui/icons-material';

const MotionPaper = motion.create(Paper);

const ScoreCard = ({ 
  title, 
  score, 
  maxScore, 
  status = 'pending', // 'pending', 'completed', 'locked'
  icon: Icon,
  color = 'primary',
  delay = 0,
  onClick,
}) => {
  const percentage = maxScore > 0 ? (score / maxScore) * 100 : 0;

  const statusConfig = {
    pending: { label: 'In Progress', icon: PendingIcon, color: 'warning' },
    completed: { label: 'Completed', icon: CheckIcon, color: 'success' },
    locked: { label: 'Locked', icon: LockIcon, color: 'default' },
  };

  const currentStatus = statusConfig[status] || statusConfig.pending;
  const StatusIcon = currentStatus.icon;

  return (
    <MotionPaper
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay }}
      whileHover={{ 
        y: -4, 
        boxShadow: '0 20px 40px rgba(99, 102, 241, 0.2)',
      }}
      onClick={onClick}
      sx={{
        p: 3,
        borderRadius: 3,
        cursor: onClick ? 'pointer' : 'default',
        background: 'linear-gradient(135deg, rgba(30, 41, 59, 0.8) 0%, rgba(15, 23, 42, 0.9) 100%)',
        border: '1px solid rgba(255, 255, 255, 0.1)',
        backdropFilter: 'blur(10px)',
        position: 'relative',
        overflow: 'hidden',
        '&::before': {
          content: '""',
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          height: 3,
          background: `linear-gradient(90deg, ${
            color === 'primary' ? '#6366f1' : 
            color === 'secondary' ? '#10b981' : 
            color === 'warning' ? '#f59e0b' : '#6366f1'
          } 0%, transparent 100%)`,
        },
      }}
    >
      {/* Header */}
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 2 }}>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1.5 }}>
          {Icon && (
            <Box
              sx={{
                width: 40,
                height: 40,
                borderRadius: 2,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                background: `linear-gradient(135deg, ${
                  color === 'primary' ? 'rgba(99, 102, 241, 0.2)' : 
                  color === 'secondary' ? 'rgba(16, 185, 129, 0.2)' : 
                  color === 'warning' ? 'rgba(245, 158, 11, 0.2)' : 'rgba(99, 102, 241, 0.2)'
                } 0%, transparent 100%)`,
              }}
            >
              <Icon sx={{ color: `${color}.main`, fontSize: 22 }} />
            </Box>
          )}
          <Typography variant="h6" sx={{ fontWeight: 600 }}>
            {title}
          </Typography>
        </Box>
        <Chip
          icon={<StatusIcon sx={{ fontSize: 16 }} />}
          label={currentStatus.label}
          size="small"
          color={currentStatus.color}
          sx={{
            fontWeight: 500,
            fontSize: '0.7rem',
          }}
        />
      </Box>

      {/* Score Display */}
      <Box sx={{ mb: 2 }}>
        <Box sx={{ display: 'flex', alignItems: 'baseline', gap: 0.5 }}>
          <Typography
            variant="h3"
            sx={{
              fontWeight: 700,
              background: `linear-gradient(135deg, ${
                color === 'primary' ? '#6366f1, #a855f7' : 
                color === 'secondary' ? '#10b981, #34d399' : 
                color === 'warning' ? '#f59e0b, #fbbf24' : '#6366f1, #a855f7'
              })`,
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent',
            }}
          >
            {score}
          </Typography>
          <Typography variant="h6" color="text.secondary" sx={{ fontWeight: 500 }}>
            / {maxScore}
          </Typography>
        </Box>
        <Typography variant="body2" color="text.secondary">
          points earned
        </Typography>
      </Box>

      {/* Progress Bar */}
      <Box sx={{ position: 'relative' }}>
        <LinearProgress
          variant="determinate"
          value={percentage}
          sx={{
            height: 8,
            borderRadius: 4,
            backgroundColor: 'rgba(255, 255, 255, 0.1)',
            '& .MuiLinearProgress-bar': {
              borderRadius: 4,
              background: `linear-gradient(90deg, ${
                color === 'primary' ? '#6366f1, #8b5cf6' : 
                color === 'secondary' ? '#10b981, #34d399' : 
                color === 'warning' ? '#f59e0b, #fbbf24' : '#6366f1, #8b5cf6'
              })`,
            },
          }}
        />
        <Typography
          variant="caption"
          sx={{
            position: 'absolute',
            right: 0,
            top: -20,
            color: 'text.secondary',
            fontWeight: 600,
          }}
        >
          {Math.round(percentage)}%
        </Typography>
      </Box>
    </MotionPaper>
  );
};

export default ScoreCard;
