import api from './index';
import type {
  Household,
  HouseholdMember,
  HouseholdCreate,
  HouseholdJoin,
  MemberRole,
} from '../types';

interface CreateHouseholdResponse {
  household: Household;
  membership: HouseholdMember;
}

export const householdsApi = {
  create: async (data: HouseholdCreate): Promise<CreateHouseholdResponse> => {
    const response = await api.post<CreateHouseholdResponse>('/households', data);
    return response.data;
  },

  join: async (data: HouseholdJoin): Promise<HouseholdMember> => {
    const response = await api.post<HouseholdMember>('/households/join', data);
    return response.data;
  },

  get: async (householdId: string): Promise<Household> => {
    const response = await api.get<Household>(`/households/${householdId}`);
    return response.data;
  },

  update: async (householdId: string, data: Partial<Household>): Promise<Household> => {
    const response = await api.patch<Household>(`/households/${householdId}`, data);
    return response.data;
  },

  delete: async (householdId: string): Promise<void> => {
    await api.delete(`/households/${householdId}`);
  },

  leave: async (householdId: string): Promise<void> => {
    await api.post(`/households/${householdId}/leave`);
  },

  getMembers: async (householdId: string): Promise<HouseholdMember[]> => {
    const response = await api.get<HouseholdMember[]>(`/households/${householdId}/members`);
    return response.data;
  },

  updateMemberRole: async (
    householdId: string,
    memberId: string,
    role: MemberRole
  ): Promise<HouseholdMember> => {
    const response = await api.patch<HouseholdMember>(
      `/households/${householdId}/members/${memberId}`,
      { role }
    );
    return response.data;
  },

  removeMember: async (householdId: string, memberId: string): Promise<void> => {
    await api.delete(`/households/${householdId}/members/${memberId}`);
  },

  regenerateInviteCode: async (householdId: string): Promise<{ invite_code: string }> => {
    const response = await api.post<{ invite_code: string }>(
      `/households/${householdId}/regenerate-invite`
    );
    return response.data;
  },

  updateSkipPassword: async (
    householdId: string,
    currentPassword: string,
    newPassword: string
  ): Promise<void> => {
    await api.patch(`/households/${householdId}/skip-password`, {
      current_password: currentPassword,
      new_password: newPassword,
    });
  },
};
