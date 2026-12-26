import type { Metadata } from "next";
import { Inter, Space_Grotesk, IBM_Plex_Mono } from "next/font/google";
import "@/styles/globals.css";
import { WaveBackground } from "@/components/layout/WaveBackground";
import { CustomCursor } from "@/components/layout/CustomCursor";
import { Sidebar } from "@/components/layout/Sidebar";

const inter = Inter({ subsets: ["latin"], variable: "--font-sans" });
const spaceGrotesk = Space_Grotesk({
  subsets: ["latin"],
  variable: "--font-display",
});
const ibmPlexMono = IBM_Plex_Mono({
  weight: ["400", "500", "600"],
  subsets: ["latin"],
  variable: "--font-mono",
});

export const metadata: Metadata = {
  title: "SignalDecay — Global Socioeconomic Early Warning Intelligence",
  description:
    "Research-grade global socioeconomic anomaly detection, change-point monitoring, and early warning intelligence platform.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html
      lang="en"
      className={`${inter.variable} ${spaceGrotesk.variable} ${ibmPlexMono.variable}`}
    >
      <body className="font-sans antialiased selection:bg-sky-400/30 selection:text-white">
        <WaveBackground />
        <CustomCursor />
        <div className="relative z-10 max-w-[1440px] mx-auto px-4 sm:px-6 py-5 flex flex-col gap-6 min-h-screen">
          <Sidebar />
          <main className="flex-1 min-w-0 flex flex-col gap-6 pb-12">{children}</main>
        </div>
      </body>
    </html>
  );
}
