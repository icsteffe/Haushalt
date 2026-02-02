import React, { ReactNode } from 'react';
import { cn } from '../../../utils/cn';

interface BadgeProps {
  children: ReactNode;
  variant?: 'default' | 'completed' | 'todo' | 'due-today' | 'overdue';
  size?: 'sm' | 'md';
}

export default function Badge({ children, variant = 'default', size = 'md' }: BadgeProps) {
  const variants = {
    default: 'bg-chalk-cream text-chalk-charcoal border border-chalk-gray/20',
    completed: 'bg-status-completed text-status-completed-dark border border-status-completed-border',
    todo: 'bg-status-todo text-status-todo-dark border border-status-todo-border',
    'due-today': 'bg-status-due-today text-status-due-today-dark border border-status-due-today-border',
    overdue: 'bg-status-overdue text-status-overdue-dark border border-status-overdue-border',
  };

  const sizes = {
    sm: 'px-2 py-0.5 text-xs',
    md: 'px-3 py-1 text-sm',
  };

  return (
    <span className={cn('inline-flex items-center font-medium rounded-full', variants[variant], sizes[size])}>
      {children}
    </span>
  );
}
