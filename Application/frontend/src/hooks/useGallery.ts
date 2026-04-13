import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { adminAPI, publicAPI } from '@/lib/api';

export interface GalleryImage {
  id: string;
  image_url: string;
  display_order: number;
}

export function useGalleryImages(enabled: boolean = true) {
  return useQuery({
    queryKey: ['gallery-images'],
    queryFn: async () => {
      const response = await publicAPI.getGalleryImages();
      if (!response.ok) {
        throw new Error(`Failed to fetch gallery images: ${response.status}`);
      }
      return (await response.json()) as GalleryImage[];
    },
    enabled,
    retry: 1,
    staleTime: 30000,
  });
}

export function useUploadGalleryImages() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (files: File[]) => {
      const response = await adminAPI.uploadGalleryImages(files);
      if (!response.ok) {
        const errorText = await response.text();
        throw new Error(errorText || `Upload failed: ${response.status}`);
      }
      return (await response.json()) as GalleryImage[];
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['gallery-images'] });
    },
  });
}

export function useDeleteGalleryImage() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (imageId: string) => {
      const response = await adminAPI.deleteGalleryImage(imageId);
      if (!response.ok) {
        const errorText = await response.text();
        throw new Error(errorText || `Delete failed: ${response.status}`);
      }
      return imageId;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['gallery-images'] });
    },
  });
}
