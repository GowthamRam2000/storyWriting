"use client";

import { useMemo } from "react";
import { useLiveEmpires } from "@/hooks/useLiveEmpires";
import { byEra } from "@/lib/empires";
import { EmpireStage } from "@/components/home/EmpireStage";
import { FeaturedStories } from "@/components/home/FeaturedStories";
import { HowItsMade } from "@/components/home/HowItsMade";
import { EraPicker } from "@/components/home/EraPicker";

export default function HomePage() {
  const { empires } = useLiveEmpires();
  const ordered = useMemo(() => byEra(empires), [empires]);

  return (
    <main className="flex-1">
      <EmpireStage empires={ordered} />
      <FeaturedStories empires={ordered} />
      <HowItsMade />
      <EraPicker empires={ordered} />
    </main>
  );
}
