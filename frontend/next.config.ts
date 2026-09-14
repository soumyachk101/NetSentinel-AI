import type { NextConfig } from "next";
import path from "path";

const nextConfig: NextConfig = {
	output: "standalone",
	poweredByHeader: false,
	compress: true,
	turbopack: {
		root: path.resolve(__dirname, ".."),
	},
	images: {
		unoptimized: true,
	},
	typescript: {
		ignoreBuildErrors: false,
	},
	allowedDevOrigins: ["http://localhost:8000"],
};

export default nextConfig;
