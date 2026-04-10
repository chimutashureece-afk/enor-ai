import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "EnorAI Safety Gateway",
  description: "Healthcare AI safety and interoperability gateway",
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

