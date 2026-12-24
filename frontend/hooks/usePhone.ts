"use client";

import { useMediaQuery } from "@/hooks/useMediaQuery";

/** A phone held upright. The same rule as the `phone:` variant in globals.css. */
export const PHONE_QUERY = "(max-width: 47.99rem) and (orientation: portrait)";

export const usePhone = () => useMediaQuery(PHONE_QUERY);
