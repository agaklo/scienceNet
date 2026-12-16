import type { Metadata } from "next";
import { Geist } from "next/font/google";

import BackendStatus from "@/components/BackendStatus";
import NavBar from "@/components/NavBar";

import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin", "latin-ext"],
});

export const metadata: Metadata = {
  title: "ScienceNet",
  description: "Wyszukiwarka zdjęć NASA",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="pl" className={geistSans.variable}>
      <body>
        <header className="header">
          <NavBar />
        </header>
        <main className="container">{children}</main>
        <footer className="footer">
          <BackendStatus />
        </footer>
      </body>
    </html>
  );
}
