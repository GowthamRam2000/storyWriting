import { Button as ButtonPrimitive } from "@base-ui/react/button"
import { cva, type VariantProps } from "class-variance-authority"

import { cn } from "@/lib/utils"

// Apply buttonVariants() to a <Link> for navigation that should look like a
// button; use <Button> only for actions. Colour roles follow DESIGN.md:
// gold is a fill under on-gold text.
const buttonVariants = cva(
  "inline-flex shrink-0 items-center justify-center gap-2 rounded-[var(--radius-control)] font-semibold whitespace-nowrap select-none transition-[background-color,border-color,color,box-shadow,translate,scale] duration-200 ease-page active:scale-[0.97] disabled:pointer-events-none disabled:opacity-50 aria-disabled:pointer-events-none aria-disabled:opacity-50 [&_svg]:pointer-events-none [&_svg]:shrink-0 [&_svg:not([class*='size-'])]:size-[1.1em]",
  {
    variants: {
      variant: {
        primary:
          "sheen bg-turmeric text-on-gold motion-safe:hover:-translate-y-0.5 shadow-[inset_0_-2px_0_rgba(0,0,0,0.18),0_10px_30px_-12px_rgba(255,182,39,0.6)] light:shadow-[inset_0_-2px_0_rgba(0,0,0,0.18)] hover:bg-[#FFC23F] hover:shadow-[inset_0_-2px_0_rgba(0,0,0,0.18),0_16px_30px_-14px_rgba(224,138,0,0.75)]",
        indigo: "bg-indigo text-on-dark hover:bg-indigo-raised",
        outline: "border border-tint/15 bg-tint/[0.04] text-ink hover:border-tint/35 hover:bg-tint/10",
        ghost: "text-ink hover:bg-limewash-deep",
        "outline-dark": "border border-tint/25 text-on-dark hover:border-tint/45 hover:bg-tint/10",
        "ghost-dark": "text-on-dark hover:bg-tint/10",
        danger: "bg-madder text-on-gold hover:bg-[#EA6D62]",
        link: "h-auto px-0 text-ink underline decoration-turmeric decoration-2 underline-offset-4 hover:decoration-ink",
      },
      size: {
        sm: "h-9 px-3.5 text-sm",
        md: "h-11 px-5 text-[0.95rem]",
        lg: "h-14 px-7 text-lg rounded-[0.875rem]",
        icon: "size-11",
        "icon-sm": "size-9",
      },
    },
    compoundVariants: [{ variant: "link", className: "h-auto px-0" }],
    defaultVariants: {
      variant: "primary",
      size: "md",
    },
  }
)

function Button({
  className,
  variant,
  size,
  ...props
}: ButtonPrimitive.Props & VariantProps<typeof buttonVariants>) {
  return (
    <ButtonPrimitive
      data-slot="button"
      className={cn(buttonVariants({ variant, size }), className)}
      {...props}
    />
  )
}

export { Button, buttonVariants }
