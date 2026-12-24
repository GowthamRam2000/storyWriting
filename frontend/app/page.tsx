import { HomeScreen } from "@/components/home/HomeScreen";
import { pageMeta } from "@/lib/site";

export const metadata = pageMeta({ path: "/" });

export default function HomePage() {
  return <HomeScreen />;
}
