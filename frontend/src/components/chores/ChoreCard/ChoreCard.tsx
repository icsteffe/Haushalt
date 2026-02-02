import React, { useState } from 'react';
import { Check, SkipForward } from 'lucide-react';
import { cn } from '../../../utils/cn';
import { Card } from '../../common/Card';
import { Badge } from '../../common/Badge';
import { Avatar } from '../../common/Avatar';
import SkipButton from './SkipButton';
import type { ChoreAssignment, AssignmentStatus } from '../../../types';
import { formatDate } from '../../../utils/date';

interface ChoreCardProps {
  assignment: ChoreAssignment;
  onComplete?: () => void;
  onSkip?: (password: string, reason?: string) => void;
  onToggle?: () => void;
  isLoading?: boolean;
}

const statusVariants: Record<AssignmentStatus, 'completed' | 'todo' | 'due-today' | 'overdue'> = {
  completed: 'completed',
  pending: 'todo',
  skipped: 'todo',
  overdue: 'overdue',
};

const statusLabels: Record<AssignmentStatus, string> = {
  completed: 'Completed',
  pending: 'To Do',
  skipped: 'Skipped',
  overdue: 'Overdue',
};

export default function ChoreCard({
  assignment,
  onComplete,
  onSkip,
  onToggle,
  isLoading,
}: ChoreCardProps) {
  const [showSkipModal, setShowSkipModal] = useState(false);

  const isCompleted = assignment.status === 'completed';
  const isSkipped = assignment.status === 'skipped';
  const isOverdue = assignment.status === 'overdue';
  const isDueToday = assignment.end_date && new Date(assignment.end_date).toDateString() === new Date().toDateString();

  const badgeVariant = isDueToday && assignment.status === 'pending'
    ? 'due-today'
    : statusVariants[assignment.status];

  const handleComplete = () => {
    if (onToggle) {
      onToggle();
    } else if (onComplete) {
      onComplete();
    }
  };

  const handleSkip = (password: string, reason?: string) => {
    if (onSkip) {
      onSkip(password, reason);
    }
    setShowSkipModal(false);
  };

  return (
    <>
      <Card
        className={cn(
          'relative transition-all duration-200 hover:shadow-medium',
          isCompleted && 'bg-status-completed/30',
          isOverdue && 'border-2 border-status-overdue-dark/50'
        )}
      >
        <div className="flex items-start gap-4">
          {/* Chore icon placeholder */}
          <div className="w-12 h-12 rounded-xl bg-chalk-cream flex items-center justify-center text-2xl">
            {assignment.chore_icon === 'default' ? '📋' : assignment.chore_icon}
          </div>

          <div className="flex-1 min-w-0">
            {/* Header */}
            <div className="flex items-center justify-between gap-2 mb-1">
              <h3 className={cn(
                'font-semibold text-chalk-charcoal truncate',
                isCompleted && 'line-through opacity-60'
              )}>
                {assignment.chore_name}
              </h3>
              <Badge variant={badgeVariant} size="sm">
                {isDueToday && assignment.status === 'pending' ? 'Due Today' : statusLabels[assignment.status]}
              </Badge>
            </div>

            {/* Assignee and points */}
            <div className="flex items-center gap-3 text-sm text-chalk-gray">
              {assignment.member_name && (
                <div className="flex items-center gap-1.5">
                  <Avatar
                    src={assignment.member_avatar}
                    name={assignment.member_name}
                    size="sm"
                    className="w-5 h-5"
                  />
                  <span>{assignment.member_name}</span>
                </div>
              )}
              {assignment.chore_points && (
                <span className="font-medium text-chalk-sage">
                  +{assignment.chore_points} pts
                </span>
              )}
            </div>

            {/* Due date */}
            {assignment.end_date && (
              <p className="text-xs text-chalk-gray mt-1">
                Due: {formatDate(assignment.end_date)}
              </p>
            )}
          </div>

          {/* Complete button */}
          {!isSkipped && (
            <button
              onClick={handleComplete}
              disabled={isLoading}
              className={cn(
                'w-10 h-10 rounded-xl flex items-center justify-center transition-all',
                isCompleted
                  ? 'bg-status-completed-dark text-white'
                  : 'bg-chalk-cream hover:bg-chalk-sage hover:text-white'
              )}
            >
              <Check className="w-5 h-5" />
            </button>
          )}
        </div>

        {/* Skip button - positioned at lower right */}
        {!isCompleted && !isSkipped && onSkip && (
          <SkipButton
            onSkip={handleSkip}
            isOpen={showSkipModal}
            onOpenChange={setShowSkipModal}
          />
        )}
      </Card>
    </>
  );
}
