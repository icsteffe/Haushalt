import React, { createContext, useContext, useEffect, ReactNode } from 'react';
import { useHouseholdStore } from '../store';
import { usersApi } from '../api/users';
import { householdsApi } from '../api/households';
import { useAuth } from './AuthContext';
import type { Household, HouseholdMember } from '../types';

interface HouseholdContextType {
  currentHousehold: Household | null;
  currentMembership: HouseholdMember | null;
  households: Household[];
  isAdmin: boolean;
  selectHousehold: (household: Household) => Promise<void>;
  refreshHouseholds: () => Promise<void>;
  leaveCurrentHousehold: () => Promise<void>;
}

const HouseholdContext = createContext<HouseholdContextType | undefined>(undefined);

interface HouseholdProviderProps {
  children: ReactNode;
}

export function HouseholdProvider({ children }: HouseholdProviderProps) {
  const { isAuthenticated, user } = useAuth();
  const {
    currentHousehold,
    currentMembership,
    households,
    setCurrentHousehold,
    setCurrentMembership,
    setHouseholds,
    removeHousehold,
  } = useHouseholdStore();

  const isAdmin = currentMembership?.role === 'admin';

  useEffect(() => {
    if (isAuthenticated) {
      refreshHouseholds();
    }
  }, [isAuthenticated]);

  const refreshHouseholds = async () => {
    try {
      const { households: userHouseholds } = await usersApi.getMyHouseholds();
      setHouseholds(userHouseholds);

      // If we have a current household, verify it's still valid
      if (currentHousehold) {
        const stillMember = userHouseholds.find((h) => h.id === currentHousehold.id);
        if (!stillMember) {
          setCurrentHousehold(null);
          setCurrentMembership(null);
        }
      }

      // Auto-select first household if none selected
      if (!currentHousehold && userHouseholds.length > 0) {
        await selectHousehold(userHouseholds[0]);
      }
    } catch (error) {
      console.error('Failed to fetch households:', error);
    }
  };

  const selectHousehold = async (household: Household) => {
    setCurrentHousehold(household);

    // Fetch membership for this household
    if (user) {
      try {
        const members = await householdsApi.getMembers(household.id);
        const myMembership = members.find((m) => m.user_id === user.id);
        setCurrentMembership(myMembership || null);
      } catch (error) {
        console.error('Failed to fetch membership:', error);
        setCurrentMembership(null);
      }
    }
  };

  const leaveCurrentHousehold = async () => {
    if (!currentHousehold) return;

    await householdsApi.leave(currentHousehold.id);
    removeHousehold(currentHousehold.id);

    // Select another household or null
    const remaining = households.filter((h) => h.id !== currentHousehold.id);
    if (remaining.length > 0) {
      await selectHousehold(remaining[0]);
    } else {
      setCurrentHousehold(null);
      setCurrentMembership(null);
    }
  };

  return (
    <HouseholdContext.Provider
      value={{
        currentHousehold,
        currentMembership,
        households,
        isAdmin,
        selectHousehold,
        refreshHouseholds,
        leaveCurrentHousehold,
      }}
    >
      {children}
    </HouseholdContext.Provider>
  );
}

export function useHousehold() {
  const context = useContext(HouseholdContext);
  if (context === undefined) {
    throw new Error('useHousehold must be used within a HouseholdProvider');
  }
  return context;
}
