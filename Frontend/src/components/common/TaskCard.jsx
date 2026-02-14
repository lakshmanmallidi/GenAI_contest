import { Box, Typography, Paper, Chip, Button, LinearProgress } from '@mui/material';
import { motion } from 'framer-motion';
import {
  CheckCircle as CheckIcon,
  PlayArrow as StartIcon,
  Lock as LockIcon,
  Star as StarIcon,
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';

const MotionPaper = motion.create(Paper);

const TaskCard = ({
  taskNumber,
  title,
  description,
  icon: Icon,
  maxPoints,
  earnedPoints = 0,
  status = 'available', // 'available', 'in-progress', 'completed', 'locked'
  route,
  gradient = 'linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%)',
  delay = 0,
}) => {
  const navigate = useNavigate();
  const isCompleted = status === 'completed';
  const isLocked = status === 'locked';
  const progress = maxPoints > 0 ? (earnedPoints / maxPoints) * 100 : 0;

  const statusConfig = {
    available: { label: 'Start', color: 'primary', icon: StartIcon },
    'in-progress': { label: 'Continue', color: 'warning', icon: StartIcon },
    completed: { label: 'Completed', color: 'success', icon: CheckIcon },
    locked: { label: 'Locked', color: 'default', icon: LockIcon },
  };

  const currentStatus = statusConfig[status] || statusConfig.available;

  return (
    <MotionPaper
      initial={{ opacity: 0, y: 30 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay }}
      whileHover={!isLocked ? { 
        y: -8,
        boxShadow: '0 25px 50px rgba(0, 0, 0, 0.3)',
      } : {}}
      sx={{
        borderRadius: 4,
        overflow: 'hidden',
        background: 'linear-gradient(135deg, rgba(30, 41, 59, 0.9) 0%, rgba(15, 23, 42, 0.95) 100%)',
        border: '1px solid rgba(255, 255, 255, 0.1)',
        opacity: isLocked ? 0.6 : 1,
        cursor: isLocked ? 'not-allowed' : 'pointer',
        position: 'relative',
        '&::before': isCompleted ? {
          content: '""',
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: 'linear-gradient(135deg, rgba(16, 185, 129, 0.1) 0%, transparent 50%)',
          pointerEvents: 'none',
        } : {},
      }}
      onClick={() => !isLocked && route && navigate(route)}
    >
      {/* Top gradient bar */}
      <Box
        sx={{
          height: 4,
          background: gradient,
        }}
      />

      <Box sx={{ p: { xs: 2, sm: 3 } }}>
        {/* Header */}
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 3 }}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, flex: 1, minWidth: 0 }}>
            <motion.div
              animate={isCompleted ? { rotate: [0, 360] } : {}}
              transition={{ duration: 0.5 }}
            >
              <Box
                sx={{
                  width: 56,
                  height: 56,
                  borderRadius: 3,
                  background: gradient,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  boxShadow: '0 8px 24px rgba(99, 102, 241, 0.3)',
                  flexShrink: 0,
                }}
              >
                {Icon && <Icon sx={{ color: 'white', fontSize: 28 }} />}
              </Box>
            </motion.div>
            <Box sx={{ minWidth: 0, flex: 1 }}>
              <Typography variant="overline" color="text.secondary" sx={{ letterSpacing: 2, display: 'block' }}>
                Task {taskNumber}
              </Typography>
              <Typography variant="h5" sx={{ fontWeight: 700, fontSize: { xs: '1.1rem', sm: '1.5rem' } }}>
                {title}
              </Typography>
            </Box>
          </Box>
          {/* Points badge */}
          <Chip
            icon={<StarIcon sx={{ fontSize: 16 }} />}
            label={`${earnedPoints}/${maxPoints} pts`}
            sx={{
              background: isCompleted 
                ? 'linear-gradient(135deg, rgba(16, 185, 129, 0.2) 0%, rgba(52, 211, 153, 0.2) 100%)'
                : 'rgba(255, 255, 255, 0.1)',
              border: isCompleted 
                ? '1px solid rgba(16, 185, 129, 0.3)'
                : '1px solid rgba(255, 255, 255, 0.1)',
              color: isCompleted ? 'secondary.main' : 'text.primary',
              fontWeight: 600,
              minWidth: 80,
              flexShrink: 0,
            }}
          />
        </Box>

        {/* Description */}
        <Typography
          variant="body2"
          color="text.secondary"
          sx={{ 
            mb: 3, 
            lineHeight: 1.7,
            minHeight: { xs: 'auto', sm: '4.5rem' },
            display: '-webkit-box',
            WebkitLineClamp: 3,
            WebkitBoxOrient: 'vertical',
            overflow: 'hidden',
          }}
        >
          {description}
        </Typography>

        {/* Progress */}
        <Box sx={{ mb: 3 }}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
            <Typography variant="caption" color="text.secondary">
              Progress
            </Typography>
            <Typography variant="caption" sx={{ color: 'primary.main', fontWeight: 600 }}>
              {Math.round(progress)}%
            </Typography>
          </Box>
          <LinearProgress
            variant="determinate"
            value={progress}
            sx={{
              height: 6,
              borderRadius: 3,
              backgroundColor: 'rgba(255, 255, 255, 0.1)',
              '& .MuiLinearProgress-bar': {
                borderRadius: 3,
                background: gradient,
              },
            }}
          />
        </Box>

        {/* Action Button */}
        <Button
          fullWidth
          variant={isCompleted ? 'outlined' : 'contained'}
          size="large"
          startIcon={<currentStatus.icon />}
          disabled={isLocked}
          onClick={(e) => {
            e.stopPropagation();
            if (!isLocked && route) navigate(route);
          }}
          sx={{
            borderRadius: 2,
            py: 1.5,
            fontWeight: 600,
            ...(isCompleted ? {
              borderColor: 'secondary.main',
              color: 'secondary.main',
              '&:hover': {
                borderColor: 'secondary.light',
                backgroundColor: 'rgba(16, 185, 129, 0.1)',
              },
            } : {
              background: gradient,
              '&:hover': {
                opacity: 0.9,
              },
            }),
          }}
        >
          {currentStatus.label}
        </Button>
      </Box>
    </MotionPaper>
  );
};

export default TaskCard;
