import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { choresApi } from '../api/chores';
import { useHousehold } from '../contexts/HouseholdContext';
import type { ChoreCreate, ChoreUpdate, ChoreType } from '../types';

export function useChores(choreType?: ChoreType) {
  const { currentHousehold } = useHousehold();

  return useQuery({
    queryKey: ['chores', currentHousehold?.id, choreType],
    queryFn: () =>
      currentHousehold ? choresApi.getHouseholdChores(currentHousehold.id, choreType) : [],
    enabled: !!currentHousehold,
  });
}

export function usePrebuiltChores() {
  return useQuery({
    queryKey: ['prebuilt-chores'],
    queryFn: () => choresApi.getPrebuilt(),
  });
}

export function useCreateChore() {
  const queryClient = useQueryClient();
  const { currentHousehold } = useHousehold();

  return useMutation({
    mutationFn: (data: ChoreCreate) =>
      currentHousehold ? choresApi.create(currentHousehold.id, data) : Promise.reject('No household'),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['chores', currentHousehold?.id] });
    },
  });
}

export function useUpdateChore() {
  const queryClient = useQueryClient();
  const { currentHousehold } = useHousehold();

  return useMutation({
    mutationFn: ({ choreId, data }: { choreId: string; data: ChoreUpdate }) =>
      currentHousehold
        ? choresApi.update(currentHousehold.id, choreId, data)
        : Promise.reject('No household'),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['chores', currentHousehold?.id] });
    },
  });
}

export function useDeleteChore() {
  const queryClient = useQueryClient();
  const { currentHousehold } = useHousehold();

  return useMutation({
    mutationFn: (choreId: string) =>
      currentHousehold
        ? choresApi.delete(currentHousehold.id, choreId)
        : Promise.reject('No household'),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['chores', currentHousehold?.id] });
    },
  });
}

export function useImportPrebuiltChores() {
  const queryClient = useQueryClient();
  const { currentHousehold } = useHousehold();

  return useMutation({
    mutationFn: (prebuiltIds: string[]) =>
      currentHousehold
        ? choresApi.importPrebuilt(currentHousehold.id, prebuiltIds)
        : Promise.reject('No household'),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['chores', currentHousehold?.id] });
    },
  });
}
