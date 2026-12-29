"use client";

import { useSay } from "@/stores/languageStore";

/** Words on a page the server renders, given in the reader's language once it is known. */
export function Said({ children }: { children: string }) {
  return useSay()(children);
}
