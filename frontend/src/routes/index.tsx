import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { useHousehold } from '../contexts/HouseholdContext';

// Auth pages
import LoginPage from '../pages/auth/LoginPage';
import RegisterPage from '../pages/auth/RegisterPage';

// Onboarding
import OnboardingPage from '../pages/onboarding/OnboardingPage';

// Main pages
import DashboardPage from '../pages/dashboard/DashboardPage';
import ChoresListPage from '../pages/chores/ChoresListPage';
import LeaderboardPage from '../pages/leaderboard/LeaderboardPage';
import MembersPage from '../pages/members/MembersPage';

interface PrivateRouteProps {
  children: React.ReactNode;
}

function PrivateRoute({ children }: PrivateRouteProps) {
  const { isAuthenticated, isLoading } = useAuth();

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-chalk-white">
        <div className="w-8 h-8 border-4 border-chalk-sage border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  return <>{children}</>;
}

function RequireHousehold({ children }: PrivateRouteProps) {
  const { households, currentHousehold } = useHousehold();

  // If user has no households, redirect to onboarding
  if (households.length === 0) {
    return <Navigate to="/onboarding" replace />;
  }

  return <>{children}</>;
}

export default function AppRoutes() {
  const { isAuthenticated } = useAuth();

  return (
    <Routes>
      {/* Public routes */}
      <Route
        path="/login"
        element={isAuthenticated ? <Navigate to="/dashboard" replace /> : <LoginPage />}
      />
      <Route
        path="/register"
        element={isAuthenticated ? <Navigate to="/dashboard" replace /> : <RegisterPage />}
      />

      {/* Onboarding */}
      <Route
        path="/onboarding"
        element={
          <PrivateRoute>
            <OnboardingPage />
          </PrivateRoute>
        }
      />

      {/* Protected routes */}
      <Route
        path="/dashboard"
        element={
          <PrivateRoute>
            <RequireHousehold>
              <DashboardPage />
            </RequireHousehold>
          </PrivateRoute>
        }
      />
      <Route
        path="/chores"
        element={
          <PrivateRoute>
            <RequireHousehold>
              <ChoresListPage />
            </RequireHousehold>
          </PrivateRoute>
        }
      />
      <Route
        path="/leaderboard"
        element={
          <PrivateRoute>
            <RequireHousehold>
              <LeaderboardPage />
            </RequireHousehold>
          </PrivateRoute>
        }
      />
      <Route
        path="/members"
        element={
          <PrivateRoute>
            <RequireHousehold>
              <MembersPage />
            </RequireHousehold>
          </PrivateRoute>
        }
      />

      {/* Default redirect */}
      <Route path="/" element={<Navigate to="/dashboard" replace />} />
      <Route path="*" element={<Navigate to="/dashboard" replace />} />
    </Routes>
  );
}
