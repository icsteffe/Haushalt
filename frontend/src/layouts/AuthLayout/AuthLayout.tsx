import React, { ReactNode } from 'react';

interface AuthLayoutProps {
  children: ReactNode;
}

export default function AuthLayout({ children }: AuthLayoutProps) {
  return (
    <div className="min-h-screen bg-chalk-white flex flex-col items-center justify-center p-4">
      {/* Logo */}
      <div className="mb-8 text-center">
        <div className="w-16 h-16 rounded-2xl bg-chalk-sage flex items-center justify-center mx-auto mb-4">
          <span className="text-white font-bold text-2xl">H</span>
        </div>
        <h1 className="font-display font-bold text-3xl text-chalk-charcoal">Haushalt</h1>
        <p className="text-chalk-gray mt-1">Household Chores Made Easy</p>
      </div>

      {/* Content */}
      <div className="w-full max-w-md">{children}</div>
    </div>
  );
}
