import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { adminAPI } from '@/lib/api';

export function useAdminMembers(params?: {
  community_role?: string;
  functional_role?: string;
  search?: string;
  sort_by?: string;
  order?: string;
  page?: number;
  page_size?: number;
}) {
  const {
    community_role,
    functional_role,
    search,
    sort_by,
    order,
    page = 1,
    page_size = 50,
  } = params || {};

  return useQuery({
    queryKey: ['admin-members', community_role, functional_role, search, sort_by, order, page, page_size],
    queryFn: async () => {
      const response = await adminAPI.listMembers({
        community_role,
        functional_role,
        search,
        sort_by,
        order,
        page,
        page_size,
      });
      return await response.json();
    },
  });
}

export function useAdminEvents(params?: { status_filter?: string; page?: number; page_size?: number }) {
  const { status_filter, page = 1, page_size = 50 } = params || {};
  return useQuery({
    queryKey: ['admin-events', status_filter, page, page_size],
    queryFn: async () => {
      const response = await adminAPI.listAdminEvents({ status_filter, page, page_size });
      return await response.json();
    },
  });
}

export function useAdminAllRegistrations(params?: {
  event_id?: string;
  member_id?: string;
  attendance_status?: string;
  search?: string;
  sort_by?: string;
  order?: string;
  page?: number;
  page_size?: number;
  enabled?: boolean;
}) {
  const {
    event_id,
    member_id,
    attendance_status,
    search,
    sort_by,
    order,
    page = 1,
    page_size = 50,
    enabled = true,
  } = params || {};

  return useQuery({
    queryKey: ['admin-all-registrations', event_id, member_id, attendance_status, search, sort_by, order, page, page_size],
    queryFn: async () => {
      const response = await adminAPI.listAllRegistrations({
        event_id,
        member_id,
        attendance_status,
        search,
        sort_by,
        order,
        page,
        page_size,
      });
      return await response.json();
    },
    enabled,
  });
}

export function useAdminEventRegistrations(eventId: string, exportCsv?: boolean) {
  return useQuery({
    queryKey: ['admin-event-registrations', eventId, exportCsv],
    queryFn: async () => {
      const response = await adminAPI.getEventRegistrations(eventId, exportCsv);
      return await response.json();
    },
    enabled: !!eventId,
  });
}

export function useAdminRegistrationDetails(registrationId: string | undefined) {
  return useQuery({
    queryKey: ['admin-registration', registrationId],
    queryFn: async () => {
      if (!registrationId) throw new Error('registrationId required');
      const response = await adminAPI.getRegistrationDetails(registrationId);
      return await response.json();
    },
    enabled: !!registrationId,
  });
}

export function useAdminStats() {
  return useQuery({
    queryKey: ['admin-stats'],
    queryFn: async () => {
      const response = await adminAPI.getStats();
      return await response.json();
    },
  });
}

export function useVerifyQRCode() {
  return useMutation({
    mutationFn: async (qrCode: string) => {
      const response = await adminAPI.verifyQRCode(qrCode);
      return await response.json();
    },
  });
}

export function useCheckInRegistration() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (registrationId: string) => {
      const response = await adminAPI.checkInRegistration(registrationId);
      return await response.json();
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['admin-event-registrations'] });
      queryClient.invalidateQueries({ queryKey: ['admin-registration'] });
      queryClient.invalidateQueries({ queryKey: ['admin-all-registrations'] });
    },
  });
}

export function useApproveRegistration() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (registrationId: string) => {
      const response = await adminAPI.approveRegistration(registrationId);
      return await response.json();
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['admin-event-registrations'] });
      queryClient.invalidateQueries({ queryKey: ['admin-all-registrations'] });
      queryClient.invalidateQueries({ queryKey: ['my-registrations'] });
      queryClient.invalidateQueries({ queryKey: ['event'] });
    },
  });
}

export function useAdminMember(memberId: string | undefined) {
  return useQuery({
    queryKey: ['admin-member', memberId],
    queryFn: async () => {
      if (!memberId) throw new Error('memberId required');
      const response = await adminAPI.getMember(memberId);
      return await response.json();
    },
    enabled: !!memberId,
  });
}
