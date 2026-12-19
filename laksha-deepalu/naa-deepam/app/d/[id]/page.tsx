import { notFound } from "next/navigation";
import type { Metadata } from "next";
import Experience from "@/components/Experience";
import { getDedication, stats, episode } from "@/lib/store";
import { dedicationLine } from "@/lib/relations";

export const dynamic = "force-dynamic";

export async function generateMetadata({ params }: { params: Promise<{ id: string }> }): Promise<Metadata> {
  const d = await getDedication((await params).id);
  const line = d ? dedicationLine(d.relation, d.name) : "లక్ష దీపాలు";
  return { title: `${line} 🪔 · లక్ష దీపాలు`, openGraph: { title: `${line} 🪔`, description: "లక్ష దీపాల్లో… ఒకటి మా పేరుతో. కన్నె స్వామి యాత్ర · గుడి కథలు", images: ["/og.jpg"] } };
}

export default async function DedicationPage({ params }: { params: Promise<{ id: string }> }) {
  const d = await getDedication((await params).id);
  if (!d) notFound();
  return <Experience initialStats={await stats()} viewDedication={{ id: d.id, relation: d.relation, name: d.name, town: d.town ?? null, lamp_rank: d.lamp_rank }} episode={await episode()} />;
}
