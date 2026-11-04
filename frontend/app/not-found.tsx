import Link from "next/link";
import { buttonVariants } from "@/components/ui/button";
import { StatusBand } from "@/components/legal/StatusBand";

export const metadata = { title: "Page not found" };

export default function NotFound() {
  return (
    <StatusBand
      title="This page isn't in the library."
      actions={
        <>
          <Link href="/empires/" className={buttonVariants({ variant: "primary", size: "lg" })}>
            Browse the library
          </Link>
          <Link href="/" className={buttonVariants({ variant: "outline-dark", size: "lg" })}>
            Home
          </Link>
        </>
      }
    >
      <p>The link may be old or mistyped. Every empire and story can be found from the library.</p>
    </StatusBand>
  );
}
