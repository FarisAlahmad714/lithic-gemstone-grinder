import type { Metadata } from "next";
import "./globals.css";
import "./grinder-lab.css";

export const metadata: Metadata = {
  title: "Lithic — Gemstone Grinder Lab",
  description: "Interactive Three.js study of the C, D, and E gemstone grinder concepts.",
  icons: {
    icon: "/grinder-mark.svg",
    shortcut: "/grinder-mark.svg",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
