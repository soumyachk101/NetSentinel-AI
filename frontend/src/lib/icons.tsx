"use client";

import React from "react";

type IconProps = {
 className?: string;
 size?: number;
};

export function ShieldIcon({ className = "", size = 24 }: IconProps) {
 return (
 <svg
 width={size}
 height={size}
 viewBox="0 0 24 24"
 fill="none"
 stroke="currentColor"
 strokeWidth="2"
 strokeLinecap="round"
 strokeLinejoin="round"
 className={className}
 >
 <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" />
 <path d="M9 12l2 2 4-4" />
 </svg>
 );
}

export function ScanIcon({ className = "", size = 24 }: IconProps) {
 return (
 <svg
 width={size}
 height={size}
 viewBox="0 0 24 24"
 fill="none"
 stroke="currentColor"
 strokeWidth="2"
 strokeLinecap="round"
 strokeLinejoin="round"
 className={className}
 >
 <circle cx="12" cy="12" r="10" />
 <circle cx="12" cy="12" r="6" />
 <circle cx="12" cy="12" r="2" />
 <line x1="12" y1="2" x2="12" y2="6" />
 </svg>
 );
}

export function AlertIcon({ className = "", size = 24 }: IconProps) {
 return (
 <svg
 width={size}
 height={size}
 viewBox="0 0 24 24"
 fill="none"
 stroke="currentColor"
 strokeWidth="2"
 strokeLinecap="round"
 strokeLinejoin="round"
 className={className}
 >
 <path d="M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z" />
 <line x1="12" y1="9" x2="12" y2="13" />
 <line x1="12" y1="17" x2="12.01" y2="17" />
 </svg>
 );
}

export function ActivityIcon({ className = "", size = 24 }: IconProps) {
 return (
 <svg
 width={size}
 height={size}
 viewBox="0 0 24 24"
 fill="none"
 stroke="currentColor"
 strokeWidth="2"
 strokeLinecap="round"
 strokeLinejoin="round"
 className={className}
 >
 <polyline points="22 12 18 12 15 21 9 3 6 12 2 12" />
 </svg>
 );
}

export function NetworkIcon({ className = "", size = 24 }: IconProps) {
 return (
 <svg
 width={size}
 height={size}
 viewBox="0 0 24 24"
 fill="none"
 stroke="currentColor"
 strokeWidth="2"
 strokeLinecap="round"
 strokeLinejoin="round"
 className={className}
 >
 <circle cx="12" cy="5" r="3" />
 <circle cx="5" cy="19" r="3" />
 <circle cx="19" cy="19" r="3" />
 <line x1="12" y1="8" x2="12" y2="14" />
 <line x1="8.5" y1="17" x2="11.5" y2="15.5" />
 <line x1="15.5" y1="17" x2="12.5" y2="15.5" />
 </svg>
 );
}

export function ChartIcon({ className = "", size = 24 }: IconProps) {
 return (
 <svg
 width={size}
 height={size}
 viewBox="0 0 24 24"
 fill="none"
 stroke="currentColor"
 strokeWidth="2"
 strokeLinecap="round"
 strokeLinejoin="round"
 className={className}
 >
 <line x1="18" y1="20" x2="18" y2="10" />
 <line x1="12" y1="20" x2="12" y2="4" />
 <line x1="6" y1="20" x2="6" y2="14" />
 </svg>
 );
}

export function FileIcon({ className = "", size = 24 }: IconProps) {
 return (
 <svg
 width={size}
 height={size}
 viewBox="0 0 24 24"
 fill="none"
 stroke="currentColor"
 strokeWidth="2"
 strokeLinecap="round"
 strokeLinejoin="round"
 className={className}
 >
 <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z" />
 <polyline points="14 2 14 8 20 8" />
 <line x1="16" y1="13" x2="8" y2="13" />
 <line x1="16" y1="17" x2="8" y2="17" />
 </svg>
 );
}

export function ClockIcon({ className = "", size = 24 }: IconProps) {
 return (
 <svg
 width={size}
 height={size}
 viewBox="0 0 24 24"
 fill="none"
 stroke="currentColor"
 strokeWidth="2"
 strokeLinecap="round"
 strokeLinejoin="round"
 className={className}
 >
 <circle cx="12" cy="12" r="10" />
 <polyline points="12 6 12 12 16 14" />
 </svg>
 );
}

export function LockIcon({ className = "", size = 24 }: IconProps) {
 return (
 <svg
 width={size}
 height={size}
 viewBox="0 0 24 24"
 fill="none"
 stroke="currentColor"
 strokeWidth="2"
 strokeLinecap="round"
 strokeLinejoin="round"
 className={className}
 >
 <rect x="3" y="11" width="18" height="11" rx="2" ry="2" />
 <path d="M7 11V7a5 5 0 0110 0v4" />
 </svg>
 );
}

export function ZapIcon({ className = "", size = 24 }: IconProps) {
 return (
 <svg
 width={size}
 height={size}
 viewBox="0 0 24 24"
 fill="none"
 stroke="currentColor"
 strokeWidth="2"
 strokeLinecap="round"
 strokeLinejoin="round"
 className={className}
 >
 <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2" />
 </svg>
 );
}

export function MenuIcon({ className = "", size = 24 }: IconProps) {
 return (
 <svg
 width={size}
 height={size}
 viewBox="0 0 24 24"
 fill="none"
 stroke="currentColor"
 strokeWidth="2"
 strokeLinecap="round"
 strokeLinejoin="round"
 className={className}
 >
 <line x1="3" y1="12" x2="21" y2="12" />
 <line x1="3" y1="6" x2="21" y2="6" />
 <line x1="3" y1="18" x2="21" y2="18" />
 </svg>
 );
}

export function XIcon({ className = "", size = 24 }: IconProps) {
 return (
 <svg
 width={size}
 height={size}
 viewBox="0 0 24 24"
 fill="none"
 stroke="currentColor"
 strokeWidth="2"
 strokeLinecap="round"
 strokeLinejoin="round"
 className={className}
 >
 <line x1="18" y1="6" x2="6" y2="18" />
 <line x1="6" y1="6" x2="18" y2="18" />
 </svg>
 );
}

export function SearchIcon({ className = "", size = 24 }: IconProps) {
 return (
 <svg
 width={size}
 height={size}
 viewBox="0 0 24 24"
 fill="none"
 stroke="currentColor"
 strokeWidth="2"
 strokeLinecap="round"
 strokeLinejoin="round"
 className={className}
 >
 <circle cx="11" cy="11" r="8" />
 <line x1="21" y1="21" x2="16.65" y2="16.65" />
 </svg>
 );
}

export function UploadIcon({ className = "", size = 24 }: IconProps) {
 return (
 <svg
 width={size}
 height={size}
 viewBox="0 0 24 24"
 fill="none"
 stroke="currentColor"
 strokeWidth="2"
 strokeLinecap="round"
 strokeLinejoin="round"
 className={className}
 >
 <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4" />
 <polyline points="17 8 12 3 7 8" />
 <line x1="12" y1="3" x2="12" y2="15" />
 </svg>
 );
}

export function CheckIcon({ className = "", size = 24 }: IconProps) {
 return (
 <svg
 width={size}
 height={size}
 viewBox="0 0 24 24"
 fill="none"
 stroke="currentColor"
 strokeWidth="2"
 strokeLinecap="round"
 strokeLinejoin="round"
 className={className}
 >
 <polyline points="20 6 9 17 4 12" />
 </svg>
 );
}

export function DownloadIcon({ className = "", size = 24 }: IconProps) {
 return (
 <svg
 width={size}
 height={size}
 viewBox="0 0 24 24"
 fill="none"
 stroke="currentColor"
 strokeWidth="2"
 strokeLinecap="round"
 strokeLinejoin="round"
 className={className}
 >
 <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4" />
 <polyline points="7 10 12 15 17 10" />
 <line x1="12" y1="15" x2="12" y2="3" />
 </svg>
 );
}

export function BellIcon({ className = "", size = 24 }: IconProps) {
 return (
 <svg
 width={size}
 height={size}
 viewBox="0 0 24 24"
 fill="none"
 stroke="currentColor"
 strokeWidth="2"
 strokeLinecap="round"
 strokeLinejoin="round"
 className={className}
 >
 <path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9" />
 <path d="M10.3 21a1.94 1.94 0 0 0 3.4 0" />
 </svg>
 );
}

export function BookOpenIcon({ className = "", size = 24 }: IconProps) {
 return (
 <svg
 width={size}
 height={size}
 viewBox="0 0 24 24"
 fill="none"
 stroke="currentColor"
 strokeWidth="2"
 strokeLinecap="round"
 strokeLinejoin="round"
 className={className}
 >
 <path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z" />
 <path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z" />
 </svg>
 );
}

export function HelpCircleIcon({ className = "", size = 24 }: IconProps) {
 return (
 <svg
 width={size}
 height={size}
 viewBox="0 0 24 24"
 fill="none"
 stroke="currentColor"
 strokeWidth="2"
 strokeLinecap="round"
 strokeLinejoin="round"
 className={className}
 >
 <circle cx="12" cy="12" r="10" />
 <path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3" />
 <line x1="12" y1="17" x2="12.01" y2="17" />
 </svg>
 );
}

export function TrendingUpIcon({ className = "", size = 24 }: IconProps) {
 return (
 <svg
 width={size}
 height={size}
 viewBox="0 0 24 24"
 fill="none"
 stroke="currentColor"
 strokeWidth="2"
 strokeLinecap="round"
 strokeLinejoin="round"
 className={className}
 >
 <polyline points="22 7 13.5 15.5 8.5 10.5 2 17" />
 <polyline points="16 7 22 7 22 13" />
 </svg>
 );
}

export function ExternalLinkIcon({ className = "", size = 24 }: IconProps) {
 return (
 <svg
 width={size}
 height={size}
 viewBox="0 0 24 24"
 fill="none"
 stroke="currentColor"
 strokeWidth="2"
 strokeLinecap="round"
 strokeLinejoin="round"
 className={className}
 >
 <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6" />
 <polyline points="15 3 21 3 21 9" />
 <line x1="10" y1="14" x2="21" y2="3" />
 </svg>
 );
}

export function HomeIcon({ className = "", size = 24 }: IconProps) {
 return (
 <svg
 width={size}
 height={size}
 viewBox="0 0 24 24"
 fill="none"
 stroke="currentColor"
 strokeWidth="2"
 strokeLinecap="round"
 strokeLinejoin="round"
 className={className}
 >
 <path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z" />
 <polyline points="9 22 9 12 15 12 15 22" />
 </svg>
 );
}

export function CopyIcon({ className = "", size = 24 }: IconProps) {
 return (
 <svg
 width={size}
 height={size}
 viewBox="0 0 24 24"
 fill="none"
 stroke="currentColor"
 strokeWidth="2"
 strokeLinecap="round"
 strokeLinejoin="round"
 className={className}
 >
 <rect width="14" height="14" x="8" y="8" rx="2" ry="2" />
 <path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2" />
 </svg>
 );
}

export function RefreshCwIcon({ className = "", size = 24 }: IconProps) {
 return (
 <svg
 width={size}
 height={size}
 viewBox="0 0 24 24"
 fill="none"
 stroke="currentColor"
 strokeWidth="2"
 strokeLinecap="round"
 strokeLinejoin="round"
 className={className}
 >
 <path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8" />
 <path d="M21 3v5h-5" />
 <path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16" />
 <path d="M8 16H3v5" />
 </svg>
 );
}

export function TerminalIcon({ className = "", size = 24 }: IconProps) {
 return (
 <svg
 width={size}
 height={size}
 viewBox="0 0 24 24"
 fill="none"
 stroke="currentColor"
 strokeWidth="2"
 strokeLinecap="round"
 strokeLinejoin="round"
 className={className}
 >
 <polyline points="4 17 10 11 4 5" />
 <line x1="12" x2="20" y1="19" y2="19" />
 </svg>
 );
}

export function ChevronDownIcon({ className = "", size = 24 }: IconProps) {
 return (
 <svg
 width={size}
 height={size}
 viewBox="0 0 24 24"
 fill="none"
 stroke="currentColor"
 strokeWidth="2"
 strokeLinecap="round"
 strokeLinejoin="round"
 className={className}
 >
 <polyline points="6 9 12 15 18 9" />
 </svg>
 );
}

export function ArrowRightIcon({ className = "", size = 24 }: IconProps) {
 return (
 <svg
 width={size}
 height={size}
 viewBox="0 0 24 24"
 fill="none"
 stroke="currentColor"
 strokeWidth="2"
 strokeLinecap="round"
 strokeLinejoin="round"
 className={className}
 >
 <line x1="5" y1="12" x2="19" y2="12" />
 <polyline points="12 5 19 12 12 19" />
 </svg>
 );
}

export function CpuIcon({ className = "", size = 24 }: IconProps) {
 return (
 <svg
 width={size}
 height={size}
 viewBox="0 0 24 24"
 fill="none"
 stroke="currentColor"
 strokeWidth="2"
 strokeLinecap="round"
 strokeLinejoin="round"
 className={className}
 >
 <rect x="4" y="4" width="16" height="16" rx="2" />
 <rect x="9" y="9" width="6" height="6" />
 <path d="M15 2v2" />
 <path d="M15 20v2" />
 <path d="M2 15h2" />
 <path d="M2 9h2" />
 <path d="M20 15h2" />
 <path d="M20 9h2" />
 <path d="M9 21v2" />
 <path d="M9 1v2" />
 </svg>
 );
}
