import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "TamilBridge — Learn Real Spoken Tamil in Plain English",
  description:
    "Practical everyday spoken Tamil lessons taught clearly in plain English with Tamil script, phonetics, and respectful regional notes.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen antialiased bg-[#FAF7F2] text-[#161B18]">
        {children}
      </body>
    </html>
  );
}
