import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { adminAPI, publicAPI } from '@/lib/api';

export function usePublicEventsSubheading(enabled: boolean = true) {
  return useQuery({
    queryKey: ['events-subheading'],
    queryFn: async () => {
      const response = await publicAPI.getEventsSubheading();
      if (!response.ok) {
        throw new Error(`Failed to fetch events subheading: ${response.status}`);
      }
      const data = (await response.json()) as { value: string };
      return data.value;
    },
    enabled,
    retry: 1,
    staleTime: 30000,
  });
}

export function useAdminEventsSubheading(enabled: boolean = true) {
  return useQuery({
    queryKey: ['admin-events-subheading'],
    queryFn: async () => {
      const response = await adminAPI.getEventsSubheading();
      if (!response.ok) {
        throw new Error(`Failed to fetch admin events subheading: ${response.status}`);
      }
      const data = (await response.json()) as { value: string };
      return data.value;
    },
    enabled,
    retry: 1,
  });
}

export function useUpdateEventsSubheading() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (value: string) => {
      const response = await adminAPI.updateEventsSubheading(value);
      if (!response.ok) {
        const text = await response.text();
        throw new Error(text || `Update failed: ${response.status}`);
      }
      return (await response.json()) as { value: string };
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['events-subheading'] });
      queryClient.invalidateQueries({ queryKey: ['admin-events-subheading'] });
    },
  });
}

export function usePublicEventsHeading(enabled: boolean = true) {
  return useQuery({
    queryKey: ['events-heading'],
    queryFn: async () => {
      const response = await publicAPI.getEventsHeading();
      if (!response.ok) {
        throw new Error(`Failed to fetch events heading: ${response.status}`);
      }
      const data = (await response.json()) as { value: string };
      return data.value;
    },
    enabled,
    retry: 1,
    staleTime: 30000,
  });
}

export function useAdminEventsHeading(enabled: boolean = true) {
  return useQuery({
    queryKey: ['admin-events-heading'],
    queryFn: async () => {
      const response = await adminAPI.getEventsHeading();
      if (!response.ok) {
        throw new Error(`Failed to fetch admin events heading: ${response.status}`);
      }
      const data = (await response.json()) as { value: string };
      return data.value;
    },
    enabled,
    retry: 1,
  });
}

export function useUpdateEventsHeading() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (value: string) => {
      const response = await adminAPI.updateEventsHeading(value);
      if (!response.ok) {
        const text = await response.text();
        throw new Error(text || `Update failed: ${response.status}`);
      }
      return (await response.json()) as { value: string };
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['events-heading'] });
      queryClient.invalidateQueries({ queryKey: ['admin-events-heading'] });
    },
  });
}
