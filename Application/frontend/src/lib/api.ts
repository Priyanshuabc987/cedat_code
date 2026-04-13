import { apiRequest } from './queryClient';

// Auth API
export const authAPI = {
  login: (credentials: { email: string; password: string }) =>
    apiRequest('POST', '/api/auth/login', credentials, false),

  register: (userData: any) =>
    apiRequest('POST', '/api/auth/register', userData, false),

  getCurrentUser: () =>
    apiRequest('GET', '/api/auth/me', undefined, true),
};

// Events API
export const eventsAPI = {
  listEvents: (params?: { status_filter?: string; page?: number; page_size?: number }) => {
    const searchParams = new URLSearchParams();
    if (params?.status_filter) searchParams.set('status_filter', params.status_filter);
    if (params?.page) searchParams.set('page', params.page.toString());
    if (params?.page_size) searchParams.set('page_size', params.page_size.toString());

    const query = searchParams.toString() ? `?${searchParams.toString()}` : '';
    // Use proxy path for Vite dev server
    const apiPath = `/api/events${query}`;
    return apiRequest('GET', apiPath, undefined, false);
  },

  getEvent: (eventId: string) =>
    apiRequest('GET', `/api/events/${eventId}`, undefined, false),

  // Single FIC event (category = FIC)
  getFICEvent: () =>
    apiRequest('GET', '/api/events/fic-event', undefined, false),

  createEvent: (eventData: any) =>
    apiRequest('POST', '/api/events', eventData, true),

  updateEvent: (eventId: string, eventData: any) =>
    apiRequest('PUT', `/api/events/${eventId}`, eventData, true),

  deleteEvent: (eventId: string) =>
    apiRequest('DELETE', `/api/events/${eventId}`, undefined, true),

  uploadEventImage: (eventId: string, formData: FormData) =>
    apiRequest('POST', `/api/events/${eventId}/images`, formData, true),

  updateEventImage: (eventId: string, imageId: string, body: { caption?: string; display_order?: number }) =>
    apiRequest('PATCH', `/api/events/${eventId}/images/${imageId}`, body, true),

  deleteEventImage: (eventId: string, imageId: string) =>
    apiRequest('DELETE', `/api/events/${eventId}/images/${imageId}`, undefined, true),

  registerForEvent: (eventId: string, metadata?: any) =>
    apiRequest('POST', `/api/events/${eventId}/register`, metadata ?? {}, true),
};

// Members API
export const membersAPI = {
  getProfile: () =>
    apiRequest('GET', '/api/members/me', undefined, true),

  updateProfile: (profileData: any) =>
    apiRequest('PUT', '/api/members/me', profileData, true),

  getMyEvents: () =>
    apiRequest('GET', '/api/members/me/events', undefined, true),

  uploadProfilePhoto: (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    return apiRequest('POST', '/api/members/me/photo', formData, true);
  },

  deleteProfilePhoto: () =>
    apiRequest('DELETE', '/api/members/me/photo', undefined, true),
};

// Registrations API
export const registrationsAPI = {
  getMyRegistrations: () =>
    apiRequest('GET', '/api/registrations/me', undefined, true),

  downloadQRCode: (registrationId: string) =>
    apiRequest('GET', `/api/registrations/${registrationId}/qr`, undefined, true),

  regenerateQR: (registrationId: string) =>
    apiRequest('POST', `/api/registrations/${registrationId}/regenerate-qr`, {}, true),

  unregister: (registrationId: string) =>
    apiRequest('DELETE', `/api/registrations/${registrationId}`, undefined, true),
};

// Admin API
export const adminAPI = {
  // Members management
  listMembers: (params?: { community_role?: string; functional_role?: string; search?: string; sort_by?: string; order?: string; page?: number; page_size?: number; export_csv?: boolean }) => {
    const searchParams = new URLSearchParams();
    if (params?.community_role) searchParams.set('community_role', params.community_role);
    if (params?.functional_role) searchParams.set('functional_role', params.functional_role);
    if (params?.search) searchParams.set('search', params.search);
    if (params?.sort_by) searchParams.set('sort_by', params.sort_by);
    if (params?.order) searchParams.set('order', params.order);
    if (params?.page) searchParams.set('page', params.page.toString());
    if (params?.page_size) searchParams.set('page_size', params.page_size.toString());
    if (params?.export_csv) searchParams.set('export_csv', 'true');

    const query = searchParams.toString() ? `?${searchParams.toString()}` : '';
    return apiRequest('GET', `/api/admin/members${query}`, undefined, true);
  },

  // Admin events list (for dropdowns, etc.)
  listAdminEvents: (params?: { status_filter?: string; page?: number; page_size?: number }) => {
    const searchParams = new URLSearchParams();
    if (params?.status_filter) searchParams.set('status_filter', params.status_filter);
    if (params?.page) searchParams.set('page', params.page.toString());
    if (params?.page_size) searchParams.set('page_size', params.page_size.toString());
    const query = searchParams.toString() ? `?${searchParams.toString()}` : '';
    return apiRequest('GET', `/api/admin/events${query}`, undefined, true);
  },

  getMember: (memberId: string) =>
    apiRequest('GET', `/api/admin/members/${memberId}`, undefined, true),

  approveRegistration: (registrationId: string) =>
    apiRequest('POST', `/api/admin/registrations/${registrationId}/approve`, {}, true),

  // All registrations across events
  listAllRegistrations: (params?: { event_id?: string; member_id?: string; attendance_status?: string; search?: string; sort_by?: string; order?: string; page?: number; page_size?: number; export_csv?: boolean }) => {
    const searchParams = new URLSearchParams();
    if (params?.event_id) searchParams.set('event_id', params.event_id);
    if (params?.member_id) searchParams.set('member_id', params.member_id);
    if (params?.attendance_status) searchParams.set('attendance_status', params.attendance_status);
    if (params?.search) searchParams.set('search', params.search);
    if (params?.sort_by) searchParams.set('sort_by', params.sort_by);
    if (params?.order) searchParams.set('order', params.order);
    if (params?.page) searchParams.set('page', params.page.toString());
    if (params?.page_size) searchParams.set('page_size', params.page_size.toString());
    if (params?.export_csv) searchParams.set('export_csv', 'true');
    const query = searchParams.toString() ? `?${searchParams.toString()}` : '';
    return apiRequest('GET', `/api/admin/registrations${query}`, undefined, true);
  },

  // Events management
  getEventRegistrations: (eventId: string, exportCsv?: boolean) => {
    const query = exportCsv ? '?export_csv=true' : '';
    return apiRequest('GET', `/api/admin/events/${eventId}/registrations${query}`, undefined, true);
  },

  // Registration management
  getRegistrationDetails: (registrationId: string) =>
    apiRequest('GET', `/api/admin/registrations/${registrationId}`, undefined, true),

  checkInRegistration: (registrationId: string) =>
    apiRequest('POST', `/api/admin/registrations/${registrationId}/checkin`, {}, true),

  verifyQRCode: (qrCode: string) =>
    apiRequest('POST', '/api/admin/registrations/verify-qr', { qr_code: qrCode }, true),

  // Statistics
  getStats: () =>
    apiRequest('GET', '/api/admin/stats', undefined, true),

  // Hero images (homepage carousel)
  uploadHeroImages: (files: File[]) => {
    const formData = new FormData();
    files.forEach((f) => formData.append('files', f));
    return apiRequest('POST', '/api/admin/hero-images', formData, true);
  },
  deleteHeroImage: (imageId: string) =>
    apiRequest('DELETE', `/api/admin/hero-images/${imageId}`, undefined, true),

  // Gallery images (public gallery page)
  uploadGalleryImages: (files: File[]) => {
    const formData = new FormData();
    files.forEach((f) => formData.append('files', f));
    return apiRequest('POST', '/api/admin/gallery-images', formData, true);
  },
  deleteGalleryImage: (imageId: string) =>
    apiRequest('DELETE', `/api/admin/gallery-images/${imageId}`, undefined, true),

  getEventsSubheading: () =>
    apiRequest('GET', '/api/admin/content/events-subheading', undefined, true),
  updateEventsSubheading: (value: string) =>
    apiRequest('PUT', '/api/admin/content/events-subheading', { value }, true),

  getEventsHeading: () =>
    apiRequest('GET', '/api/admin/content/events-heading', undefined, true),
  updateEventsHeading: (value: string) =>
    apiRequest('PUT', '/api/admin/content/events-heading', { value }, true),
};

// Public API (no authentication required)
export const publicAPI = {
  getPublicProfile: (slug: string) =>
    apiRequest('GET', `/api/public/member/${slug}`, undefined, false),

  getHeroImages: () =>
    apiRequest('GET', '/api/public/hero-images', undefined, false),

  getGalleryImages: () =>
    apiRequest('GET', '/api/public/gallery-images', undefined, false),

  getEventsSubheading: () =>
    apiRequest('GET', '/api/public/content/events-subheading', undefined, false),

  getEventsHeading: () =>
    apiRequest('GET', '/api/public/content/events-heading', undefined, false),
};

// Export all APIs
export const api = {
  auth: authAPI,
  events: eventsAPI,
  members: membersAPI,
  registrations: registrationsAPI,
  admin: adminAPI,
  public: publicAPI,
};
