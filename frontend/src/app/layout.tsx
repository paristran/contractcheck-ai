import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "@/styles/globals.css";

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-inter",
});

export const metadata: Metadata = {
  title: "ContractCheck AI - Property Contract Analysis",
  description:
    "Upload your Contract of Sale and get an instant AI-powered risk report. Make informed property decisions in minutes.",
  keywords: [
    "contract analysis",
    "property contract",
    "conveyancing",
    "real estate",
    "Australia",
    "AI",
    "risk assessment",
  ],
  openGraph: {
    title: "ContractCheck AI - Property Contract Analysis",
    description:
      "Upload your Contract of Sale and get an instant AI-powered risk report.",
    type: "website",
    locale: "en_AU",
    siteName: "ContractCheck AI",
  },
  twitter: {
    card: "summary_large_image",
    title: "ContractCheck AI",
    description:
      "Upload your Contract of Sale and get an instant AI-powered risk report.",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={inter.variable}>
      <body className="min-h-screen bg-background font-sans antialiased">
        {children}
      </body>
    </html>
  );
}
