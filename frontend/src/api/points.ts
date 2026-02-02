import api from './index';
import type { LeaderboardEntry, PointsHistoryEntry, HouseholdStats } from '../types';

export const pointsApi = {
  getLeaderboard: async (
    householdId: string,
    period: 'weekly' | 'monthly' | 'all_time' = 'weekly'
  ): Promise<LeaderboardEntry[]> => {
    const response = await api.get<LeaderboardEntry[]>(
      `/points/households/${householdId}/leaderboard?period=${period}`
    );
    return response.data;
  },

  getWeeklyLeaderboard: async (householdId: string): Promise<LeaderboardEntry[]> => {
    const response = await api.get<LeaderboardEntry[]>(
      `/points/households/${householdId}/leaderboard/weekly`
    );
    return response.data;
  },

  getMonthlyLeaderboard: async (householdId: string): Promise<LeaderboardEntry[]> => {
    const response = await api.get<LeaderboardEntry[]>(
      `/points/households/${householdId}/leaderboard/monthly`
    );
    return response.data;
  },

  getAllTimeLeaderboard: async (householdId: string): Promise<LeaderboardEntry[]> => {
    const response = await api.get<LeaderboardEntry[]>(
      `/points/households/${householdId}/leaderboard/all-time`
    );
    return response.data;
  },

  getPointsHistory: async (
    householdId: string,
    memberId: string,
    days: number = 30
  ): Promise<PointsHistoryEntry[]> => {
    const response = await api.get<PointsHistoryEntry[]>(
      `/points/households/${householdId}/members/${memberId}/history?days=${days}`
    );
    return response.data;
  },

  getHouseholdStats: async (householdId: string): Promise<HouseholdStats> => {
    const response = await api.get<HouseholdStats>(
      `/points/households/${householdId}/stats`
    );
    return response.data;
  },
};
