import { Link as LinkIcon } from 'lucide-react';

interface PlatformIconProps {
  platform: string;
  size?: 'sm' | 'md' | 'lg';
}

/**
 * Renders platform-specific icons
 */
export function PlatformIcon({ platform, size = 'md' }: PlatformIconProps) {
  const sizeClasses = {
    sm: 'w-8 h-8 text-xl',
    md: 'w-14 h-14 text-3xl',
    lg: 'w-20 h-20 text-5xl',
  };

  const iconSize = {
    sm: 16,
    md: 28,
    lg: 40,
  };

  switch (platform) {
    case 'Facebook':
      return (
        <div className={`${sizeClasses[size]} rounded-xl bg-blue-600 flex items-center justify-center shadow-lg`}>
          <div className="text-white font-black leading-none" style={{ fontFamily: 'system-ui' }}>
            f
          </div>
        </div>
      );
    case 'Instagram':
      return (
        <div className={`${sizeClasses[size]} rounded-xl bg-pink-500 flex items-center justify-center shadow-lg`}>
          <svg width={iconSize[size]} height={iconSize[size]} viewBox="0 0 24 24" fill="none" className="text-white">
            <rect x="2" y="2" width="20" height="20" rx="4" ry="4" stroke="currentColor" strokeWidth="1.5"/>
            <circle cx="12" cy="12" r="3.5" stroke="currentColor" strokeWidth="1.5"/>
            <circle cx="17.5" cy="6.5" r="1.2" fill="currentColor"/>
          </svg>
        </div>
      );
    case 'Twitter':
    case 'twitter':
      return (
        <div className={`${sizeClasses[size]} rounded-xl bg-blue-400 flex items-center justify-center shadow-lg`}>
          <svg width={iconSize[size]} height={iconSize[size]} viewBox="0 0 24 24" fill="currentColor" className="text-white">
            <path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"/>
          </svg>
        </div>
      );
    default:
      return (
        <div className={`${sizeClasses[size]} rounded-xl bg-gray-500 flex items-center justify-center shadow-lg`}>
          <LinkIcon size={iconSize[size] / 2} className="text-white" />
        </div>
      );
  }
}

