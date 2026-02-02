import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { assignmentsApi } from '../api/assignments';
import { choresApi } from '../api/chores';
import { useHousehold } from '../contexts/HouseholdContext';
import type { AssignmentStatus, CompleteRequest, SkipRequest, ChoreAssignmentCreate } from '../types';

export function useAssignments(status?: AssignmentStatus) {
  const { currentHousehold } = useHousehold();

  return useQuery({
    queryKey: ['assignments', currentHousehold?.id, status],
    queryFn: () =>
      currentHousehold
        ? assignmentsApi.getHouseholdAssignments(currentHousehold.id, status)
        : [],
    enabled: !!currentHousehold,
  });
}

export function useMyAssignments() {
  const { currentHousehold } = useHousehold();

  return useQuery({
    queryKey: ['my-assignments', currentHousehold?.id],
    queryFn: () =>
      currentHousehold ? assignmentsApi.getMyAssignments(currentHousehold.id) : [],
    enabled: !!currentHousehold,
  });
}

export function useDueTodayAssignments() {
  const { currentHousehold } = useHousehold();

  return useQuery({
    queryKey: ['due-today-assignments', currentHousehold?.id],
    queryFn: () =>
      currentHousehold ? assignmentsApi.getDueToday(currentHousehold.id) : [],
    enabled: !!currentHousehold,
  });
}

export function useOverdueAssignments() {
  const { currentHousehold } = useHousehold();

  return useQuery({
    queryKey: ['overdue-assignments', currentHousehold?.id],
    queryFn: () =>
      currentHousehold ? assignmentsApi.getOverdue(currentHousehold.id) : [],
    enabled: !!currentHousehold,
  });
}

export function useCompletedAssignments() {
  const { currentHousehold } = useHousehold();

  return useQuery({
    queryKey: ['completed-assignments', currentHousehold?.id],
    queryFn: () =>
      currentHousehold ? assignmentsApi.getCompletedThisWeek(currentHousehold.id) : [],
    enabled: !!currentHousehold,
  });
}

export function useCreateAssignments() {
  const queryClient = useQueryClient();
  const { currentHousehold } = useHousehold();

  return useMutation({
    mutationFn: ({ choreId, data }: { choreId: string; data: ChoreAssignmentCreate }) =>
      choresApi.createAssignments(choreId, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['assignments', currentHousehold?.id] });
      queryClient.invalidateQueries({ queryKey: ['my-assignments', currentHousehold?.id] });
    },
  });
}

export function useCompleteAssignment() {
  const queryClient = useQueryClient();
  const { currentHousehold } = useHousehold();

  return useMutation({
    mutationFn: ({ assignmentId, data }: { assignmentId: string; data?: CompleteRequest }) =>
      assignmentsApi.complete(assignmentId, data),
    onSuccess: () => {
      // Invalidate all assignment-related queries
      queryClient.invalidateQueries({ queryKey: ['assignments', currentHousehold?.id] });
      queryClient.invalidateQueries({ queryKey: ['my-assignments', currentHousehold?.id] });
      queryClient.invalidateQueries({ queryKey: ['due-today-assignments', currentHousehold?.id] });
      queryClient.invalidateQueries({ queryKey: ['overdue-assignments', currentHousehold?.id] });
      queryClient.invalidateQueries({ queryKey: ['completed-assignments', currentHousehold?.id] });
      queryClient.invalidateQueries({ queryKey: ['leaderboard', currentHousehold?.id] });
      queryClient.invalidateQueries({ queryKey: ['stats', currentHousehold?.id] });
    },
  });
}

export function useSkipAssignment() {
  const queryClient = useQueryClient();
  const { currentHousehold } = useHousehold();

  return useMutation({
    mutationFn: ({ assignmentId, data }: { assignmentId: string; data: SkipRequest }) =>
      assignmentsApi.skip(assignmentId, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['assignments', currentHousehold?.id] });
      queryClient.invalidateQueries({ queryKey: ['my-assignments', currentHousehold?.id] });
      queryClient.invalidateQueries({ queryKey: ['due-today-assignments', currentHousehold?.id] });
      queryClient.invalidateQueries({ queryKey: ['overdue-assignments', currentHousehold?.id] });
    },
  });
}

export function useToggleAssignment() {
  const queryClient = useQueryClient();
  const { currentHousehold } = useHousehold();

  return useMutation({
    mutationFn: (assignmentId: string) => assignmentsApi.toggle(assignmentId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['assignments', currentHousehold?.id] });
      queryClient.invalidateQueries({ queryKey: ['my-assignments', currentHousehold?.id] });
      queryClient.invalidateQueries({ queryKey: ['completed-assignments', currentHousehold?.id] });
      queryClient.invalidateQueries({ queryKey: ['leaderboard', currentHousehold?.id] });
      queryClient.invalidateQueries({ queryKey: ['stats', currentHousehold?.id] });
    },
  });
}
