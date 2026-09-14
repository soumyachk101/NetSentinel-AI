"use client";

import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
 return twMerge(clsx(inputs));
}

export function formatBytes(bytes: number): string {
 if (bytes === 0) return "0 Bytes";
 const k = 1024;
 const sizes = ["Bytes", "KB", "MB", "GB"];
 const i = Math.floor(Math.log(bytes) / Math.log(k));
 return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + " " + sizes[i];
}

export function formatPercent(value: number): string {
 return (value * 100).toFixed(1) + "%";
}

export function formatDate(date: string | Date): string {
 const d = new Date(date);
 return d.toLocaleDateString("en-US", {
 year: "numeric",
 month: "short",
 day: "numeric",
 hour: "2-digit",
 minute: "2-digit",
 });
}

export function truncate(str: string, len: number): string {
 if (str.length <= len) return str;
 return str.slice(0, len) + "...";
}
