import { create } from 'zustand';
import { persist, createJSONStorage } from 'zustand/middleware';
import type { User, Household, HouseholdMember } from '../types';

interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
  setUser: (user: User | null) => void;
  logout: () => void;
}

interface HouseholdState {
  currentHousehold: Household | null;
  currentMembership: HouseholdMember | null;
  households: Household[];
  setCurrentHousehold: (household: Household | null) => void;
  setCurrentMembership: (membership: HouseholdMember | null) => void;
  setHouseholds: (households: Household[]) => void;
  addHousehold: (household: Household) => void;
  removeHousehold: (householdId: string) => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      isAuthenticated: false,
      setUser: (user) => set({ user, isAuthenticated: !!user }),
      logout: () => {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        set({ user: null, isAuthenticated: false });
      },
    }),
    {
      name: 'auth-storage',
      storage: createJSONStorage(() => localStorage),
      partialize: (state) => ({ user: state.user, isAuthenticated: state.isAuthenticated }),
    }
  )
);

export const useHouseholdStore = create<HouseholdState>()(
  persist(
    (set) => ({
      currentHousehold: null,
      currentMembership: null,
      households: [],
      setCurrentHousehold: (household) => set({ currentHousehold: household }),
      setCurrentMembership: (membership) => set({ currentMembership: membership }),
      setHouseholds: (households) => set({ households }),
      addHousehold: (household) =>
        set((state) => ({ households: [...state.households, household] })),
      removeHousehold: (householdId) =>
        set((state) => ({
          households: state.households.filter((h) => h.id !== householdId),
          currentHousehold:
            state.currentHousehold?.id === householdId ? null : state.currentHousehold,
        })),
    }),
    {
      name: 'household-storage',
      storage: createJSONStorage(() => localStorage),
      partialize: (state) => ({
        currentHousehold: state.currentHousehold,
        households: state.households,
      }),
    }
  )
);
