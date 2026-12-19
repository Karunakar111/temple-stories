import Experience from "@/components/Experience";
import { stats, episode } from "@/lib/store";

export const dynamic = "force-dynamic";

export default async function Home() {
  return <Experience initialStats={await stats()} episode={await episode()} />;
}
