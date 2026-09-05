/** @type {import('next').NextConfig} */
const nextConfig = {
 output: 'standalone',
 poweredByHeader: false,
 compress: true,
 images: {
 unoptimized: true,
 },
 eslint: {
 ignoreDuringBuilds: false,
 },
 typescript: {
 ignoreBuildErrors: false,
 },
}

module.exports = nextConfig
