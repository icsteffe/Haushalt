import React, { useState } from 'react';
import { Trophy, Medal } from 'lucide-react';
import { MainLayout } from '../../layouts/MainLayout';
import { Card } from '../../components/common/Card';
import { Avatar } from '../../components/common/Avatar';
import { useHousehold } from '../../contexts/HouseholdContext';
import { useLeaderboard } from '../../hooks/usePoints';
import { cn } from '../../utils/cn';

type Period = 'weekly' | 'monthly' | 'all_time';

const periods: { value: Period; label: string }[] = [
  { value: 'weekly', label: 'This Week' },
  { value: 'monthly', label: 'This Month' },
  { value: 'all_time', label: 'All Time' },
];

export default function LeaderboardPage() {
  const { currentHousehold, currentMembership } = useHousehold();
  const [period, setPeriod] = useState<Period>('weekly');
  const { data: leaderboard = [], isLoading } = useLeaderboard(period);

  if (!currentHousehold) {
    return (
      <MainLayout>
        <div className="text-center py-12">
          <p className="text-chalk-gray">No household selected</p>
        </div>
      </MainLayout>
    );
  }

  const topThree = leaderboard.slice(0, 3);
  const rest = leaderboard.slice(3);

  return (
    <MainLayout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex items-center gap-3">
          <Trophy className="w-8 h-8 text-yellow-500" />
          <h1 className="text-2xl font-display font-bold text-chalk-charcoal">Leaderboard</h1>
        </div>

        {/* Period Tabs */}
        <div className="flex items-center gap-2">
          {periods.map((p) => (
            <button
              key={p.value}
              onClick={() => setPeriod(p.value)}
              className={cn(
                'px-4 py-2 rounded-xl text-sm font-medium transition-colors',
                period === p.value
                  ? 'bg-chalk-sage text-white'
                  : 'bg-chalk-cream text-chalk-gray hover:bg-chalk-sage/20'
              )}
            >
              {p.label}
            </button>
          ))}
        </div>

        {isLoading ? (
          <div className="text-center py-12">
            <div className="w-8 h-8 border-4 border-chalk-sage border-t-transparent rounded-full animate-spin mx-auto" />
          </div>
        ) : leaderboard.length === 0 ? (
          <Card className="text-center py-12">
            <Trophy className="w-12 h-12 text-chalk-gray mx-auto mb-3" />
            <p className="text-chalk-charcoal font-medium">No points yet</p>
            <p className="text-sm text-chalk-gray">Complete chores to earn points!</p>
          </Card>
        ) : (
          <>
            {/* Podium */}
            <div className="flex items-end justify-center gap-4 py-8">
              {/* 2nd place */}
              {topThree[1] && (
                <div className="text-center">
                  <div className="relative">
                    <Avatar
                      src={topThree[1].avatar_url}
                      name={topThree[1].display_name}
                      size="lg"
                      className="mx-auto ring-4 ring-gray-300"
                    />
                    <div className="absolute -bottom-2 left-1/2 -translate-x-1/2 w-6 h-6 rounded-full bg-gray-300 flex items-center justify-center text-xs font-bold text-gray-700">
                      2
                    </div>
                  </div>
                  <p className="font-medium text-chalk-charcoal mt-4 truncate max-w-[100px]">
                    {topThree[1].display_name}
                  </p>
                  <p className="text-lg font-bold text-chalk-sage">{topThree[1].points}</p>
                </div>
              )}

              {/* 1st place */}
              {topThree[0] && (
                <div className="text-center -mt-8">
                  <Medal className="w-8 h-8 text-yellow-500 mx-auto mb-2" />
                  <div className="relative">
                    <Avatar
                      src={topThree[0].avatar_url}
                      name={topThree[0].display_name}
                      size="lg"
                      className="mx-auto ring-4 ring-yellow-400 w-20 h-20"
                    />
                    <div className="absolute -bottom-2 left-1/2 -translate-x-1/2 w-7 h-7 rounded-full bg-yellow-400 flex items-center justify-center text-sm font-bold text-yellow-900">
                      1
                    </div>
                  </div>
                  <p className="font-semibold text-chalk-charcoal mt-4 truncate max-w-[120px]">
                    {topThree[0].display_name}
                  </p>
                  <p className="text-xl font-bold text-chalk-sage">{topThree[0].points}</p>
                </div>
              )}

              {/* 3rd place */}
              {topThree[2] && (
                <div className="text-center">
                  <div className="relative">
                    <Avatar
                      src={topThree[2].avatar_url}
                      name={topThree[2].display_name}
                      size="lg"
                      className="mx-auto ring-4 ring-amber-600"
                    />
                    <div className="absolute -bottom-2 left-1/2 -translate-x-1/2 w-6 h-6 rounded-full bg-amber-600 flex items-center justify-center text-xs font-bold text-white">
                      3
                    </div>
                  </div>
                  <p className="font-medium text-chalk-charcoal mt-4 truncate max-w-[100px]">
                    {topThree[2].display_name}
                  </p>
                  <p className="text-lg font-bold text-chalk-sage">{topThree[2].points}</p>
                </div>
              )}
            </div>

            {/* Rest of leaderboard */}
            {rest.length > 0 && (
              <Card>
                <div className="space-y-2">
                  {rest.map((entry) => (
                    <div
                      key={entry.member_id}
                      className={cn(
                        'flex items-center gap-4 p-3 rounded-xl',
                        entry.member_id === currentMembership?.id && 'bg-chalk-sage/10'
                      )}
                    >
                      <span className="w-8 text-center font-bold text-chalk-gray">
                        {entry.rank}
                      </span>
                      <Avatar src={entry.avatar_url} name={entry.display_name} />
                      <span className="flex-1 font-medium text-chalk-charcoal">
                        {entry.display_name}
                      </span>
                      <span className="font-bold text-chalk-sage">{entry.points} pts</span>
                    </div>
                  ))}
                </div>
              </Card>
            )}
          </>
        )}
      </div>
    </MainLayout>
  );
}
