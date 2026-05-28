/** @type {import('next').NextConfig} */
const nextConfig = {
  async rewrites() {
    // TODO: update NEXT_PUBLIC_API_URL env var for production
    return [
      {
        source: "/api/:path*",
        destination: `${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}/:path*`,
      },
    ];
  },
};

export default nextConfig;
