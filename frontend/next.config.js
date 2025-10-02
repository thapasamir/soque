/** @type {import('next').NextConfig} */
const nextConfig = {
  // App Router is now stable in Next.js 14, no experimental flag needed
  images: {
    domains: [
      'platform-lookaside.fbsbx.com', // Facebook profile pictures
      'scontent.xx.fbcdn.net',         // Facebook content
      'scontent-*.xx.fbcdn.net',       // Facebook content (wildcard)
      'graph.facebook.com',            // Facebook Graph API images
      'instagram.com',                 // Instagram images
      'cdninstagram.com',              // Instagram CDN
      'scontent-*.cdninstagram.com',   // Instagram content
    ],
    remotePatterns: [
      {
        protocol: 'https',
        hostname: '*.fbsbx.com',
        port: '',
        pathname: '/**',
      },
      {
        protocol: 'https',
        hostname: '*.fbcdn.net',
        port: '',
        pathname: '/**',
      },
      {
        protocol: 'https',
        hostname: '*.cdninstagram.com',
        port: '',
        pathname: '/**',
      },
    ],
  },
}

module.exports = nextConfig
