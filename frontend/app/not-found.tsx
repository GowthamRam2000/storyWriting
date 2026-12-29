import Link from "next/link";
import { Compass } from "lucide-react";
import { cn } from "@/lib/utils";
import { buttonVariants } from "@/components/ui/button";
import { Said } from "@/components/ui/Said";
import { StatusBand } from "@/components/legal/StatusBand";

export const metadata = { title: "Page not found" };

export default function NotFound() {
  return (
    <StatusBand
      kicker={<Said>{"Error 404 · Page not found"}</Said>}
      image="/images/capitals/hoysala-empire.jpg"
      title={<Said>{"This page isn't in the library."}</Said>}
      actions={
        <>
          <Link href="/empires/" className={buttonVariants({ variant: "primary", size: "lg" })}>
            <Compass className="size-5" aria-hidden />
            <Said>Browse the library</Said>
          </Link>
          <Link href="/" className={cn(buttonVariants({ variant: "outline-dark", size: "lg" }), "bg-indigo-night/45 backdrop-blur-sm")}>
            <Said>Home</Said>
          </Link>
        </>
      }
    >
      <p><Said>The link may be old or mistyped. Every empire and story can be found from the library.</Said></p>
    </StatusBand>
  );
}
