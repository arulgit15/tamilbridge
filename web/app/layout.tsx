import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "TamilBridge — Learn Real Spoken Tamil From Your Own Language",
  description:
    "Practical spoken Tamil lessons taught naturally in English, Malay, French, German, Japanese, Korean, and Sinhala.",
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
