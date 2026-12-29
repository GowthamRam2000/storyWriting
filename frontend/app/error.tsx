"use client";

import { useEffect } from "react";
import Link from "next/link";
import { RotateCcw } from "lucide-react";
import { cn } from "@/lib/utils";
import { Button, buttonVariants } from "@/components/ui/button";
import { Said } from "@/components/ui/Said";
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
      kicker={<Said>{"Page error"}</Said>}
      image="/images/capitals/pallava-empire.jpg"
      title={<Said>{"Something went wrong loading this page."}</Said>}
      actions={
        <>
          <Button size="lg" onClick={reset}>
            <RotateCcw className="size-5" aria-hidden />
            <Said>Try again</Said>
          </Button>
          <Link href="/" className={cn(buttonVariants({ variant: "outline-dark", size: "lg" }), "bg-indigo-night/45 backdrop-blur-sm")}>
            <Said>Home</Said>
          </Link>
        </>
      }
    >
      <p><Said>It may be a connection problem. Try again, or go back to the home page and pick up from there.</Said></p>
    </StatusBand>
  );
}
