import type { Metadata } from "next";

export const SITE_NAME = "Tales of Indian Empires";
/** The home page in a tab or a search result, where the name alone does not say what is here. */
export const HOME_TITLE = "Tales of Indian Empires: illustrated historical fiction";
export const SITE_LINE =
  "Illustrated historical fiction from two and a half thousand years of India's past, for readers of all ages.";
const SITE_ART = "/images/capitals/vijayanagara-empire.jpg";

/** The address readers use. Unset in development, where no page claims a permanent one. */
export const SITE_URL: URL | null = (() => {
  try {
    const url = new URL(process.env.NEXT_PUBLIC_APP_URL ?? "");
    return url.protocol === "https:" ? url : null;
  } catch {
    return null;
  }
})();

/** What a page is called in a tab, a search result and a shared link. */
export function pageMeta({
  title,
  description = SITE_LINE,
  path,
  image = SITE_ART,
}: {
  /** Leave out on the home page, which has HOME_TITLE. */
  title?: string;
  description?: string;
  path: string;
  image?: string;
}): Metadata {
  const heading = title ?? HOME_TITLE;
  // Shared links need whole addresses, so without a known site there is no picture.
  const images = SITE_URL ? [image] : undefined;
  return {
    ...(title ? { title } : {}),
    description,
    openGraph: { title: heading, description, siteName: SITE_NAME, locale: "en_IN", type: "website", url: SITE_URL ? path : undefined, images },
    twitter: { card: "summary_large_image", title: heading, description, images },
    alternates: SITE_URL ? { canonical: path } : undefined,
  };
}
