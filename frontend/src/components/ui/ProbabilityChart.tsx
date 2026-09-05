import { cn } from "@/lib/utils";

interface DataPoint {
 label: string;
 probability: number;
 color?: string;
}

interface ProbabilityChartProps {
 data: DataPoint[];
 className?: string;
}

function getProbabilityColor(probability: number): string {
 if (probability < 0.33) return "bg-emerald-500";
 if (probability < 0.66) return "bg-amber-500";
 return "bg-red-500";
}

export function ProbabilityChart({ data, className }: ProbabilityChartProps) {
 if (!data || data.length === 0) {
 return (
 <div className={cn("text-sm text-slate-400", className)}>
 No data available.
 </div>
 );
 }

 return (
 <div className={cn("w-full space-y-3", className)}>
 {data.map((item, index) => {
 const percentage = Math.round(item.probability * 100);
 const barColor = item.color || getProbabilityColor(item.probability);

 return (
 <div key={item.label} className="space-y-1">
 <div className="flex items-center justify-between text-sm">
 <span className="text-slate-300 truncate">{item.label}</span>
 <span className="text-slate-400 tabular-nums">{percentage}%</span>
 </div>
 <div className="h-2 w-full overflow-hidden rounded-full bg-slate-800">
 <div
 className={cn(
 "h-full rounded-full transition-all duration-700 ease-out",
 barColor
 )}
 style={{ width: `${percentage}%` }}
 />
 </div>
 </div>
 );
 })}
 </div>
 );
}
