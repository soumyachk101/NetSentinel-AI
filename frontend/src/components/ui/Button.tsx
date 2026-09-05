import { forwardRef } from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const buttonVariants = cva(
 "inline-flex items-center justify-center whitespace-nowrap rounded-md text-sm font-medium transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-cyan-500 disabled:pointer-events-none disabled:opacity-50",
 {
 variants: {
 variant: {
 default:
 "bg-cyan-600 text-white shadow hover:bg-cyan-500",
 destructive:
 "bg-red-600 text-white shadow-sm hover:bg-red-500",
 outline:
 "border border-slate-700 bg-slate-900 shadow-sm hover:bg-slate-800 hover:text-slate-100",
 ghost:
 "hover:bg-slate-800 hover:text-slate-100",
 cyber:
 "bg-cyan-600 text-white shadow-[0_0_15px_rgba(6,182,212,0.4)] hover:bg-cyan-500 hover:shadow-[0_0_25px_rgba(6,182,212,0.6)]",
 },
 size: {
 sm: "h-8 px-3 text-xs",
 md: "h-9 px-4 py-2",
 lg: "h-10 px-8 text-base",
 },
 },
 defaultVariants: {
 variant: "default",
 size: "md",
 },
 }
);

export interface ButtonProps
 extends React.ButtonHTMLAttributes<HTMLButtonElement>,
 VariantProps<typeof buttonVariants> {
 loading?: boolean;
}

const Button = forwardRef<HTMLButtonElement, ButtonProps>(
 ({ className, variant, size, loading, children, disabled, ...props }, ref) => {
 return (
 <button
 className={cn(buttonVariants({ variant, size, className }))}
 ref={ref}
 disabled={disabled || loading}
 {...props}
 >
 {loading && (
 <span className="mr-2 inline-block h-4 w-4 animate-spin rounded-full border-2 border-current border-t-transparent" />
 )}
 {children}
 </button>
 );
 }
);
Button.displayName = "Button";

export { Button, buttonVariants };
