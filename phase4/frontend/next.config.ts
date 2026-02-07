// T085 - Next.js production configuration

import type { NextConfig } from 'next';

const nextConfig: NextConfig = {
  // T018: Standalone output for Docker deployment
  output: 'standalone',

  // Enable compression for production
  compress: true,

  // Strict mode for React
  reactStrictMode: true,

  // Production source maps (optional, disable for smaller builds)
  productionBrowserSourceMaps: false,

  // Enable experimental features
  experimental: {
    // Optimize package imports
    optimizePackageImports: ['lucide-react'],
  },
};

export default nextConfig;
