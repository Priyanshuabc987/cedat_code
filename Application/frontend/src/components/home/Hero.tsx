import { motion, AnimatePresence } from "framer-motion";
import { ArrowRight } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Link } from "wouter";
import { useState, useEffect } from "react";
import { getImageUrl } from "@/lib/images";
import { useHeroImages } from "@/hooks/useHero";

export function Hero() {
  const [currentImageIndex, setCurrentImageIndex] = useState(0);

  const { data: heroImagesFromApi } = useHeroImages(true);
  const heroImages = (heroImagesFromApi ?? [])
  .map((img) => getImageUrl(img.image_url))
  .filter(Boolean);

  // Auto-rotate images every 3 seconds (only if we have images)
  useEffect(() => {
    if (heroImages.length <= 1) return;

    const interval = setInterval(() => {
      setCurrentImageIndex((prevIndex) => (prevIndex + 1) % heroImages.length);
    }, 3000); // 3 seconds

    return () => clearInterval(interval);
  }, [heroImages.length]);

  // Reset carousel when image count changes.
  useEffect(() => {
    setCurrentImageIndex(0);
  }, [heroImages.length]);

  // Fallback gradient if no images
  const hasImages = heroImages.length > 0;

  return (
    <section className="relative min-h-screen flex flex-col overflow-hidden pt-20 sm:pt-24">
      {/* Full-screen auto-rotating background images or gradient */}
      <div className="absolute inset-0 z-0">
        {hasImages ? (
          <AnimatePresence mode="wait">
            <motion.img
              key={currentImageIndex}
              src={heroImages[currentImageIndex]}
              alt={`CEDAT Hero Image ${currentImageIndex + 1}`}
              className="w-full h-full object-cover"
              initial={{ opacity: 0, scale: 1.1 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.95 }}
              transition={{ duration: 0.8, ease: "easeInOut" }}
              onError={(e) => {
                console.warn("Hero image failed to load:", heroImages[currentImageIndex]);
                // Fallback to gradient
                e.currentTarget.style.display = 'none';
              }}
            />
          </AnimatePresence>
        ) : (
          <div className="w-full h-full bg-gradient-to-br from-primary/20 via-secondary/30 to-accent/20" />
        )}
        
        {/* Dark overlay for text readability */}
        <div className="absolute inset-0 bg-black/40 z-10" />
      </div>

      {/* Heading - at top of hero, below navbar */}
      <div className="absolute inset-0 z-20 flex items-start justify-center pointer-events-none pt-24 sm:pt-28">
        <div className="pointer-events-auto px-4 sm:px-6 text-center">
          <motion.div 
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8, ease: "easeOut" }}
          >
            {/* Mobile / small screens: 4 lines so text doesn't get cut off */}
            <h1 className="md:hidden text-3xl sm:text-5xl font-display font-bold leading-[1.1] tracking-tight text-white drop-shadow-2xl">
              <span className="block">
                
              </span>
              <span className="block">Dynamic Ecosystem </span>
              
              <span className="block">of Nexus Communities</span>
            </h1>
            {/* Desktop: 3 lines */}
            <h1 className="hidden md:block text-4xl sm:text-5xl md:text-6xl lg:text-7xl xl:text-8xl font-display font-bold leading-[1.1] tracking-tight text-white drop-shadow-2xl">
              
              <span className="block">Dynamic Ecosystem </span>
              <span className="block whitespace-nowrap">of Nexus Communities</span>
            </h1>
          </motion.div>
        </div>
      </div>

      {/* Explore Events button - bottom left */}
      <div className="absolute bottom-20 sm:bottom-24 left-4 sm:left-6 md:left-8 z-20">
        <Link href="/events" className="inline-block">
          <Button size="lg" className="bg-primary text-primary-foreground hover:bg-primary/90 min-h-[44px] sm:h-12 md:h-14 px-6 sm:px-8 rounded-full text-sm sm:text-base font-semibold transition-transform hover:scale-105 shadow-xl">
            Explore Events <ArrowRight className="ml-2 h-4 w-4" />
          </Button>
        </Link>
      </div>

      {/* Image indicators (dots) - click to jump to specific image */}
      {hasImages && heroImages.length > 1 && (
        <div className="absolute bottom-8 left-1/2 -translate-x-1/2 z-30 flex gap-2">
          {heroImages.map((_, index) => (
            <button
              key={index}
              onClick={() => setCurrentImageIndex(index)}
              className={`w-2 h-2 rounded-full transition-all duration-300 ${
                index === currentImageIndex
                  ? "bg-accent w-6 shadow-lg"
                  : "bg-white/50 hover:bg-white/70"
              }`}
              aria-label={`Go to image ${index + 1}`}
            />
          ))}
        </div>
      )}
    </section>
  );
}
