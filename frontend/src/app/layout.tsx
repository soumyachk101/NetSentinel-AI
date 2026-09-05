import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import ThemeProvider from "@/components/providers/ThemeProvider";
import QueryProvider from "@/components/providers/QueryProvider";

const inter = Inter({
 subsets: ["latin"],
 variable: "--font-inter",
});

const FAVICON_SVG = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">
 <defs>
 <linearGradient id="f" x1="0" y1="0" x2="100" y2="100" gradientUnits="userSpaceOnUse">
 <stop stop-color="#06b6d4"/>
 <stop offset="1" stop-color="#3b82f6"/>
 </linearGradient>
 </defs>
 <path d="M50 8L15 22v22c0 21.6 14.6 41.8 35 48 20.4-6.2 35-26.4 35-48V22L50 8z" fill="url(#f)"/>
 <path d="M35 50l10 10 20-20" stroke="#0a0e17" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
</svg>`;

export const metadata: Metadata = {
 title: {
 default: "NetSentinel AI",
 template: "%s | NetSentinel AI",
 },
 description: "AI-based Network Attack Forecasting",
 icons: {
 icon: `data:image/svg+xml,${encodeURIComponent(FAVICON_SVG)}`,
 },
};

export default function RootLayout({
 children,
}: Readonly<{
 children: React.ReactNode;
}>) {
 return (
 <html lang="en" data-theme="dark" className="dark" style={{ colorScheme: "dark" }}>
 <body className={`${inter.variable} antialiased`}>
 <ThemeProvider>
 <QueryProvider>{children}</QueryProvider>
 </ThemeProvider>
 </body>
 </html>
 );
}
