import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { EmpireScreen } from "@/components/empires/EmpireScreen";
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
    title: empire.name,
    description: `Stories from the ${empire.name}, ${empire.timePeriod}. ${empire.description}`,
    path: `/empires/${empire.id}/`,
    image: empire.imageUrl,
  });
}

export default async function EmpirePage({ params }: Props) {
  const { empireId } = await params;
  const empire = empires.find((e) => e.id === empireId);
  if (!empire) notFound();
  return <EmpireScreen empire={empire} />;
}
