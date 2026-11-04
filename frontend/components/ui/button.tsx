import { Button as ButtonPrimitive } from "@base-ui/react/button"
import { cva, type VariantProps } from "class-variance-authority"

import { cn } from "@/lib/utils"

// Apply buttonVariants() to a <Link> for navigation that should look like a
// button; use <Button> only for actions. Colour roles follow DESIGN.md:
// turmeric is a fill under ink text, never text on a light ground.
const buttonVariants = cva(
  "inline-flex shrink-0 items-center justify-center gap-2 rounded-[var(--radius-control)] font-semibold whitespace-nowrap select-none transition-[background-color,border-color,color,box-shadow] duration-150 active:translate-y-px disabled:pointer-events-none disabled:opacity-50 aria-disabled:pointer-events-none aria-disabled:opacity-50 [&_svg]:pointer-events-none [&_svg]:shrink-0 [&_svg:not([class*='size-'])]:size-[1.1em]",
  {
    variants: {
      variant: {
        primary:
          "bg-turmeric text-ink shadow-[inset_0_-2px_0_rgba(26,33,80,0.16)] hover:bg-[#F6B843]",
        indigo: "bg-indigo text-on-dark hover:bg-indigo-raised",
        outline: "border border-line bg-paper text-ink hover:border-ink-faint hover:bg-limewash",
        ghost: "text-ink hover:bg-limewash-deep",
        "outline-dark": "border border-white/25 text-on-dark hover:border-white/45 hover:bg-white/10",
        "ghost-dark": "text-on-dark hover:bg-white/10",
        danger: "bg-madder text-white hover:bg-[#922A23]",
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
