/**
 * Gallery images from public/gallery folder.
 * Add new images to public/gallery and add their filename to this list.
 */
const GALLERY_FILES = [
  '20251209_202043.jpg',
  '20260207_180647.jpg',
  'BIT - SWC.webp',
  'Draper.jpg',
  'Draper_.jpg',
  'DSC02087.JPG',
  'Fortius - Meetup.webp',
  'GINSERV - Gen AI.webp',
  'Ginserv.jpg',
  'Ginserv_.jpg',
  'IKP - Bio.jpg',
  'IKP - Health_.jpg',
  'IKP - Health_.webp',
  'IKP - Meetup.jpg',
  'IMG-20260121-WA0022.jpg',
  'IMG_6170.JPG',
  'MG Road - BSC.jpg',
  'Midas - Meetup.webp',
  'Midas - Meetup_(1).jpg',
  'Midas - Meetup_(2).jpg',
  'Midas - Meetup_.jpg',
  'Midas - WTM.jpg',
  'Midas.jpg',
  'Midas_(1).jpg',
  'Midas_.jpg',
  'Nooo.jpg',
  'SIAN.jpg',
  'Zieers - Jan.jpg',
  'Zieers - Meetup.jpg',
  'Zintler - Meetup.jpg',
];

export const galleryImages = GALLERY_FILES.map((filename) => ({
  src: `/gallery/${encodeURIComponent(filename)}`,
  alt: filename.replace(/\.[^.]+$/, '').replace(/[-_]/g, ' '),
}));
