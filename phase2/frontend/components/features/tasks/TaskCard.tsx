// Stunning TaskCard with satisfying completion effects and confetti celebration

'use client';

import { useState, useCallback, useEffect } from 'react';
import { Task } from '@/lib/types/task';
import { apiClient } from '@/lib/api-client';
import { toast } from 'sonner';
import TaskActions from './TaskActions';
import { Calendar, Check, Sparkles } from 'lucide-react';

interface TaskCardProps {
  task: Task;
  onUpdate: (task: Task) => void;
  onDelete: (taskId: number) => void;
}

// Mini confetti burst component
function ConfettiBurst() {
  const colors = [
    'bg-primary',
    'bg-accent',
    'bg-chart-1',
    'bg-chart-2',
    'bg-chart-3',
    'bg-chart-4',
    'bg-chart-5',
  ];

  return (
    <div className="absolute inset-0 pointer-events-none overflow-hidden">
      {[...Array(20)].map((_, i) => {
        const angle = (i / 20) * 360;
        const distance = 60 + Math.random() * 40;
        const x = Math.cos((angle * Math.PI) / 180) * distance;
        const y = Math.sin((angle * Math.PI) / 180) * distance;
        const delay = Math.random() * 0.2;
        const size = 4 + Math.random() * 6;

        return (
          <div
            key={i}
            className={`absolute left-1/2 top-1/2 rounded-full ${colors[i % colors.length]}`}
            style={{
              width: size,
              height: size,
              animation: `confetti-burst 0.6s ease-out forwards`,
              animationDelay: `${delay}s`,
              '--x': `${x}px`,
              '--y': `${y}px`,
            } as React.CSSProperties}
          />
        );
      })}
      <style jsx>{`
        @keyframes confetti-burst {
          0% {
            transform: translate(-50%, -50%) scale(0);
            opacity: 1;
          }
          100% {
            transform: translate(calc(-50% + var(--x)), calc(-50% + var(--y))) scale(1);
            opacity: 0;
          }
        }
      `}</style>
    </div>
  );
}

// Success ring animation
function SuccessRing() {
  return (
    <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
      <div
        className="w-8 h-8 rounded-full border-2 border-primary"
        style={{
          animation: 'success-ring 0.6s ease-out forwards',
        }}
      />
      <style jsx>{`
        @keyframes success-ring {
          0% {
            transform: scale(0.8);
            opacity: 1;
          }
          100% {
            transform: scale(2);
            opacity: 0;
          }
        }
      `}</style>
    </div>
  );
}

export default function TaskCard({ task, onUpdate, onDelete }: TaskCardProps) {
  const [isCompleted, setIsCompleted] = useState(task.completed);
  const [isHovered, setIsHovered] = useState(false);
  const [showConfetti, setShowConfetti] = useState(false);
  const [showSuccessRing, setShowSuccessRing] = useState(false);
  const [isAnimating, setIsAnimating] = useState(false);

  // Sync with prop changes
  useEffect(() => {
    setIsCompleted(task.completed);
  }, [task.completed]);

  const handleToggle = useCallback(async () => {
    if (isAnimating) return;

    const previousState = isCompleted;
    const newState = !isCompleted;

    setIsAnimating(true);
    setIsCompleted(newState);

    // Trigger celebration effects when completing
    if (newState) {
      setShowSuccessRing(true);
      setShowConfetti(true);
      setTimeout(() => {
        setShowSuccessRing(false);
        setShowConfetti(false);
      }, 700);
    }

    try {
      const updatedTask = await apiClient.tasks.update(task.id, {
        completed: newState,
      });
      onUpdate(updatedTask);

      if (newState) {
        toast.success('Task completed!', {
          icon: <Sparkles className="w-4 h-4 text-primary" />,
          description: 'Great job! Keep up the momentum!',
        });
      } else {
        toast.info('Task reopened', {
          description: "Let's get it done this time!",
        });
      }
    } catch {
      setIsCompleted(previousState);
      toast.error('Failed to update task', {
        description: 'Please try again',
      });
    } finally {
      setIsAnimating(false);
    }
  }, [task.id, isCompleted, isAnimating, onUpdate]);

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24));
    const diffHours = Math.floor(diffMs / (1000 * 60 * 60));
    const diffMins = Math.floor(diffMs / (1000 * 60));

    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins}m ago`;
    if (diffHours < 24) return `${diffHours}h ago`;
    if (diffDays === 0) return 'Today';
    if (diffDays === 1) return 'Yesterday';
    if (diffDays < 7) return `${diffDays}d ago`;

    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
  };

  return (
    <li
      className={`group relative overflow-hidden rounded-2xl border transition-all duration-300 animate-fade-in ${
        isCompleted
          ? 'bg-muted/20 border-muted/50'
          : 'bg-card border-border/50 hover:border-primary/30 hover:shadow-xl hover:shadow-primary/5 hover:-translate-y-0.5'
      }`}
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
    >
      {/* Gradient accent line */}
      <div
        className={`absolute left-0 top-0 bottom-0 w-1 transition-all duration-300 ${
          isCompleted
            ? 'bg-green-500/50'
            : 'opacity-0 group-hover:opacity-100 gradient-primary'
        }`}
      />

      {/* Glow effect on hover */}
      <div
        className={`absolute inset-0 gradient-mesh opacity-0 transition-opacity duration-300 ${
          !isCompleted && isHovered ? 'opacity-30' : ''
        }`}
      />

      <div className="relative flex items-start gap-4 p-5">
        {/* Custom checkbox with celebration effects */}
        <div className="relative flex-shrink-0 mt-0.5">
          <button
            onClick={handleToggle}
            disabled={isAnimating}
            className={`relative w-7 h-7 rounded-full border-2 flex items-center justify-center transition-all duration-300 ${
              isCompleted
                ? 'border-green-500 bg-green-500 text-white scale-110'
                : 'border-muted-foreground/30 hover:border-primary hover:bg-primary/10 hover:scale-110'
            } ${isAnimating ? 'scale-125' : ''}`}
            aria-label={`Mark "${task.title}" as ${isCompleted ? 'incomplete' : 'complete'}`}
          >
            {isCompleted && (
              <Check
                className="w-4 h-4 animate-spring-pop"
                strokeWidth={3}
              />
            )}
          </button>

          {/* Celebration effects */}
          {showSuccessRing && <SuccessRing />}
          {showConfetti && <ConfettiBurst />}
        </div>

        {/* Content */}
        <div className="flex-1 min-w-0">
          <h3
            className={`font-semibold text-base sm:text-lg leading-tight transition-all duration-300 ${
              isCompleted
                ? 'line-through text-muted-foreground/70'
                : 'text-foreground'
            }`}
          >
            {task.title}
          </h3>

          {task.description && (
            <p
              className={`mt-2 text-sm leading-relaxed line-clamp-2 transition-all duration-300 ${
                isCompleted
                  ? 'text-muted-foreground/50'
                  : 'text-muted-foreground'
              }`}
            >
              {task.description}
            </p>
          )}

          {/* Meta info */}
          <div className="flex flex-wrap items-center gap-3 mt-3">
            <span className="flex items-center gap-1.5 text-xs text-muted-foreground">
              <Calendar className="w-3.5 h-3.5" />
              {formatDate(task.created_at)}
            </span>

            {isCompleted && (
              <span className="inline-flex items-center gap-1 px-2.5 py-1 text-xs font-semibold rounded-full bg-green-500/10 text-green-600 dark:text-green-400 animate-fade-in-scale">
                <Check className="w-3 h-3" strokeWidth={3} />
                Done
              </span>
            )}
          </div>
        </div>

        {/* Desktop actions */}
        <div
          className={`hidden sm:flex items-center gap-1 transition-all duration-200 ${
            isHovered ? 'opacity-100 translate-x-0' : 'opacity-0 translate-x-2'
          }`}
        >
          <TaskActions task={task} onDelete={onDelete} variant="desktop" />
        </div>
      </div>

      {/* Mobile actions */}
      <div className="sm:hidden border-t border-border/50">
        <TaskActions task={task} onDelete={onDelete} variant="mobile" />
      </div>
    </li>
  );
}
