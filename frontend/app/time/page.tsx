import { TimeTravel } from "@/components/time/TimeTravel";
import { pageMeta } from "@/lib/site";

export const metadata = pageMeta({
  title: "Travel through time",
  description: "Scroll through twenty-five centuries of India and watch its empires rise, spread and fade on a living map.",
  path: "/time/",
});

export default function TimePage() {
  return <TimeTravel />;
}
