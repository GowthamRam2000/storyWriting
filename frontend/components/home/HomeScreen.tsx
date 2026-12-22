"use client";

import { useMemo } from "react";
import { useLiveEmpires } from "@/hooks/useLiveEmpires";
import { byEra } from "@/lib/empires";
import { Voyage } from "@/components/home/Voyage";

export function HomeScreen() {
  const { empires } = useLiveEmpires();
  const ordered = useMemo(() => byEra(empires), [empires]);

  return (
    <main className="flex-1">
      <Voyage empires={ordered} />
    </main>
  );
}
