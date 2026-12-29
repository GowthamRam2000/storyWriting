import { cn } from "@/lib/utils";
import { Said } from "@/components/ui/Said";

/**
 * Loading indicator: three gold leaves lifting in turn (gold is progress). Says what is loading
 * in plain words; reduced-motion users get the static leaves via globals.css.
 */
export function LeafLoader({ label, className, onDark = false }: { label: string; className?: string; onDark?: boolean }) {
  return (
    <div role="status" className={cn("flex flex-col items-center gap-4 py-10", className)}>
      <div className="flex flex-col gap-1.5" aria-hidden>
        {[0, 1, 2].map((i) => (
          <span
            key={i}
            className="block h-2.5 w-24 rounded-full bg-turmeric shadow-[0_0_18px_-4px_rgba(255,182,39,0.6)] animate-[leaf-lift_1.2s_ease-in-out_infinite]"
            style={{ animationDelay: `${i * 0.15}s`, opacity: 0.95 - i * 0.28 }}
          />
        ))}
      </div>
      <p className={cn("text-[0.95rem] font-medium", onDark ? "text-on-dark-soft" : "text-ink-soft")}><Said>{label}</Said></p>
    </div>
  );
}
