import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { adminAPI, publicAPI } from '@/lib/api';

export interface HeroImage {
  id: string;
  image_url: string;
  display_order: number;
}

export function useHeroImages(enabled: boolean = true) {
  return useQuery({
    queryKey: ['hero-images'],
    queryFn: async () => {
      const response = await publicAPI.getHeroImages();
      if (!response.ok) {
        throw new Error(`Failed to fetch hero images: ${response.status}`);
      }
      return (await response.json()) as HeroImage[];
    },
    enabled,
    retry: 1,
    staleTime: 30000,
  });
}

export function useUploadHeroImages() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (files: File[]) => {
      const response = await adminAPI.uploadHeroImages(files);
      if (!response.ok) {
        const errorText = await response.text();
        throw new Error(errorText || `Upload failed: ${response.status}`);
      }
      return (await response.json()) as HeroImage[];
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['hero-images'] });
    },
  });
}

export function useDeleteHeroImage() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (imageId: string) => {
      const response = await adminAPI.deleteHeroImage(imageId);
      if (!response.ok) {
        const errorText = await response.text();
        throw new Error(errorText || `Delete failed: ${response.status}`);
      }
      return imageId;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['hero-images'] });
    },
  });
}

