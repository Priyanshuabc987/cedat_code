/**
 * Community role styling for member cards and badges.
 * Each role (Investor, Startup Founder, etc.) gets distinct colors.
 */

export type CommunityRole =
  | 'Investor'
  | 'Startup Founder'
  | 'Institution'
  | 'Government'
  | 'Ecosystem Enabler'
  | 'Aspiring Entrepreneur'
  | 'Student';

export interface RoleCardStyles {
  card: string;
  avatarBorder: string;
  avatarBg: string;
  badge: string;
  badgeBorder: string;
  ctaBorder: string;
  ctaText: string;
  ctaHover: string;
}

const roleStyles: Record<string, RoleCardStyles> = {
  Investor: {
    card: 'border-green-200 dark:border-green-800 bg-gradient-to-b from-green-50/80 to-green-100/40 dark:from-green-950/40 dark:to-green-900/20',
    avatarBorder: 'border-green-400/50',
    avatarBg: 'from-green-500 to-green-600',
    badge: 'bg-green-100 text-green-800 dark:bg-green-900/50 dark:text-green-300',
    badgeBorder: 'border-green-300/50 dark:border-green-700/50',
    ctaBorder: 'border-green-500/40',
    ctaText: 'text-green-700 dark:text-green-400',
    ctaHover: 'hover:bg-green-100/80 dark:hover:bg-green-900/30',
  },
  'Startup Founder': {
    card: 'border-blue-200 dark:border-blue-800 bg-gradient-to-b from-blue-50/80 to-blue-100/40 dark:from-blue-950/40 dark:to-blue-900/20',
    avatarBorder: 'border-blue-400/50',
    avatarBg: 'from-blue-500 to-blue-600',
    badge: 'bg-blue-100 text-blue-800 dark:bg-blue-900/50 dark:text-blue-300',
    badgeBorder: 'border-blue-300/50 dark:border-blue-700/50',
    ctaBorder: 'border-blue-500/40',
    ctaText: 'text-blue-700 dark:text-blue-400',
    ctaHover: 'hover:bg-blue-100/80 dark:hover:bg-blue-900/30',
  },
  Institution: {
    card: 'border-purple-200 dark:border-purple-800 bg-gradient-to-b from-purple-50/80 to-purple-100/40 dark:from-purple-950/40 dark:to-purple-900/20',
    avatarBorder: 'border-purple-400/50',
    avatarBg: 'from-purple-500 to-purple-600',
    badge: 'bg-purple-100 text-purple-800 dark:bg-purple-900/50 dark:text-purple-300',
    badgeBorder: 'border-purple-300/50 dark:border-purple-700/50',
    ctaBorder: 'border-purple-500/40',
    ctaText: 'text-purple-700 dark:text-purple-400',
    ctaHover: 'hover:bg-purple-100/80 dark:hover:bg-purple-900/30',
  },
  Government: {
    card: 'border-red-200 dark:border-red-800 bg-gradient-to-b from-red-50/80 to-red-100/40 dark:from-red-950/40 dark:to-red-900/20',
    avatarBorder: 'border-red-400/50',
    avatarBg: 'from-red-500 to-red-600',
    badge: 'bg-red-100 text-red-800 dark:bg-red-900/50 dark:text-red-300',
    badgeBorder: 'border-red-300/50 dark:border-red-700/50',
    ctaBorder: 'border-red-500/40',
    ctaText: 'text-red-700 dark:text-red-400',
    ctaHover: 'hover:bg-red-100/80 dark:hover:bg-red-900/30',
  },
  'Ecosystem Enabler': {
    card: 'border-orange-200 dark:border-orange-800 bg-gradient-to-b from-orange-50/80 to-orange-100/40 dark:from-orange-950/40 dark:to-orange-900/20',
    avatarBorder: 'border-orange-400/50',
    avatarBg: 'from-orange-500 to-orange-600',
    badge: 'bg-orange-100 text-orange-800 dark:bg-orange-900/50 dark:text-orange-300',
    badgeBorder: 'border-orange-300/50 dark:border-orange-700/50',
    ctaBorder: 'border-orange-500/40',
    ctaText: 'text-orange-700 dark:text-orange-400',
    ctaHover: 'hover:bg-orange-100/80 dark:hover:bg-orange-900/30',
  },
  'Aspiring Entrepreneur': {
    card: 'border-pink-200 dark:border-pink-800 bg-gradient-to-b from-pink-50/80 to-pink-100/40 dark:from-pink-950/40 dark:to-pink-900/20',
    avatarBorder: 'border-pink-400/50',
    avatarBg: 'from-pink-500 to-pink-600',
    badge: 'bg-pink-100 text-pink-800 dark:bg-pink-900/50 dark:text-pink-300',
    badgeBorder: 'border-pink-300/50 dark:border-pink-700/50',
    ctaBorder: 'border-pink-500/40',
    ctaText: 'text-pink-700 dark:text-pink-400',
    ctaHover: 'hover:bg-pink-100/80 dark:hover:bg-pink-900/30',
  },
  Student: {
    card: 'border-indigo-200 dark:border-indigo-800 bg-gradient-to-b from-indigo-50/80 to-indigo-100/40 dark:from-indigo-950/40 dark:to-indigo-900/20',
    avatarBorder: 'border-indigo-400/50',
    avatarBg: 'from-indigo-500 to-indigo-600',
    badge: 'bg-indigo-100 text-indigo-800 dark:bg-indigo-900/50 dark:text-indigo-300',
    badgeBorder: 'border-indigo-300/50 dark:border-indigo-700/50',
    ctaBorder: 'border-indigo-500/40',
    ctaText: 'text-indigo-700 dark:text-indigo-400',
    ctaHover: 'hover:bg-indigo-100/80 dark:hover:bg-indigo-900/30',
  },
};

const defaultStyles: RoleCardStyles = {
  card: 'border-accent/20 bg-gradient-to-b from-accent/5 to-accent/2',
  avatarBorder: 'border-accent/30',
  avatarBg: 'from-accent to-accent/80',
  badge: 'bg-accent/10 text-accent',
  badgeBorder: 'border-accent/20',
  ctaBorder: 'border-accent/30',
  ctaText: 'text-accent',
  ctaHover: 'hover:bg-accent/10',
};

export function getCommunityRoleCardStyles(communityRole: string | null | undefined): RoleCardStyles {
  if (!communityRole || typeof communityRole !== 'string') return defaultStyles;
  return roleStyles[communityRole] ?? defaultStyles;
}
