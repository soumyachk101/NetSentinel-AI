"use client";

import { type DragEvent, type ChangeEvent, useState, useRef } from "react";
import { ScanIcon, XIcon, UploadIcon } from "@/lib/icons";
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

	function onRemove(e: React.MouseEvent) {
		e.stopPropagation();
		onFileSelect(null);
		if (inputRef.current) inputRef.current.value = "";
	}

	return (
		<div
			className={cn(
				"relative rounded-none border border-dashed transition-all duration-200 cursor-pointer group p-8 text-center",
				dragOver
					? "border-[#c81b1c] bg-[#c81b1c]/10"
					: "border-white/20 hover:border-[#c81b1c]/60 bg-black/60",
				disabled && "opacity-50 pointer-events-none"
			)}
			onDragOver={(e) => {
				e.preventDefault();
				setDragOver(true);
			}}
			onDragLeave={() => setDragOver(false)}
			onDrop={onDrop}
			onClick={() => inputRef.current?.click()}
		>
			<input
				ref={inputRef}
				type="file"
				className="hidden"
				accept={accept.join(",")}
				onChange={onFileChange}
				disabled={disabled}
			/>

			{/* Corner Crosshairs */}
			<div className="absolute top-1 left-1 font-mono text-[9px] text-zinc-600 select-none">+</div>
			<div className="absolute top-1 right-1 font-mono text-[9px] text-zinc-600 select-none">+</div>
			<div className="absolute bottom-1 left-1 font-mono text-[9px] text-zinc-600 select-none">+</div>
			<div className="absolute bottom-1 right-1 font-mono text-[9px] text-zinc-600 select-none">+</div>

			{currentFile ? (
				<div className="flex items-center justify-between p-4 bg-white/[0.04] border border-white/10 text-left">
					<div className="flex items-center gap-3 min-w-0">
						<div className="p-2.5 bg-[#c81b1c]/20 text-[#c81b1c] border border-[#c81b1c]/30">
							<ScanIcon size={20} />
						</div>
						<div className="min-w-0">
							<p className="text-sm font-mono text-white truncate font-medium">
								{currentFile.name}
							</p>
							<p className="text-[11px] font-mono text-zinc-400">
								{(currentFile.size / 1024 / 1024).toFixed(2)} MB &bull; Ready for multi-stage forecast
							</p>
						</div>
					</div>
					<button
						type="button"
						onClick={onRemove}
						className="p-1.5 hover:bg-red-500/20 text-zinc-400 hover:text-red-400 border border-transparent hover:border-red-500/30 transition-colors"
						title="Remove File"
					>
						<XIcon size={16} />
					</button>
				</div>
			) : (
				<div className="space-y-3">
					<div className="w-12 h-12 mx-auto flex items-center justify-center border border-white/20 bg-black text-zinc-300 group-hover:border-[#c81b1c] group-hover:text-[#c81b1c] transition-colors">
						<UploadIcon size={22} />
					</div>
					<div>
						<p className="text-sm font-bold tracking-tight text-white font-['Space_Grotesk',sans-serif] uppercase">
							Drop network capture file here or click to browse
						</p>
						<p className="text-xs font-mono text-zinc-400 mt-1">
							Supports PCAP, PCAPNG, CSV, or Zeek conn.log (Max 500MB)
						</p>
					</div>
					<div className="flex items-center justify-center gap-2 pt-2">
						{ACCEPTED_TYPES.map((t) => (
							<span
								key={t}
								className="px-2 py-0.5 font-mono text-[10px] bg-white/[0.05] border border-white/10 text-zinc-400 uppercase tracking-wider"
							>
								{t}
							</span>
						))}
					</div>
				</div>
			)}
		</div>
	);
}
