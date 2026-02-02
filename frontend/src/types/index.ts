// User types
export interface User {
  id: string;
  email: string;
  display_name: string;
  avatar_url: string | null;
  auth_provider: AuthProvider;
  is_active: boolean;
  created_at: string;
}

export type AuthProvider = 'email' | 'google' | 'apple';

export interface UserUpdate {
  display_name?: string;
  avatar_url?: string;
}

// Auth types
export interface LoginCredentials {
  email: string;
  password: string;
}

export interface RegisterData {
  email: string;
  password: string;
  display_name: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface AuthResponse {
  user: User;
  tokens: TokenResponse;
}

// Household types
export interface Household {
  id: string;
  name: string;
  invite_code: string;
  settings: Record<string, unknown>;
  created_at: string;
}

export interface HouseholdMember {
  id: string;
  household_id: string;
  user_id: string;
  role: MemberRole;
  total_points: number;
  weekly_points: number;
  monthly_points: number;
  is_active: boolean;
  joined_at: string;
  display_name?: string;
  avatar_url?: string;
}

export type MemberRole = 'admin' | 'member';

export interface HouseholdCreate {
  name: string;
  skip_password: string;
}

export interface HouseholdJoin {
  invite_code: string;
}

// Chore types
export interface Chore {
  id: string;
  household_id: string;
  name: string;
  description: string | null;
  icon: string;
  chore_type: ChoreType;
  points: number;
  duration_days: number | null;
  frequency: ChoreFrequency | null;
  is_prebuilt: boolean;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export type ChoreType = 'irregular' | 'regular';
export type ChoreFrequency = 'daily' | 'weekly' | 'biweekly' | 'monthly';

export interface ChoreCreate {
  name: string;
  description?: string;
  icon?: string;
  chore_type: ChoreType;
  points?: number;
  duration_days?: number;
  frequency?: ChoreFrequency;
}

export interface ChoreUpdate {
  name?: string;
  description?: string;
  icon?: string;
  points?: number;
  duration_days?: number;
  frequency?: ChoreFrequency;
  is_active?: boolean;
}

export interface PrebuiltChore {
  id: string;
  name: string;
  description: string | null;
  icon: string;
  suggested_points: number;
  suggested_frequency: ChoreFrequency | null;
  category: ChoreCategory;
}

export type ChoreCategory = 'cleaning' | 'kitchen' | 'laundry' | 'outdoor' | 'pets' | 'general';

// Assignment types
export interface ChoreAssignment {
  id: string;
  chore_id: string;
  member_id: string;
  start_date: string;
  end_date: string | null;
  rotation_order: number | null;
  is_current: boolean;
  status: AssignmentStatus;
  created_at: string;
  chore_name?: string;
  chore_icon?: string;
  chore_points?: number;
  member_name?: string;
  member_avatar?: string;
}

export type AssignmentStatus = 'pending' | 'completed' | 'skipped' | 'overdue';

export interface ChoreAssignmentCreate {
  member_ids: string[];
  start_date: string;
  end_date?: string;
  rotation?: boolean;
}

export interface ChoreCompletion {
  id: string;
  assignment_id: string;
  member_id: string;
  completed_at: string;
  points_earned: number;
  notes: string | null;
  photo_url: string | null;
}

export interface CompleteRequest {
  notes?: string;
}

export interface SkipRequest {
  password: string;
  reason?: string;
}

// Points types
export interface LeaderboardEntry {
  rank: number;
  member_id: string;
  user_id: string;
  display_name: string;
  avatar_url: string | null;
  points: number;
}

export interface PointsHistoryEntry {
  id: string;
  chore_name: string;
  points_earned: number;
  completed_at: string;
}

export interface HouseholdStats {
  member_count: number;
  chore_count: number;
  weekly_points_total: number;
  completions_this_week: number;
}

// WebSocket types
export interface WSEvent {
  type: WSEventType;
  payload: Record<string, unknown>;
  timestamp: string;
}

export type WSEventType =
  | 'connected'
  | 'disconnected'
  | 'chore:created'
  | 'chore:updated'
  | 'chore:deleted'
  | 'chore:completed'
  | 'chore:skipped'
  | 'chore:assigned'
  | 'chore:overdue'
  | 'points:updated'
  | 'leaderboard:changed'
  | 'member:joined'
  | 'member:left'
  | 'member:online'
  | 'member:offline'
  | 'household:updated'
  | 'household:invite_regenerated';
