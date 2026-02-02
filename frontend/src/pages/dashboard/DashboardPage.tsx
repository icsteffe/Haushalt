import React from 'react';
import { CheckCircle2, Circle, AlertCircle, Clock } from 'lucide-react';
import { MainLayout } from '../../layouts/MainLayout';
import { Card } from '../../components/common/Card';
import { ChoreCard } from '../../components/chores/ChoreCard';
import { useAuth } from '../../contexts/AuthContext';
import { useHousehold } from '../../contexts/HouseholdContext';
import {
  useMyAssignments,
  useDueTodayAssignments,
  useOverdueAssignments,
  useCompletedAssignments,
  useCompleteAssignment,
  useSkipAssignment,
  useToggleAssignment,
} from '../../hooks/useAssignments';
import { useHouseholdStats, useLeaderboard } from '../../hooks/usePoints';
import { Avatar } from '../../components/common/Avatar';
import { cn } from '../../utils/cn';

export default function DashboardPage() {
  const { user } = useAuth();
  const { currentHousehold, currentMembership } = useHousehold();

  const { data: myAssignments = [] } = useMyAssignments();
  const { data: dueToday = [] } = useDueTodayAssignments();
  const { data: overdue = [] } = useOverdueAssignments();
  const { data: completed = [] } = useCompletedAssignments();
  const { data: stats } = useHouseholdStats();
  const { data: leaderboard = [] } = useLeaderboard('weekly');

  const completeAssignment = useCompleteAssignment();
  const skipAssignment = useSkipAssignment();
  const toggleAssignment = useToggleAssignment();

  const pendingAssignments = myAssignments.filter(
    (a) => a.status === 'pending' || a.status === 'overdue'
  );

  const handleComplete = (assignmentId: string) => {
    completeAssignment.mutate({ assignmentId });
  };

  const handleSkip = (assignmentId: string, password: string, reason?: string) => {
    skipAssignment.mutate({ assignmentId, data: { password, reason } });
  };

  const handleToggle = (assignmentId: string) => {
    toggleAssignment.mutate(assignmentId);
  };

  if (!currentHousehold) {
    return (
      <MainLayout>
        <div className="text-center py-12">
          <h2 className="text-xl font-semibold text-chalk-charcoal mb-2">No Household Selected</h2>
          <p className="text-chalk-gray">Create or join a household to get started.</p>
        </div>
      </MainLayout>
    );
  }

  return (
    <MainLayout>
      <div className="space-y-6">
        {/* Welcome */}
        <div>
          <h1 className="text-2xl font-display font-bold text-chalk-charcoal">
            Welcome back, {user?.display_name?.split(' ')[0]}!
          </h1>
          <p className="text-chalk-gray">{currentHousehold.name}</p>
        </div>

        {/* Stats Overview */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <Card className={cn('border-l-4 border-status-completed-dark')}>
            <div className="flex items-center gap-3">
              <CheckCircle2 className="w-8 h-8 text-status-completed-dark" />
              <div>
                <p className="text-2xl font-bold text-chalk-charcoal">{completed.length}</p>
                <p className="text-sm text-chalk-gray">Completed</p>
              </div>
            </div>
          </Card>

          <Card className={cn('border-l-4 border-status-todo-dark')}>
            <div className="flex items-center gap-3">
              <Circle className="w-8 h-8 text-status-todo-dark" />
              <div>
                <p className="text-2xl font-bold text-chalk-charcoal">{pendingAssignments.length}</p>
                <p className="text-sm text-chalk-gray">To Do</p>
              </div>
            </div>
          </Card>

          <Card className={cn('border-l-4 border-status-due-today-dark')}>
            <div className="flex items-center gap-3">
              <Clock className="w-8 h-8 text-status-due-today-dark" />
              <div>
                <p className="text-2xl font-bold text-chalk-charcoal">{dueToday.length}</p>
                <p className="text-sm text-chalk-gray">Due Today</p>
              </div>
            </div>
          </Card>

          <Card className={cn('border-l-4 border-status-overdue-dark')}>
            <div className="flex items-center gap-3">
              <AlertCircle className="w-8 h-8 text-status-overdue-dark" />
              <div>
                <p className="text-2xl font-bold text-chalk-charcoal">{overdue.length}</p>
                <p className="text-sm text-chalk-gray">Overdue</p>
              </div>
            </div>
          </Card>
        </div>

        <div className="grid md:grid-cols-3 gap-6">
          {/* My Chores */}
          <div className="md:col-span-2 space-y-4">
            <h2 className="text-lg font-semibold text-chalk-charcoal">My Chores</h2>

            {pendingAssignments.length === 0 ? (
              <Card className="text-center py-8">
                <CheckCircle2 className="w-12 h-12 text-status-completed-dark mx-auto mb-3" />
                <p className="text-chalk-charcoal font-medium">All caught up!</p>
                <p className="text-sm text-chalk-gray">No pending chores right now</p>
              </Card>
            ) : (
              <div className="space-y-3">
                {pendingAssignments.map((assignment) => (
                  <ChoreCard
                    key={assignment.id}
                    assignment={assignment}
                    onComplete={() => handleComplete(assignment.id)}
                    onSkip={(password, reason) => handleSkip(assignment.id, password, reason)}
                    onToggle={() => handleToggle(assignment.id)}
                  />
                ))}
              </div>
            )}
          </div>

          {/* Leaderboard */}
          <div className="space-y-4">
            <h2 className="text-lg font-semibold text-chalk-charcoal">Weekly Leaderboard</h2>

            <Card>
              {leaderboard.length === 0 ? (
                <p className="text-center text-chalk-gray py-4">No points yet this week</p>
              ) : (
                <div className="space-y-3">
                  {leaderboard.slice(0, 5).map((entry, index) => (
                    <div
                      key={entry.member_id}
                      className={cn(
                        'flex items-center gap-3 p-2 rounded-xl',
                        entry.member_id === currentMembership?.id && 'bg-chalk-sage/10'
                      )}
                    >
                      <span
                        className={cn(
                          'w-6 h-6 rounded-full flex items-center justify-center text-sm font-bold',
                          index === 0 && 'bg-yellow-400 text-yellow-900',
                          index === 1 && 'bg-gray-300 text-gray-700',
                          index === 2 && 'bg-amber-600 text-white',
                          index > 2 && 'bg-chalk-cream text-chalk-gray'
                        )}
                      >
                        {entry.rank}
                      </span>
                      <Avatar src={entry.avatar_url} name={entry.display_name} size="sm" />
                      <span className="flex-1 font-medium text-chalk-charcoal truncate">
                        {entry.display_name}
                      </span>
                      <span className="font-bold text-chalk-sage">{entry.points}</span>
                    </div>
                  ))}
                </div>
              )}
            </Card>

            {/* My Points */}
            {currentMembership && (
              <Card className="bg-chalk-sage/10 border border-chalk-sage/20">
                <div className="text-center">
                  <p className="text-sm text-chalk-gray mb-1">Your Weekly Points</p>
                  <p className="text-3xl font-bold text-chalk-sage">
                    {currentMembership.weekly_points}
                  </p>
                </div>
              </Card>
            )}
          </div>
        </div>
      </div>
    </MainLayout>
  );
}
