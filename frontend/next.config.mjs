const isPages = process.env.GITHUB_PAGES === 'true';

/** @type {import('next').NextConfig} */
const nextConfig = {
  output: 'export',
  images: {
    unoptimized: true
  },
  trailingSlash: true,
  basePath: isPages ? process.env.NEXT_PUBLIC_BASE_PATH || '' : '',
  assetPrefix: isPages ? process.env.NEXT_PUBLIC_BASE_PATH || '' : ''
};

export default nextConfig;
