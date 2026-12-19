import Experience from "@/components/Experience";
import { stats } from "@/lib/store";

export const dynamic = "force-dynamic";

export default async function Home() {
  return <Experience initialStats={await stats()} />;
}
