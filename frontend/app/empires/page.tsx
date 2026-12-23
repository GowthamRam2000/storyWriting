import { LibraryScreen } from "@/components/empires/LibraryScreen";
import { pageMeta } from "@/lib/site";

export const metadata = pageMeta({
  title: "Story library",
  description: "Find a story by its title, its empire or its region.",
  path: "/empires/",
});

export default function LibraryPage() {
  return <LibraryScreen />;
}
