import api from './index';
import type {
  ChoreAssignment,
  AssignmentStatus,
  CompleteRequest,
  SkipRequest,
  ChoreCompletion,
} from '../types';

interface CompleteResponse {
  assignment: ChoreAssignment;
  completion: ChoreCompletion;
  points_earned: number;
}

interface ToggleResponse {
  assignment: ChoreAssignment;
  completion: ChoreCompletion | null;
  points_change: number;
}

export const assignmentsApi = {
  getHouseholdAssignments: async (
    householdId: string,
    status?: AssignmentStatus,
    memberId?: string,
    currentOnly: boolean = true
  ): Promise<ChoreAssignment[]> => {
    const params = new URLSearchParams();
    if (status) params.append('status', status);
    if (memberId) params.append('member_id', memberId);
    params.append('current_only', String(currentOnly));

    const response = await api.get<ChoreAssignment[]>(
      `/assignments/households/${householdId}?${params.toString()}`
    );
    return response.data;
  },

  getMyAssignments: async (householdId: string): Promise<ChoreAssignment[]> => {
    const response = await api.get<ChoreAssignment[]>(
      `/assignments/households/${householdId}/my`
    );
    return response.data;
  },

  getDueToday: async (householdId: string): Promise<ChoreAssignment[]> => {
    const response = await api.get<ChoreAssignment[]>(
      `/assignments/households/${householdId}/due-today`
    );
    return response.data;
  },

  getOverdue: async (householdId: string): Promise<ChoreAssignment[]> => {
    const response = await api.get<ChoreAssignment[]>(
      `/assignments/households/${householdId}/overdue`
    );
    return response.data;
  },

  getCompletedThisWeek: async (
    householdId: string,
    memberId?: string
  ): Promise<ChoreAssignment[]> => {
    const params = new URLSearchParams();
    if (memberId) params.append('member_id', memberId);

    const response = await api.get<ChoreAssignment[]>(
      `/assignments/households/${householdId}/completed?${params.toString()}`
    );
    return response.data;
  },

  complete: async (assignmentId: string, data?: CompleteRequest): Promise<CompleteResponse> => {
    const response = await api.post<CompleteResponse>(
      `/assignments/${assignmentId}/complete`,
      data || {}
    );
    return response.data;
  },

  skip: async (assignmentId: string, data: SkipRequest): Promise<ChoreAssignment> => {
    const response = await api.post<ChoreAssignment>(
      `/assignments/${assignmentId}/skip`,
      data
    );
    return response.data;
  },

  toggle: async (assignmentId: string): Promise<ToggleResponse> => {
    const response = await api.post<ToggleResponse>(`/assignments/${assignmentId}/toggle`);
    return response.data;
  },
};
