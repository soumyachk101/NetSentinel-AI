import { forwardRef } from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const buttonVariants = cva(
	"inline-flex items-center justify-center whitespace-nowrap rounded-none text-xs font-semibold uppercase tracking-wider transition-all focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-white disabled:pointer-events-none disabled:opacity-50 font-['Space_Grotesk',sans-serif]",
	{
		variants: {
			variant: {
				default:
					"bg-[#c81b1c] text-white hover:bg-[#b01617] active:bg-[#991314] shadow-sm",
				destructive:
					"bg-red-700 text-white hover:bg-red-600",
				outline:
					"border border-white/20 bg-black/40 text-zinc-200 hover:bg-white/[0.08] hover:border-white/40 hover:text-white",
				ghost:
					"text-zinc-300 hover:bg-white/[0.06] hover:text-white",
				cyber:
					"bg-[#c81b1c] text-white border border-[#c81b1c] hover:bg-[#a51516] shadow-[0_0_20px_rgba(200,27,28,0.35)]",
				subtle:
					"bg-white/[0.06] text-zinc-300 border border-white/10 hover:bg-white/[0.12] hover:text-white",
			},
			size: {
				sm: "h-8 px-3 text-[11px]",
				md: "h-9 px-4 py-2 text-xs",
				lg: "h-11 px-6 text-sm tracking-widest",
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
					<span className="mr-2 inline-block h-3.5 w-3.5 animate-spin border-2 border-current border-t-transparent" />
				)}
				{children}
			</button>
		);
	}
);
Button.displayName = "Button";

export { Button, buttonVariants };
