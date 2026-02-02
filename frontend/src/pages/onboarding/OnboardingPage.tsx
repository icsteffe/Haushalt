import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Home, Users } from 'lucide-react';
import { AuthLayout } from '../../layouts/AuthLayout';
import { Card } from '../../components/common/Card';
import { Button } from '../../components/common/Button';
import { Input } from '../../components/common/Input';
import { useHousehold } from '../../contexts/HouseholdContext';
import { householdsApi } from '../../api/households';
import { cn } from '../../utils/cn';

type Mode = 'select' | 'create' | 'join';

export default function OnboardingPage() {
  const navigate = useNavigate();
  const { refreshHouseholds } = useHousehold();
  const [mode, setMode] = useState<Mode>('select');

  // Create household state
  const [householdName, setHouseholdName] = useState('');
  const [skipPassword, setSkipPassword] = useState('');

  // Join household state
  const [inviteCode, setInviteCode] = useState('');

  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleCreateHousehold = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setIsLoading(true);

    try {
      await householdsApi.create({
        name: householdName,
        skip_password: skipPassword,
      });
      await refreshHouseholds();
      navigate('/dashboard');
    } catch (err: unknown) {
      const axiosError = err as { response?: { data?: { detail?: string } } };
      setError(axiosError.response?.data?.detail || 'Failed to create household');
    } finally {
      setIsLoading(false);
    }
  };

  const handleJoinHousehold = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setIsLoading(true);

    try {
      await householdsApi.join({ invite_code: inviteCode.toUpperCase() });
      await refreshHouseholds();
      navigate('/dashboard');
    } catch (err: unknown) {
      const axiosError = err as { response?: { data?: { detail?: string } } };
      setError(axiosError.response?.data?.detail || 'Invalid invite code');
    } finally {
      setIsLoading(false);
    }
  };

  if (mode === 'select') {
    return (
      <AuthLayout>
        <Card variant="elevated" className="p-6">
          <h2 className="text-2xl font-display font-bold text-center mb-2">Get Started</h2>
          <p className="text-chalk-gray text-center mb-6">
            Create a new household or join an existing one
          </p>

          <div className="space-y-4">
            <button
              onClick={() => setMode('create')}
              className={cn(
                'w-full p-4 rounded-xl border-2 border-chalk-gray/20',
                'hover:border-chalk-sage hover:bg-chalk-sage/5',
                'transition-all flex items-center gap-4'
              )}
            >
              <div className="w-12 h-12 rounded-xl bg-chalk-sage/10 flex items-center justify-center">
                <Home className="w-6 h-6 text-chalk-sage" />
              </div>
              <div className="text-left">
                <h3 className="font-semibold text-chalk-charcoal">Create Household</h3>
                <p className="text-sm text-chalk-gray">Start a new household and invite family</p>
              </div>
            </button>

            <button
              onClick={() => setMode('join')}
              className={cn(
                'w-full p-4 rounded-xl border-2 border-chalk-gray/20',
                'hover:border-chalk-teal hover:bg-chalk-teal/5',
                'transition-all flex items-center gap-4'
              )}
            >
              <div className="w-12 h-12 rounded-xl bg-chalk-teal/10 flex items-center justify-center">
                <Users className="w-6 h-6 text-chalk-teal" />
              </div>
              <div className="text-left">
                <h3 className="font-semibold text-chalk-charcoal">Join Household</h3>
                <p className="text-sm text-chalk-gray">Join with an invite code</p>
              </div>
            </button>
          </div>
        </Card>
      </AuthLayout>
    );
  }

  if (mode === 'create') {
    return (
      <AuthLayout>
        <Card variant="elevated" className="p-6">
          <h2 className="text-2xl font-display font-bold text-center mb-6">Create Household</h2>

          <form onSubmit={handleCreateHousehold} className="space-y-4">
            {error && (
              <div className="p-3 rounded-xl bg-status-overdue/50 text-status-overdue-dark text-sm">
                {error}
              </div>
            )}

            <Input
              label="Household Name"
              value={householdName}
              onChange={(e) => setHouseholdName(e.target.value)}
              placeholder="e.g., Smith Family"
              required
            />

            <div>
              <Input
                type="password"
                label="Skip Password"
                value={skipPassword}
                onChange={(e) => setSkipPassword(e.target.value)}
                placeholder="Password to skip chores"
                required
              />
              <p className="text-xs text-chalk-gray mt-1">
                Members need this password to skip a chore
              </p>
            </div>

            <div className="flex gap-3 pt-2">
              <Button type="button" variant="ghost" onClick={() => setMode('select')} className="flex-1">
                Back
              </Button>
              <Button type="submit" isLoading={isLoading} className="flex-1">
                Create
              </Button>
            </div>
          </form>
        </Card>
      </AuthLayout>
    );
  }

  return (
    <AuthLayout>
      <Card variant="elevated" className="p-6">
        <h2 className="text-2xl font-display font-bold text-center mb-6">Join Household</h2>

        <form onSubmit={handleJoinHousehold} className="space-y-4">
          {error && (
            <div className="p-3 rounded-xl bg-status-overdue/50 text-status-overdue-dark text-sm">
              {error}
            </div>
          )}

          <div>
            <Input
              label="Invite Code"
              value={inviteCode}
              onChange={(e) => setInviteCode(e.target.value.toUpperCase())}
              placeholder="Enter 8-character code"
              maxLength={8}
              required
              className="uppercase tracking-widest text-center text-lg"
            />
            <p className="text-xs text-chalk-gray mt-1">
              Ask your household admin for the invite code
            </p>
          </div>

          <div className="flex gap-3 pt-2">
            <Button type="button" variant="ghost" onClick={() => setMode('select')} className="flex-1">
              Back
            </Button>
            <Button type="submit" isLoading={isLoading} className="flex-1">
              Join
            </Button>
          </div>
        </form>
      </Card>
    </AuthLayout>
  );
}
