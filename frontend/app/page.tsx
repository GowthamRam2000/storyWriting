"use client";

import { useMemo } from "react";
import { useLiveEmpires } from "@/hooks/useLiveEmpires";
import { byEra } from "@/lib/empires";
import { HomeHero } from "@/components/home/HomeHero";
import { TimelineFrieze } from "@/components/home/TimelineFrieze";
import { FeaturedStories } from "@/components/home/FeaturedStories";
import { HowItsMade } from "@/components/home/HowItsMade";
import { EraPicker } from "@/components/home/EraPicker";

export default function HomePage() {
  const { empires } = useLiveEmpires();
  const ordered = useMemo(() => byEra(empires), [empires]);

  return (
    <main className="flex-1">
      <div className="on-dark overflow-x-clip bg-indigo text-on-dark">
        <HomeHero />
        <TimelineFrieze empires={ordered} />
        <div className="blockprint-edge" aria-hidden />
      </div>
      <FeaturedStories empires={ordered} />
      <HowItsMade />
      <EraPicker empires={ordered} />
    </main>
  );
}
