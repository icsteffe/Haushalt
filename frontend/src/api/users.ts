import api from './index';
import type { User, UserUpdate, Household } from '../types';

export const usersApi = {
  getMe: async (): Promise<User> => {
    const response = await api.get<User>('/users/me');
    return response.data;
  },

  updateMe: async (data: UserUpdate): Promise<User> => {
    const response = await api.patch<User>('/users/me', data);
    return response.data;
  },

  deleteMe: async (): Promise<void> => {
    await api.delete('/users/me');
  },

  getMyHouseholds: async (): Promise<{ households: Household[] }> => {
    const response = await api.get<{ households: Household[] }>('/users/me/households');
    return response.data;
  },
};
