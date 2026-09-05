"use client";

import { type ReactNode, useState, useCallback, useRef } from "react";
import { cn } from "@/lib/utils";

interface FileUploadProps {
 onFileSelect: (file: File) => void;
 onFileRemove?: () => void;
 accept?: string[];
 maxSizeMB?: number;
 selectedFile: File | null;
 className?: string;
 children?: ReactNode;
}

const ACCEPTED_EXTENSIONS: Record<string, string[]> = {
 "application/json": [".json"],
 "text/plain": [".txt", ".log"],
 "text/csv": [".csv"],
 "application/octet-stream": [".pcap", ".cap"],
};

export function FileUpload({
 onFileSelect,
 onFileRemove,
 accept = [".json", ".csv", ".txt", ".log"],
 maxSizeMB = 50,
 selectedFile,
 className,
 children,
}: FileUploadProps) {
 const [isDragging, setIsDragging] = useState(false);
 const [error, setError] = useState<string | null>(null);
 const inputRef = useRef<HTMLInputElement>(null);

 const validateFile = useCallback(
 (file: File): string | null => {
 if (maxSizeMB && file.size > maxSizeMB * 1024 * 1024) {
 return `File exceeds ${maxSizeMB}MB size limit`;
 }

 const fileExt = "." + file.name.split(".").pop()?.toLowerCase();
 const accepted = accept.some((ext) =>
 ext.toLowerCase() === fileExt
 );
 if (!accepted) {
 return `File type not accepted. Allowed: ${accept.join(", ")}`;
 }

 return null;
 },
 [accept, maxSizeMB]
 );

 const handleFile = useCallback(
 (file: File) => {
 setError(null);
 const validationError = validateFile(file);
 if (validationError) {
 setError(validationError);
 return;
 }
 onFileSelect(file);
 },
 [validateFile, onFileSelect]
 );

 const handleDragOver = useCallback((e: React.DragEvent) => {
 e.preventDefault();
 e.stopPropagation();
 setIsDragging(true);
 }, []);

 const handleDragLeave = useCallback((e: React.DragEvent) => {
 e.preventDefault();
 e.stopPropagation();
 setIsDragging(false);
 }, []);

 const handleDrop = useCallback(
 (e: React.DragEvent) => {
 e.preventDefault();
 e.stopPropagation();
 setIsDragging(false);

 const files = e.dataTransfer.files;
 if (files && files.length > 0) {
 handleFile(files[0]);
 }
 },
 [handleFile]
 );

 const handleInputChange = useCallback(
 (e: React.ChangeEvent<HTMLInputElement>) => {
 const files = e.target.files;
 if (files && files.length > 0) {
 handleFile(files[0]);
 }
 // Reset input so the same file can be re-selected
 if (inputRef.current) {
 inputRef.current.value = "";
 }
 },
 [handleFile]
 );

 const handleRemove = useCallback(
 (e: React.MouseEvent) => {
 e.stopPropagation();
 setError(null);
 onFileRemove?.();
 },
 [onFileRemove]
 );

 const formatSize = (bytes: number): string => {
 if (bytes < 1024) return `${bytes} B`;
 if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
 return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
 };

 return (
 <div className={cn("w-full", className)}>
 <div
 role="button"
 tabIndex={0}
 onClick={() => inputRef.current?.click()}
 onKeyDown={(e) => {
 if (e.key === "Enter" || e.key === " ") {
 e.preventDefault();
 inputRef.current?.click();
 }
 }}
 onDragOver={handleDragOver}
 onDragLeave={handleDragLeave}
 onDrop={handleDrop}
 className={cn(
 "relative flex cursor-pointer flex-col items-center justify-center rounded-lg border-2 border-dashed p-6 transition-all duration-200 outline-none focus-visible:ring-2 focus-visible:ring-cyan-500 focus-visible:ring-offset-2 focus-visible:ring-offset-slate-900",
 isDragging
 ? "border-cyan-400 bg-cyan-500/10 scale-[1.02]"
 : "border-slate-700 bg-slate-800/50 hover:border-slate-600 hover:bg-slate-800",
 selectedFile && "border-emerald-500/50 bg-emerald-500/5"
 )}
 >
 <input
 ref={inputRef}
 type="file"
 accept={accept.join(",")}
 onChange={handleInputChange}
 className="hidden"
 aria-label="File upload"
 />

 {selectedFile ? (
 <div className="flex w-full items-center justify-between gap-3">
 <div className="flex items-center gap-3 min-w-0">
 <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-md bg-slate-800 border border-slate-700">
 <svg
 className="h-5 w-5 text-cyan-400"
 fill="none"
 viewBox="0 0 24 24"
 stroke="currentColor"
 strokeWidth={1.5}
 >
 <path
 strokeLinecap="round"
 strokeLinejoin="round"
 d="M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m.75 12l3 3m0 0l3-3m-3 3v-6m-1.5-9H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z"
 />
 </svg>
 </div>
 <div className="min-w-0">
 <p className="text-sm font-medium text-slate-100 truncate">
 {selectedFile.name}
 </p>
 <p className="text-xs text-slate-400">
 {formatSize(selectedFile.size)}
 </p>
 </div>
 </div>
 <button
 type="button"
 onClick={handleRemove}
 className="shrink-0 rounded-md p-1.5 text-slate-400 hover:text-red-400 hover:bg-slate-700/50 transition-colors"
 aria-label={`Remove ${selectedFile.name}`}
 >
 <svg
 className="h-4 w-4"
 fill="none"
 viewBox="0 0 24 24"
 stroke="currentColor"
 strokeWidth={2}
 >
 <path
 strokeLinecap="round"
 strokeLinejoin="round"
 d="M6 18L18 6M6 6l12 12"
 />
 </svg>
 </button>
 </div>
 ) : (
 <div className="flex flex-col items-center gap-2">
 <div className="flex h-10 w-10 items-center justify-center rounded-full bg-slate-800 border border-slate-700">
 <svg
 className="h-5 w-5 text-slate-400"
 fill="none"
 viewBox="0 0 24 24"
 stroke="currentColor"
 strokeWidth={1.5}
 >
 <path
 strokeLinecap="round"
 strokeLinejoin="round"
 d="M3 16.5v2.25A2.25 2.25 0 005.25 21h13.5A2.25 2.25 0 0021 18.75V16.5m-13.5-9L12 3m0 0l4.5 4.5M12 3v13.5"
 />
 </svg>
 </div>
 <div className="text-center">
 <p className="text-sm font-medium text-slate-300">
 {children || (
 <>
 Drop files here or{" "}
 <span className="text-cyan-400 underline underline-offset-2">
 browse
 </span>
 </>
 )}
 </p>
 <p className="text-xs text-slate-500 mt-1">
 {accept.join(", ")} up to {maxSizeMB}MB
 </p>
 </div>
 </div>
 )}
 </div>

 {error && (
 <p className="mt-2 text-xs text-red-400" role="alert">
 {error}
 </p>
 )}
 </div>
 );
}
