import "./globals.css";
import type { Metadata, Viewport } from "next";

export const metadata: Metadata = {
  metadataBase: new URL(process.env.NEXT_PUBLIC_SITE_URL || (process.env.VERCEL_PROJECT_PRODUCTION_URL ? `https://${process.env.VERCEL_PROJECT_PRODUCTION_URL}` : "http://localhost:3005")),
  title: "లక్ష దీపాలు · కన్నె స్వామి యాత్ర",
  description: "లక్ష దీపాల్లో… ఒకటి మీ పేరుతో. మీకిష్టమైన వారి కోసం కన్నె స్వామి దారిలో ఒక వర్చువల్ దీపం వెలిగించండి.",
  openGraph: { title: "లక్ష దీపాల్లో… ఒకటి మీ పేరుతో", description: "కన్నె స్వామి యాత్ర · గుడి కథలు", images: ["/og.jpg"] },
};
export const viewport: Viewport = { width: "device-width", initialScale: 1, maximumScale: 1, themeColor: "#05070d" };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="te">
      <body>{children}</body>
    </html>
  );
}
