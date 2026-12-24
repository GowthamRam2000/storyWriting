import type { MetadataRoute } from "next";
import { SITE_URL } from "@/lib/site";

/** Crawlers that gather text to train AI models. Ordinary search stays welcome. */
const AI_TRAINING_BOTS = [
  "GPTBot",
  "ClaudeBot",
  "anthropic-ai",
  "CCBot",
  "Google-Extended",
  "Applebot-Extended",
  "Bytespider",
  "Meta-ExternalAgent",
  "FacebookBot",
  "Amazonbot",
  "cohere-training-data-crawler",
  "Diffbot",
  "omgili",
  "ImagesiftBot",
];

export default function robots(): MetadataRoute.Robots {
  return {
    sitemap: SITE_URL ? new URL("/sitemap.xml", SITE_URL).href : undefined,
    rules: [
      { userAgent: "*", allow: "/", disallow: ["/auth/", "/profile/"] },
      { userAgent: AI_TRAINING_BOTS, disallow: "/" },
    ],
  };
}
