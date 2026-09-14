import type { Config } from 'tailwindcss';

const config: Config = {
 content: [
 './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
 './src/components/**/*.{js,ts,jsx,tsx,mdx}',
 './src/app/**/*.{js,ts,jsx,tsx,mdx}',
 ],
 theme: {
 extend: {
 /* ── Color Palette ── */
 colors: {
 /* Backgrounds */
 'bg-primary': '#0a0e17',
 'bg-secondary': '#111827',
 'bg-tertiary': '#1e293b',
 'bg-card': '#111827',

 /* Text */
 'text-primary': '#f1f5f9',
 'text-secondary': '#94a3b8',
 'text-muted': '#64748b',

 /* Accents */
 'accent-cyan': '#06b6d4',
 'accent-cyan-light': '#22d3ee',
 'accent-green': '#22c55e',
 'accent-green-light': '#4ade80',
 'accent-red': '#ef4444',
 'accent-red-light': '#f87171',
 'accent-amber': '#f59e0b',
 'accent-amber-light': '#fbbf24',

 /* Semantic */
 'border-subtle': 'rgba(148, 163, 184, 0.08)',
 'border-default': 'rgba(148, 163, 184, 0.16)',
 'border-strong': 'rgba(148, 163, 184, 0.24)',

 /* SOC Severity */
 severity: {
 critical: '#ef4444',
 high: '#f59e0b',
 medium: '#06b6d4',
 low: '#22c55e',
 info: '#94a3b8',
 },

 /* Kill Chain */
 'kill-chain': {
 recon: '#8b5cf6',
 weaponization: '#f59e0b',
 delivery: '#f97316',
 exploitation: '#ef4444',
 installation: '#ec4899',
 command: '#06b6d4',
 exfil: '#22c55e',
 },
 },

 /* ── Font Families ── */
 fontFamily: {
 mono: [
 'var(--font-mono)',
 'JetBrains Mono',
 'SF Mono',
 'Fira Code',
 'Consolas',
 'monospace',
 ],
 sans: [
 'var(--font-sans)',
 'Space Grotesk',
 'Inter',
 'Segoe UI',
 'system-ui',
 '-apple-system',
 'sans-serif',
 ],
 grotesk: ['var(--font-sans)', 'Space Grotesk', 'Inter', 'sans-serif'],
 geist: ['var(--font-mono)', 'Geist Mono', 'JetBrains Mono', 'monospace'],
 },

 /* ── Box Shadows ── */
 boxShadow: {
 'glow-cyan': '0 0 20px rgba(6, 182, 212, 0.3)',
 'glow-red': '0 0 20px rgba(239, 68, 68, 0.3)',
 'glow-green': '0 0 20px rgba(34, 197, 94, 0.3)',
 'glow-amber': '0 0 20px rgba(245, 158, 11, 0.3)',
 'card': '0 4px 6px -1px rgba(0, 0, 0, 0.5), 0 2px 4px -2px rgba(0, 0, 0, 0.4)',
 'card-hover': '0 10px 15px -3px rgba(0, 0, 0, 0.5), 0 4px 6px -4px rgba(0, 0, 0, 0.4)',
 },

 /* ── Border Radius ── */
 borderRadius: {
 'soc': '0.5rem',
 'soc-lg': '0.75rem',
 'soc-xl': '1rem',
 },

 /* ── Animations ── */
 keyframes: {
 fadeIn: {
 '0%': { opacity: '0', transform: 'translateY(8px)' },
 '100%': { opacity: '1', transform: 'translateY(0)' },
 },
 fadeInScale: {
 '0%': { opacity: '0', transform: 'scale(0.96)' },
 '100%': { opacity: '1', transform: 'scale(1)' },
 },
 pulseGlow: {
 '0%, 100%': { boxShadow: '0 0 4px rgba(6, 182, 212, 0.2)' },
 '50%': { boxShadow: '0 0 20px rgba(6, 182, 212, 0.5), 0 0 40px rgba(6, 182, 212, 0.15)' },
 },
 shimmer: {
 '0%': { backgroundPosition: '-200% 0' },
 '100%': { backgroundPosition: '200% 0' },
 },
 scanLine: {
 '0%': { transform: 'translateY(-100%)', opacity: '0' },
 '10%': { opacity: '1' },
 '90%': { opacity: '1' },
 '100%': { transform: 'translateY(100%)', opacity: '0' },
 },
 slideInLeft: {
 '0%': { opacity: '0', transform: 'translateX(-16px)' },
 '100%': { opacity: '1', transform: 'translateX(0)' },
 },
 slideInRight: {
 '0%': { opacity: '0', transform: 'translateX(16px)' },
 '100%': { opacity: '1', transform: 'translateX(0)' },
 },
 borderGlow: {
 '0%, 100%': { borderColor: 'rgba(6, 182, 212, 0.3)' },
 '50%': { borderColor: 'rgba(6, 182, 212, 0.7)' },
 },
 countUp: {
 '0%': { opacity: '0', transform: 'translateY(10px)' },
 '100%': { opacity: '1', transform: 'translateY(0)' },
 },
 },

 /* ── Animation Utilities ── */
 animation: {
 fadeIn: 'fadeIn 0.4s ease-out forwards',
 fadeInScale: 'fadeInScale 0.35s ease-out forwards',
 'pulse-glow': 'pulseGlow 2s ease-in-out infinite',
 shimmer: 'shimmer 2s ease-in-out infinite',
 'scan-line': 'scanLine 3s linear infinite',
 'slide-in-left': 'slideInLeft 0.3s ease-out forwards',
 'slide-in-right': 'slideInRight 0.3s ease-out forwards',
 'count-up': 'countUp 0.5s ease-out forwards',
 'border-glow': 'borderGlow 2s ease-in-out infinite',
 },

 /* ── Background Patterns ── */
 backgroundImage: {
 'grid-pattern': `
 linear-gradient(var(--border-subtle, rgba(148,163,184,0.08)) 1px, transparent 1px),
 linear-gradient(90deg, var(--border-subtle, rgba(148,163,184,0.08)) 1px, transparent 1px)
 `,
 'shimmer-gradient': 'linear-gradient(90deg, #1e293b 25%, rgba(6,182,212,0.08) 50%, #1e293b 75%)',
 },

 backgroundSize: {
 grid: '40px 40px',
 },
 },
 },
};

export default config;
