import { useQuery } from '@tanstack/react-query';
import { pointsApi } from '../api/points';
import { useHousehold } from '../contexts/HouseholdContext';

export function useLeaderboard(period: 'weekly' | 'monthly' | 'all_time' = 'weekly') {
  const { currentHousehold } = useHousehold();

  return useQuery({
    queryKey: ['leaderboard', currentHousehold?.id, period],
    queryFn: () =>
      currentHousehold ? pointsApi.getLeaderboard(currentHousehold.id, period) : [],
    enabled: !!currentHousehold,
  });
}

export function useHouseholdStats() {
  const { currentHousehold } = useHousehold();

  return useQuery({
    queryKey: ['stats', currentHousehold?.id],
    queryFn: () =>
      currentHousehold
        ? pointsApi.getHouseholdStats(currentHousehold.id)
        : { member_count: 0, chore_count: 0, weekly_points_total: 0, completions_this_week: 0 },
    enabled: !!currentHousehold,
  });
}

export function usePointsHistory(memberId: string, days: number = 30) {
  const { currentHousehold } = useHousehold();

  return useQuery({
    queryKey: ['points-history', currentHousehold?.id, memberId, days],
    queryFn: () =>
      currentHousehold ? pointsApi.getPointsHistory(currentHousehold.id, memberId, days) : [],
    enabled: !!currentHousehold && !!memberId,
  });
}
