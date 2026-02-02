import api from './index';
import type {
  Chore,
  ChoreCreate,
  ChoreUpdate,
  PrebuiltChore,
  ChoreType,
  ChoreAssignment,
  ChoreAssignmentCreate,
} from '../types';

export const choresApi = {
  getPrebuilt: async (): Promise<PrebuiltChore[]> => {
    const response = await api.get<PrebuiltChore[]>('/chores/prebuilt');
    return response.data;
  },

  getHouseholdChores: async (
    householdId: string,
    choreType?: ChoreType,
    activeOnly: boolean = true
  ): Promise<Chore[]> => {
    const params = new URLSearchParams();
    if (choreType) params.append('chore_type', choreType);
    params.append('active_only', String(activeOnly));

    const response = await api.get<Chore[]>(
      `/chores/households/${householdId}?${params.toString()}`
    );
    return response.data;
  },

  create: async (householdId: string, data: ChoreCreate): Promise<Chore> => {
    const response = await api.post<Chore>(`/chores/households/${householdId}`, data);
    return response.data;
  },

  importPrebuilt: async (householdId: string, prebuiltIds: string[]): Promise<Chore[]> => {
    const response = await api.post<Chore[]>(
      `/chores/households/${householdId}/import-prebuilt`,
      { prebuilt_ids: prebuiltIds }
    );
    return response.data;
  },

  get: async (householdId: string, choreId: string): Promise<Chore> => {
    const response = await api.get<Chore>(`/chores/households/${householdId}/${choreId}`);
    return response.data;
  },

  update: async (householdId: string, choreId: string, data: ChoreUpdate): Promise<Chore> => {
    const response = await api.patch<Chore>(
      `/chores/households/${householdId}/${choreId}`,
      data
    );
    return response.data;
  },

  delete: async (householdId: string, choreId: string): Promise<void> => {
    await api.delete(`/chores/households/${householdId}/${choreId}`);
  },

  createAssignments: async (
    choreId: string,
    data: ChoreAssignmentCreate
  ): Promise<ChoreAssignment[]> => {
    const response = await api.post<ChoreAssignment[]>(`/chores/${choreId}/assignments`, data);
    return response.data;
  },
};
