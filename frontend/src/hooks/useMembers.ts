import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { householdsApi } from '../api/households';
import { useHousehold } from '../contexts/HouseholdContext';
import type { MemberRole } from '../types';

export function useMembers() {
  const { currentHousehold } = useHousehold();

  return useQuery({
    queryKey: ['members', currentHousehold?.id],
    queryFn: () =>
      currentHousehold ? householdsApi.getMembers(currentHousehold.id) : [],
    enabled: !!currentHousehold,
  });
}

export function useUpdateMemberRole() {
  const queryClient = useQueryClient();
  const { currentHousehold } = useHousehold();

  return useMutation({
    mutationFn: ({ memberId, role }: { memberId: string; role: MemberRole }) =>
      currentHousehold
        ? householdsApi.updateMemberRole(currentHousehold.id, memberId, role)
        : Promise.reject('No household'),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['members', currentHousehold?.id] });
    },
  });
}

export function useRemoveMember() {
  const queryClient = useQueryClient();
  const { currentHousehold } = useHousehold();

  return useMutation({
    mutationFn: (memberId: string) =>
      currentHousehold
        ? householdsApi.removeMember(currentHousehold.id, memberId)
        : Promise.reject('No household'),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['members', currentHousehold?.id] });
    },
  });
}

export function useRegenerateInviteCode() {
  const queryClient = useQueryClient();
  const { currentHousehold } = useHousehold();

  return useMutation({
    mutationFn: () =>
      currentHousehold
        ? householdsApi.regenerateInviteCode(currentHousehold.id)
        : Promise.reject('No household'),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['household', currentHousehold?.id] });
    },
  });
}
