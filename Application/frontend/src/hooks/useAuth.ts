import { useState, useEffect } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { setAuthToken, removeAuthToken } from '@/lib/queryClient';
import { authAPI } from '@/lib/api';

interface User {
  id: string;
  email: string;
  full_name: string;
  linkedin_url: string;
  community_role: string;
  phone?: string;
  about_yourself?: string;
  building_description?: string;
  experiences_interests_skills?: string;
  startup_support_needs?: string;
  // Optional fields for backward compatibility
  functional_role?: string;
  company_name?: string;
  designation?: string;
  about_company?: string;
  is_admin: boolean;
  profile_slug: string;
  profile_photo_url?: string;
}

interface LoginCredentials {
  email: string;
  password: string;
}

interface RegisterData {
  email: string;
  password: string;
  full_name: string;
  phone: string;
  linkedin_url: string;
  community_role: string;
  about_yourself: string;
  building_description: string;
  startup_support_needs: string;
  experiences_interests_skills: string;
  terms_accepted: boolean;
  // Optional fields for backward compatibility
  functional_role?: string;
  company_name?: string;
  designation?: string;
  about_company?: string;
}

export function useAuth() {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const queryClient = useQueryClient();

  // Check for stored token on mount
  useEffect(() => {
    const token = localStorage.getItem('auth_token');
    if (token) {
      // Verify token by fetching current user
      fetchCurrentUser();
    } else {
      setIsLoading(false);
    }
  }, []);

  const fetchCurrentUser = async () => {
    try {
      const response = await authAPI.getCurrentUser();
      const userData = await response.json();
      setUser(userData);
    } catch (error) {
      // Token invalid, remove it
      removeAuthToken();
      setUser(null);
    } finally {
      setIsLoading(false);
    }
  };

  const loginMutation = useMutation({
    mutationFn: async (credentials: LoginCredentials) => {
      const response = await authAPI.login(credentials);
      const data = await response.json();
      return data;
    },
    onSuccess: (data) => {
      setAuthToken(data.access_token);
      // Fetch user data after successful login
      fetchCurrentUser();
    },
    onError: (error) => {
      // Login failed - error is handled by the UI
    },
  });

  const registerMutation = useMutation({
    mutationFn: async (userData: RegisterData) => {
      const response = await authAPI.register(userData);
      const data = await response.json();
      return data;
    },
    onSuccess: (data) => {
      setAuthToken(data.access_token);
      // Fetch user data after successful registration
      fetchCurrentUser();
    },
    onError: (error) => {
      // Registration failed - error is handled by the UI
    },
  });

  const logout = () => {
    removeAuthToken();
    setUser(null);
    queryClient.clear();
  };

  const refreshUser = async () => {
    await fetchCurrentUser();
  };

  const login = (credentials: LoginCredentials) => {
    return loginMutation.mutateAsync(credentials);
  };

  const register = (userData: RegisterData) => {
    return registerMutation.mutateAsync(userData);
  };

  return {
    user,
    isLoading,
    isAuthenticated: !!user,
    login,
    register,
    logout,
    refreshUser,
    isLoginLoading: loginMutation.isPending,
    isRegisterLoading: registerMutation.isPending,
    loginError: loginMutation.error,
    registerError: registerMutation.error,
  };
}


