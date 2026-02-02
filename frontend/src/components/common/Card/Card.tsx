import React, { HTMLAttributes, forwardRef } from 'react';
import { cn } from '../../../utils/cn';

interface CardProps extends HTMLAttributes<HTMLDivElement> {
  variant?: 'default' | 'elevated';
}

const Card = forwardRef<HTMLDivElement, CardProps>(
  ({ className, variant = 'default', children, ...props }, ref) => {
    const variants = {
      default: 'shadow-soft',
      elevated: 'shadow-medium',
    };

    return (
      <div
        ref={ref}
        className={cn('bg-white rounded-2xl p-4', variants[variant], className)}
        {...props}
      >
        {children}
      </div>
    );
  }
);

Card.displayName = 'Card';

export default Card;
