import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { eventsAPI, registrationsAPI } from '@/lib/api';

export interface Event {
  id: string;
  title: string;
  description?: string;
  event_date: string;
  location?: string;
  featured_image_url?: string;
  is_featured?: boolean;
  category?: string;
  theme?: string;
  status: string;
  calculated_state?: string;
  created_by: string;
  created_at: string;
  updated_at: string;
  images: Array<{
    id: string;
    image_url: string;
    caption?: string;
    display_order: number;
  }>;
  registration_count?: number;
  external_registration_url?: string;
}

export interface EventListResponse {
  items: Event[];
  total: number;
  page: number;
  page_size: number;
}

export function useEvents(params?: {
  status_filter?: string;
  page?: number;
  page_size?: number;
  enabled?: boolean;
}) {
  const {
    status_filter,
    page = 1,
    page_size = 20,
    enabled = true
  } = params || {};

  return useQuery({
    queryKey: ['events', status_filter, page, page_size],
    queryFn: async () => {
      try {
        const response = await eventsAPI.listEvents({
          status_filter,
          page,
          page_size,
        });
        if (!response.ok) {
          throw new Error(`Failed to fetch events: ${response.status}`);
        }
        const data = await response.json();
        return data;
      } catch (error) {
        console.error('Error fetching events:', error);
        throw error;
      }
    },
    enabled,
    retry: 1,
    staleTime: 30000, // Cache for 30 seconds
  });
}

export function useEvent(eventId: string, enabled: boolean = true) {
  return useQuery({
    queryKey: ['event', eventId],
    queryFn: async () => {
      const response = await eventsAPI.getEvent(eventId);
      return await response.json();
    },
    enabled: enabled && !!eventId,
  });
}

export function useFICEvent(enabled: boolean = true) {
  return useQuery({
    queryKey: ['fic-event'],
    queryFn: async () => {
      const response = await eventsAPI.getFICEvent();
      if (!response.ok) {
        throw new Error(`Failed to fetch FIC event: ${response.status}`);
      }
      return await response.json();
    },
    enabled,
    retry: 1,
    staleTime: 30000,
  });
}

export function useCreateEvent() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (eventData: any) => {
      const response = await eventsAPI.createEvent(eventData);
      return await response.json();
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['events'] });
    },
  });
}

export function useUpdateEvent() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({ eventId, eventData }: { eventId: string; eventData: any }) => {
      const response = await eventsAPI.updateEvent(eventId, eventData);
      return await response.json();
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['events'] });
      queryClient.invalidateQueries({ queryKey: ['event'] });
    },
  });
}

export function useDeleteEvent() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (eventId: string) => {
      await eventsAPI.deleteEvent(eventId);
      return eventId;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['events'] });
    },
  });
}

export function useUploadEventImage() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({ eventId, file }: { eventId: string; file: File }) => {
      const formData = new FormData();
      formData.append('file', file);
      const response = await eventsAPI.uploadEventImage(eventId, formData);
      return await response.json();
    },
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ['events'] });
      queryClient.invalidateQueries({ queryKey: ['event', variables.eventId] });
      queryClient.invalidateQueries({ queryKey: ['events-gallery'] });
    },
  });
}

export function useUpdateEventImage() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({
      eventId,
      imageId,
      body,
    }: {
      eventId: string;
      imageId: string;
      body: { caption?: string; display_order?: number };
    }) => {
      const response = await eventsAPI.updateEventImage(eventId, imageId, body);
      return await response.json();
    },
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ['events'] });
      queryClient.invalidateQueries({ queryKey: ['event', variables.eventId] });
      queryClient.invalidateQueries({ queryKey: ['events-gallery'] });
    },
  });
}

export function useDeleteEventImage() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({ eventId, imageId }: { eventId: string; imageId: string }) => {
      await eventsAPI.deleteEventImage(eventId, imageId);
    },
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ['events'] });
      queryClient.invalidateQueries({ queryKey: ['event', variables.eventId] });
      queryClient.invalidateQueries({ queryKey: ['events-gallery'] });
    },
  });
}

export function useRegisterForEvent() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({ eventId, metadata }: { eventId: string; metadata?: any }) => {
      const response = await eventsAPI.registerForEvent(eventId, metadata);
      if (!response.ok) {
        const errorText = await response.text();
        throw new Error(errorText || `Registration failed: ${response.status}`);
      }
      return await response.json();
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['event'] });
      queryClient.invalidateQueries({ queryKey: ['my-registrations'] });
      queryClient.invalidateQueries({ queryKey: ['events'] });
    },
    onError: (error: Error) => {
      console.error('Registration error:', error);
    },
  });
}

export function useUnregisterForEvent() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (registrationId: string) => {
      const response = await registrationsAPI.unregister(registrationId);
      if (!response.ok) {
        const errorText = await response.text();
        throw new Error(errorText || `Unregistration failed: ${response.status}`);
      }
      return await response.json();
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['event'] });
      queryClient.invalidateQueries({ queryKey: ['my-registrations'] });
      queryClient.invalidateQueries({ queryKey: ['events'] });
    },
    onError: (error: Error) => {
      console.error('Unregistration error:', error);
    },
  });
}
