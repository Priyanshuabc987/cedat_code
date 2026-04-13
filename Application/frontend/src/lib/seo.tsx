// React 19 compatibility: Temporarily disable Helmet
// react-helmet-async@2.0.5 doesn't support React 19
// This is a no-op component that doesn't break the app
// It accepts all props that Helmet would accept but does nothing with them
const Helmet = ({ children, ...props }: { children?: React.ReactNode; [key: string]: any }) => {
  // Return null - don't render anything
  // The meta tags won't work, but the page will load
  return null;
};

export interface SEOProps {
  title?: string;
  description?: string;
  keywords?: string;
  image?: string;
  url?: string;
  type?: 'website' | 'article' | 'profile' | 'event';
  publishedTime?: string;
  modifiedTime?: string;
  author?: string;
  section?: string;
  tags?: string[];
  structuredData?: object | object[];
  noindex?: boolean;
  nofollow?: boolean;
  locale?: string;
  alternateLocales?: string[];
  imageWidth?: number;
  imageHeight?: number;
  imageAlt?: string;
  twitterSite?: string;
  twitterCreator?: string;
  themeColor?: string;
}

export function generateSEO(props: SEOProps) {
  const {
    title,
    description,
    keywords,
    image,
    url,
    type = 'website',
    publishedTime,
    modifiedTime,
    author,
    section,
    tags,
    structuredData,
    noindex = false,
    nofollow = false,
    locale = 'en_US',
    alternateLocales = [],
    imageWidth = 1200,
    imageHeight = 630,
    imageAlt,
    twitterSite,
    twitterCreator,
    themeColor = '#0d9488', // Teal accent color
  } = props;

  const siteName = 'CEDAT';
  const defaultDescription = 'A dynamic startup ecosystem and community platform based in Bengaluru. Connect with entrepreneurs, investors, and mentors. The Startup Mixer, Founders Circle, Pitch Nights & workshops in Bengaluru.';
  const defaultImage = '/opengraph.jpg';
  const baseUrl = typeof window !== 'undefined' ? window.location.origin : '';

  const fullTitle = title ? `${title} | ${siteName}` : `${siteName} - Dynamic Ecosystem of Nexus Communities`;
  const fullDescription = description || defaultDescription;
  const fullImage = image ? (image.startsWith('http') ? image : `${baseUrl}${image}`) : `${baseUrl}${defaultImage}`;
  const fullUrl = url ? (url.startsWith('http') ? url : `${baseUrl}${url}`) : baseUrl;

  // Robots meta tag
  const robotsContent = noindex 
    ? (nofollow ? 'noindex, nofollow' : 'noindex, follow')
    : (nofollow ? 'index, nofollow' : 'index, follow');

  // Handle multiple structured data objects
  const structuredDataArray = structuredData 
    ? (Array.isArray(structuredData) ? structuredData : [structuredData])
    : [];

  if (typeof document !== 'undefined') {
    // Set document title
    document.title = fullTitle;

    const upsertMeta = (name: string, content: string) => {
      if (!content) return;
      let el = document.head.querySelector<HTMLMetaElement>(`meta[name="${name}"]`);
      if (!el) {
        el = document.createElement('meta');
        el.name = name;
        document.head.appendChild(el);
      }
      el.content = content;
    };

    const upsertPropertyMeta = (property: string, content: string) => {
      if (!content) return;
      let el = document.head.querySelector<HTMLMetaElement>(`meta[property="${property}"]`);
      if (!el) {
        el = document.createElement('meta');
        el.setAttribute('property', property);
        document.head.appendChild(el);
      }
      el.content = content;
    };

    // Basic meta
    upsertMeta('description', fullDescription);
    upsertMeta(
      'keywords',
      keywords ||
        'startup events in Bengaluru, Bengaluru startup meetups, tech startup events bangalore, weekly startup events bangalore, today startup events in bangalore, upcoming startup events bangalore, startup workshops bangalore, entrepreneurship events bangalore, startup events in bangalore, startup meetups in bangalore, entrepreneur meetups in bangalore, startup networking events bangalore, founder meetups bangalore, startup pitch events bangalore, startup ecosystem in bangalore, startup community in bangalore, investor meetups bangalore, angel investor events bangalore, startup demo day bangalore, startup funding events bangalore, Startup community meetups, Founders community meetup, Startup Pitches'
    );
    upsertMeta('robots', robotsContent);

    // Open Graph
    upsertPropertyMeta('og:title', fullTitle);
    upsertPropertyMeta('og:description', fullDescription);
    upsertPropertyMeta('og:type', type === 'event' ? 'event' : 'website');
    upsertPropertyMeta('og:url', fullUrl);
    upsertPropertyMeta('og:image', fullImage);
    upsertPropertyMeta('og:site_name', siteName);

    // Twitter
    upsertMeta('twitter:card', 'summary_large_image');
    upsertMeta('twitter:title', fullTitle);
    upsertMeta('twitter:description', fullDescription);
    upsertMeta('twitter:image', fullImage);

    // Structured data
    if (structuredDataArray.length > 0) {
      let existing = document.head.querySelector<HTMLScriptElement>('script[data-cedat-seo="structured-data"]');
      const json = JSON.stringify(structuredDataArray.length === 1 ? structuredDataArray[0] : structuredDataArray);
      if (!existing) {
        existing = document.createElement('script');
        existing.type = 'application/ld+json';
        existing.setAttribute('data-cedat-seo', 'structured-data');
        document.head.appendChild(existing);
      }
      existing.textContent = json;
    }
  }

  // React 19: return null component – work is done via document.head
  return null;

  // Original code (commented out until react-helmet-async supports React 19):
  /*
  return (
    <Helmet>
      <title>{fullTitle}</title>
      <meta name="description" content={fullDescription} />
      ... (all meta tags)
    </Helmet>
  );
  */
}

// Helper functions must be defined BEFORE seoConfigs (which uses them)
// Helper function to generate Organization structured data
export function generateOrganizationStructuredData() {
  const baseUrl = typeof window !== 'undefined' ? window.location.origin : '';
  return {
    "@context": "https://schema.org",
    "@type": "Organization",
    "name": "CEDAT",
    "alternateName": "CEDAT - Dynamic Ecosystem of Nexus Communities",
    "description": "A dynamic startup ecosystem and community platform based in Bengaluru. Connect with entrepreneurs, investors, and mentors. The Startup Mixer, Founders Circle, Pitch Nights & workshops in Bengaluru.",
    "url": baseUrl,
    "logo": `${baseUrl}/opengraph.jpg`,
    "sameAs": [], // Add social media links if available
    "contactPoint": {
      "@type": "ContactPoint",
      "contactType": "Customer Service",
      "areaServed": "IN",
      "availableLanguage": "English"
    },
    "address": {
      "@type": "PostalAddress",
      "addressRegion": "Bengaluru",
      "addressCountry": "IN"
    }
  };
}

// Helper function to generate WebSite structured data
export function generateWebSiteStructuredData() {
  const baseUrl = typeof window !== 'undefined' ? window.location.origin : '';
  return {
    "@context": "https://schema.org",
    "@type": "WebSite",
    "name": "CEDAT",
    "description": "CEDAT - Dynamic Ecosystem of Nexus Communities",
    "url": baseUrl,
    "potentialAction": {
      "@type": "SearchAction",
      "target": {
        "@type": "EntryPoint",
        "urlTemplate": `${baseUrl}/events?search={search_term_string}`
      },
      "query-input": "required name=search_term_string"
    }
  };
}

// Predefined SEO configurations for common pages
export const seoConfigs = {
  home: {
    title: 'Home',
    description: 'A dynamic startup ecosystem and community platform based in Bengaluru. Connect with entrepreneurs, investors, and mentors. Join CEDAT for exclusive events, networking, and community support.',
    keywords: 'startup ecosystem, Bengaluru startups, entrepreneurship, innovation, CEDAT, startup network, tech community Bengaluru, startup events, networking, business innovation',
    type: 'website' as const,
    url: '/',
    structuredData: [
      generateOrganizationStructuredData(),
      generateWebSiteStructuredData(),
    ],
  },

  startupWorldCup: {
    title: 'Startup World Cup Bangalore Regional',
    description: 'CEDAT presents Startup World Cup Bangalore Regional in Bengaluru. Premier startup competition, networking with investors, founders, and the startup ecosystem.',
    keywords: 'Startup World Cup, Bangalore, CEDAT, startup competition, regional finals, $1M prize, investors, startups, entrepreneurship, India, startup events in bengaluru, bengaluru startup meetups, tech startup events bangalore, weekly startup events bangalore, today startup events in bangalore, upcoming startup events bangalore, startup workshops bangalore, entrepreneurship events bangalore, startup events in bangalore, startup meetups in bangalore, entrepreneur meetups in bangalore, startup networking events bangalore, founder meetups bangalore, startup pitch events bangalore, startup ecosystem in bangalore, startup community in bangalore, investor meetups bangalore, angel investor events bangalore, startup demo day bangalore, startup funding events bangalore, Startup community meetups, Founders community meetup, Startup Pitches',
    type: 'website' as const,
    url: '/startup-world-cup',
  },

  events: {
    title: 'Community & Ecosystem Events',
    description: 'Join exclusive CEDAT events, workshops, and networking opportunities. Connect with Bengaluru\'s startup community and accelerate your entrepreneurial journey. Browse upcoming events, register for free, and grow your network.',
    keywords: 'startup events, tech events Bengaluru, networking events, workshops, entrepreneurship events, CEDAT events, startup community events, business networking, innovation workshops, tech meetups, startup events in bengaluru, bengaluru startup meetups, tech startup events bangalore, weekly startup events bangalore, today startup events in bangalore, upcoming startup events bangalore, startup workshops bangalore, entrepreneurship events bangalore, startup events in bangalore, startup meetups in bangalore, entrepreneur meetups in bangalore, startup networking events bangalore, founder meetups bangalore, startup pitch events bangalore, startup ecosystem in bangalore, startup community in bangalore, investor meetups bangalore, angel investor events bangalore, startup demo day bangalore, startup funding events bangalore, Startup community meetups, Founders community meetup, Startup Pitches',
    type: 'website' as const,
    url: '/events',
  },

  gallery: {
    title: 'Community Gallery',
    description: 'Explore moments from CEDAT community events. From demo days to fireside chats, see the energy of innovation when the ecosystem unites. Browse photos and highlights from past events.',
    keywords: 'event gallery, startup photos, community moments, CEDAT gallery, tech event photos, startup community photos, event highlights, Bengaluru tech community photos',
    type: 'website' as const,
    url: '/gallery',
  },

  register: {
    title: 'Join CEDAT Community',
    description: 'Become a free CEDAT member and access exclusive events, networking opportunities, and connect with Bengaluru\'s startup ecosystem. Create your profile, join the community, and start your entrepreneurial journey.',
    keywords: 'join CEDAT, membership registration, startup community join, free membership, entrepreneur registration, startup network join, CEDAT signup, community membership',
    type: 'website' as const,
    url: '/register',
  },

  login: {
    title: 'Sign In',
    description: 'Sign in to your CEDAT member account to access events, manage your profile, view registrations, and connect with the startup community.',
    keywords: 'CEDAT login, member login, sign in, account access, member portal, authentication',
    type: 'website' as const,
    url: '/login',
    noindex: true, // Login pages typically shouldn't be indexed
  },

  dashboard: {
    title: 'Dashboard',
    description: 'Manage your CEDAT membership, view registered events, update your profile, and access your QR codes. Your personal dashboard for all CEDAT activities.',
    keywords: 'member dashboard, profile management, event registrations, CEDAT dashboard, member portal',
    type: 'website' as const,
    url: '/dashboard',
    noindex: true, // Dashboard pages are private and shouldn't be indexed
  },

  admin: {
    title: 'Admin Dashboard',
    description: 'CEDAT administration panel for managing events, members, and registrations. Administrative tools for platform management.',
    keywords: 'admin panel, platform management, event management, member management',
    type: 'website' as const,
    url: '/admin',
    noindex: true, // Admin pages should not be indexed
  },

  notFound: {
    title: 'Page Not Found',
    description: 'The page you are looking for does not exist or has been moved. Return to the CEDAT homepage to explore our startup ecosystem.',
    keywords: '404, page not found, error page',
    type: 'website' as const,
    url: '/404',
    noindex: true,
  },
};

// Helper function to generate event structured data
export function generateEventStructuredData(event: any) {
  return {
    "@context": "https://schema.org",
    "@type": "Event",
    "name": event.title,
    "description": event.description,
    "startDate": event.event_date,
    "location": {
      "@type": "Place",
      "name": event.location || "Bengaluru",
      "address": {
        "@type": "PostalAddress",
        "addressLocality": event.location || "Bengaluru",
        "addressRegion": "Karnataka",
        "addressCountry": "IN"
      }
    },
    "organizer": {
      "@type": "Organization",
      "name": "CEDAT",
      "description": "CEDAT - Dynamic Ecosystem of Nexus Communities"
    },
    "offers": {
      "@type": "Offer",
      "price": "0",
      "priceCurrency": "INR",
      "availability": "https://schema.org/InStock",
      "validFrom": new Date().toISOString()
    },
    "eventStatus": "https://schema.org/EventScheduled",
    "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
    ...(event.featured_image_url && {
      "image": event.featured_image_url
    })
  };
}

// Helper function to generate profile structured data
export function generateProfileStructuredData(profile: any) {
  return {
    "@context": "https://schema.org",
    "@type": "Person",
    "name": profile.full_name,
    "jobTitle": profile.designation || profile.functional_role,
    ...(profile.company_name && {
      "worksFor": {
        "@type": "Organization",
        "name": profile.company_name
      }
    }),
    "sameAs": profile.linkedin_url ? [profile.linkedin_url] : undefined,
    "memberOf": {
      "@type": "Organization",
      "name": "CEDAT",
      "description": "CEDAT - Dynamic Ecosystem of Nexus Communities"
    },
    ...(profile.profile_photo_url && {
      "image": profile.profile_photo_url
    })
  };
}

// Helper function to generate BreadcrumbList structured data
export function generateBreadcrumbStructuredData(items: Array<{ name: string; url: string }>) {
  const baseUrl = typeof window !== 'undefined' ? window.location.origin : '';
  return {
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    "itemListElement": items.map((item, index) => ({
      "@type": "ListItem",
      "position": index + 1,
      "name": item.name,
      "item": item.url.startsWith('http') ? item.url : `${baseUrl}${item.url}`
    }))
  };
}
