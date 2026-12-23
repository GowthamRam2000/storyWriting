import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { preload } from "react-dom";
import { EmpireScreen } from "@/components/empires/EmpireScreen";
import { apiUrl } from "@/lib/backend-url";
import { empires } from "@/lib/empires";
import { pageMeta } from "@/lib/site";

type Props = { params: Promise<{ empireId: string }> };

export function generateStaticParams() {
  return empires.map((e) => ({ empireId: e.id }));
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { empireId } = await params;
  const empire = empires.find((e) => e.id === empireId);
  if (!empire) return {};
  return pageMeta({
    title: `${empire.name} stories`,
    description: `Stories from the ${empire.name}, ${empire.timePeriod}. ${empire.description}`,
    path: `/empires/${empire.id}/`,
    image: empire.imageUrl,
  });
}

export default async function EmpirePage({ params }: Props) {
  const { empireId } = await params;
  const empire = empires.find((e) => e.id === empireId);
  if (!empire) notFound();
  // Asked for with the page itself, not after its scripts have run.
  preload(apiUrl(`/empires/${empireId}?summary=true`), { as: "fetch", crossOrigin: "anonymous" });
  return <EmpireScreen empire={empire} />;
}
