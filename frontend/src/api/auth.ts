import api from './index';
import type { AuthResponse, LoginCredentials, RegisterData } from '../types';

export const authApi = {
  register: async (data: RegisterData): Promise<AuthResponse> => {
    const response = await api.post<AuthResponse>('/auth/register', {
      ...data,
      auth_provider: 'email',
    });
    return response.data;
  },

  login: async (credentials: LoginCredentials): Promise<AuthResponse> => {
    const response = await api.post<AuthResponse>('/auth/login', credentials);
    return response.data;
  },

  oauthLogin: async (
    provider: 'google' | 'apple',
    oauthId: string,
    email: string,
    displayName: string,
    avatarUrl?: string
  ): Promise<AuthResponse> => {
    const response = await api.post<AuthResponse>('/auth/oauth', {
      provider,
      oauth_id: oauthId,
      email,
      display_name: displayName,
      avatar_url: avatarUrl,
    });
    return response.data;
  },

  refreshTokens: async (refreshToken: string) => {
    const response = await api.post('/auth/refresh', {
      refresh_token: refreshToken,
    });
    return response.data;
  },
};
