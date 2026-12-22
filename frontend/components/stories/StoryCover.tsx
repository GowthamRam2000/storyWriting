"use client";

import { useState } from "react";
import Image from "next/image";
import { canOptimiseImage, coverFile } from "@/lib/stories";

/**
 * A story's cover, filling its parent. Uses the small copies made by
 * scripts/make-covers.mjs; a story published since then falls back to having
 * its full painting resized on request, which is slow the first time.
 */
export function StoryCover({
  src,
  sizes,
  className,
  onError,
}: {
  src: string;
  sizes: string;
  className?: string;
  onError: () => void;
}) {
  const file = coverFile(src);
  const [missing, setMissing] = useState<string | null>(null);
  const shared = { fill: true, draggable: false, sizes, className } as const;

  if (file && missing !== file) {
    return (
      <Image
        key={file}
        {...shared}
        alt=""
        src={file}
        loader={({ width }) => `${file}-${width <= 640 ? 640 : 960}.webp`}
        onError={() => setMissing(file)}
      />
    );
  }
  return <Image key={src} {...shared} alt="" src={src} unoptimized={!canOptimiseImage(src)} onError={onError} />;
}
