import Link from "next/link";
import { Compass } from "lucide-react";
import { cn } from "@/lib/utils";
import { buttonVariants } from "@/components/ui/button";
import { StatusBand } from "@/components/legal/StatusBand";

export const metadata = { title: "Page not found" };

export default function NotFound() {
  return (
    <StatusBand
      kicker="Error 404 · Page not found"
      image="/images/capitals/hoysala-empire.jpg"
      title="This page isn't in the library."
      actions={
        <>
          <Link href="/empires/" className={buttonVariants({ variant: "primary", size: "lg" })}>
            <Compass className="size-5" aria-hidden />
            Browse the library
          </Link>
          <Link href="/" className={cn(buttonVariants({ variant: "outline-dark", size: "lg" }), "bg-indigo-night/45 backdrop-blur-sm")}>
            Home
          </Link>
        </>
      }
    >
      <p>The link may be old or mistyped. Every empire and story can be found from the library.</p>
    </StatusBand>
  );
}
