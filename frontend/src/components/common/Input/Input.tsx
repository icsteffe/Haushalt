import React, { InputHTMLAttributes, forwardRef } from 'react';
import { cn } from '../../../utils/cn';

interface InputProps extends InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
}

const Input = forwardRef<HTMLInputElement, InputProps>(
  ({ className, label, error, id, ...props }, ref) => {
    const inputId = id || label?.toLowerCase().replace(/\s+/g, '-');

    return (
      <div className="w-full">
        {label && (
          <label htmlFor={inputId} className="block text-sm font-medium text-chalk-charcoal mb-1">
            {label}
          </label>
        )}
        <input
          ref={ref}
          id={inputId}
          className={cn(
            'w-full px-4 py-3 rounded-xl border border-chalk-gray/20',
            'bg-chalk-cream/50 text-chalk-charcoal',
            'placeholder:text-chalk-gray',
            'focus:outline-none focus:ring-2 focus:ring-chalk-sage/50 focus:border-chalk-sage',
            'transition-all duration-200',
            error && 'border-status-overdue-dark focus:ring-status-overdue-dark/50',
            className
          )}
          {...props}
        />
        {error && <p className="mt-1 text-sm text-status-overdue-dark">{error}</p>}
      </div>
    );
  }
);

Input.displayName = 'Input';

export default Input;
