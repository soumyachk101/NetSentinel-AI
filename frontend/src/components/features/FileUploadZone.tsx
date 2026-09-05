"use client";

import { type DragEvent, type ChangeEvent, useState, useRef } from "react";
import { ScanIcon, AlertIcon, XIcon, UploadIcon } from "@/lib/icons";
import { cn } from "@/lib/utils";

const ACCEPTED_TYPES = [".pcap", ".pcapng", ".csv", ".log"];

export default function FileUploadZone({
 onFileSelect,
 accept = ACCEPTED_TYPES,
 currentFile,
 disabled = false,
}: {
 onFileSelect: (file: File | null) => void;
 accept?: string[];
 currentFile?: File | null;
 disabled?: boolean;
}) {
 const [dragOver, setDragOver] = useState(false);
 const inputRef = useRef<HTMLInputElement>(null);

 function validate(file: File) {
 const ext = "." + file.name.split(".").pop()?.toLowerCase();
 if (accept.length && !accept.includes(ext)) {
 alert(`Unsupported file type. Accepted: ${accept.join(", ")}`);
 return false;
 }
 if (file.size > 500 * 1024 * 1024) {
 alert("File exceeds 500MB limit.");
 return false;
 }
 return true;
 }

 function onFileChange(e: ChangeEvent<HTMLInputElement>) {
 const f = e.target.files?.[0];
 if (!f) return;
 if (validate(f)) onFileSelect(f);
 }

 function onDrop(e: DragEvent<HTMLDivElement>) {
 e.preventDefault();
 setDragOver(false);
 const f = e.dataTransfer.files?.[0];
 if (f && validate(f)) onFileSelect(f);
 }

 function onRemove() {
 onFileSelect(null);
 if (inputRef.current) inputRef.current.value = "";
 }

 return (
 <div
 className={cn(
 "relative rounded-xl border-2 border-dashed transition-all duration-200 cursor-pointer group",
 dragOver
 ? "border-cyan-500 bg-cyan-500/5 scale-[1.01]"
 : "border-slate-700 hover:border-slate-600 bg-slate-900/50",
 disabled && "opacity-50 cursor-not-allowed"
 )}
 onDragOver={(e) => { e.preventDefault(); if (!disabled) setDragOver(true); }}
 onDragLeave={() => setDragOver(false)}
 onDrop={onDrop}
 onClick={() => !disabled && inputRef.current?.click()}
 >
 <input
 ref={inputRef}
 type="file"
 accept={accept.join(",")}
 className="hidden"
 onChange={onFileChange}
 disabled={disabled}
 />

 <div className="flex flex-col items-center justify-center py-10 px-4 text-center">
 {!currentFile ? (
 <>
 <div className="mb-4 p-3 rounded-full bg-slate-800/80 border border-slate-700 group-hover:border-cyan-500/30 transition-colors">
 <UploadIcon className="w-8 h-8 text-slate-400 group-hover:text-cyan-400 transition-colors" />
 </div>
 <p className="text-sm font-medium text-slate-300 mb-1">
 Drop your network capture here
 </p>
 <p className="text-xs text-slate-500 mb-3">
 or click to browse files
 </p>
 <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-slate-800 border border-slate-700 text-xs text-slate-400">
 <span className="w-1.5 h-1.5 rounded-full bg-cyan-500" />
 {accept.join(", ").toUpperCase()}
 </span>
 </>
 ) : (
 <div className="flex items-center gap-4 w-full">
 <div className="p-2.5 rounded-lg bg-cyan-500/10 border border-cyan-500/20">
 <ScanIcon className="w-6 h-6 text-cyan-400" />
 </div>
 <div className="flex-1 text-left min-w-0">
 <p className="text-sm font-medium text-slate-200 truncate">{currentFile.name}</p>
 <p className="text-xs text-slate-500">{(currentFile.size / (1024 * 1024)).toFixed(2)} MB</p>
 </div>
 <button
 type="button"
 onClick={(e) => { e.stopPropagation(); onRemove(); }}
 className="p-2 rounded-lg hover:bg-slate-800 text-slate-400 hover:text-red-400 transition-colors"
 >
 <XIcon className="w-4 h-4" />
 </button>
 </div>
 )}
 </div>
 </div>
 );
}
