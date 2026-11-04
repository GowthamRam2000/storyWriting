import { cn } from "@/lib/utils";

/**
 * Loading indicator: three palm leaves lifting in turn. Says what is loading
 * in plain words; reduced-motion users get the static leaves via globals.css.
 */
export function LeafLoader({ label, className, onDark = false }: { label: string; className?: string; onDark?: boolean }) {
  return (
    <div role="status" className={cn("flex flex-col items-center gap-4 py-10", className)}>
      <div className="flex flex-col gap-1.5" aria-hidden>
        {[0, 1, 2].map((i) => (
          <span
            key={i}
            className={cn("block h-2.5 w-24 rounded-full animate-[leaf-lift_1.2s_ease-in-out_infinite]", onDark ? "bg-palm" : "bg-palm/90")}
            style={{ animationDelay: `${i * 0.15}s`, opacity: 1 - i * 0.22 }}
          />
        ))}
      </div>
      <p className={cn("text-[0.95rem] font-medium", onDark ? "text-on-dark-soft" : "text-ink-soft")}>{label}</p>
    </div>
  );
}
