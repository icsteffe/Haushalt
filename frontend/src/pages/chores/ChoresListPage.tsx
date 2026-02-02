import React, { useState } from 'react';
import { Plus, Filter } from 'lucide-react';
import { MainLayout } from '../../layouts/MainLayout';
import { Card } from '../../components/common/Card';
import { Button } from '../../components/common/Button';
import { ChoreCard } from '../../components/chores/ChoreCard';
import { useHousehold } from '../../contexts/HouseholdContext';
import { useAssignments, useCompleteAssignment, useSkipAssignment, useToggleAssignment } from '../../hooks/useAssignments';
import type { AssignmentStatus } from '../../types';
import { cn } from '../../utils/cn';

const statusFilters: { value: AssignmentStatus | 'all'; label: string }[] = [
  { value: 'all', label: 'All' },
  { value: 'pending', label: 'To Do' },
  { value: 'completed', label: 'Completed' },
  { value: 'overdue', label: 'Overdue' },
  { value: 'skipped', label: 'Skipped' },
];

export default function ChoresListPage() {
  const { currentHousehold, isAdmin } = useHousehold();
  const [statusFilter, setStatusFilter] = useState<AssignmentStatus | 'all'>('all');

  const { data: assignments = [], isLoading } = useAssignments(
    statusFilter === 'all' ? undefined : statusFilter
  );

  const completeAssignment = useCompleteAssignment();
  const skipAssignment = useSkipAssignment();
  const toggleAssignment = useToggleAssignment();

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
          <p className="text-chalk-gray">No household selected</p>
        </div>
      </MainLayout>
    );
  }

  return (
    <MainLayout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-display font-bold text-chalk-charcoal">Chores</h1>
          {isAdmin && (
            <Button size="sm">
              <Plus className="w-4 h-4 mr-2" />
              Add Chore
            </Button>
          )}
        </div>

        {/* Filters */}
        <div className="flex items-center gap-2 overflow-x-auto pb-2">
          {statusFilters.map((filter) => (
            <button
              key={filter.value}
              onClick={() => setStatusFilter(filter.value)}
              className={cn(
                'px-4 py-2 rounded-xl text-sm font-medium whitespace-nowrap transition-colors',
                statusFilter === filter.value
                  ? 'bg-chalk-sage text-white'
                  : 'bg-chalk-cream text-chalk-gray hover:bg-chalk-sage/20'
              )}
            >
              {filter.label}
            </button>
          ))}
        </div>

        {/* Chores List */}
        {isLoading ? (
          <div className="text-center py-12">
            <div className="w-8 h-8 border-4 border-chalk-sage border-t-transparent rounded-full animate-spin mx-auto" />
          </div>
        ) : assignments.length === 0 ? (
          <Card className="text-center py-12">
            <p className="text-chalk-gray">No chores found</p>
            {isAdmin && (
              <p className="text-sm text-chalk-gray mt-2">
                Create chores and assign them to household members
              </p>
            )}
          </Card>
        ) : (
          <div className="grid gap-4 md:grid-cols-2">
            {assignments.map((assignment) => (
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
    </MainLayout>
  );
}
