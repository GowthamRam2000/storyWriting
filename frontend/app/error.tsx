"use client";

import { useEffect } from "react";
import Link from "next/link";
import { Button, buttonVariants } from "@/components/ui/button";
import { StatusBand } from "@/components/legal/StatusBand";

export default function ErrorPage({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  useEffect(() => {
    console.error("Page failed to render", error);
  }, [error]);

  return (
    <StatusBand
      title="Something went wrong loading this page."
      actions={
        <>
          <Button size="lg" onClick={reset}>
            Try again
          </Button>
          <Link href="/" className={buttonVariants({ variant: "outline-dark", size: "lg" })}>
            Home
          </Link>
        </>
      }
    >
      <p>It may be a connection problem. Try again, or go back to the home page and pick up from there.</p>
    </StatusBand>
  );
}
