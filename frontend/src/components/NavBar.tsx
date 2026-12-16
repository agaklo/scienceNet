"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Suspense } from "react";

const LINKS = [
  { href: "/", label: "Wyszukiwarka" },
  { href: "/kolekcja", label: "Kolekcja" },
  { href: "/dodaj", label: "Dodaj zdjęcie" },
];

function NavLinks({ active }: { active: string | null }) {
  return LINKS.map((link) => (
    <Link key={link.href} href={link.href} className={active === link.href ? "nav-link active" : "nav-link"}>
      {link.label}
    </Link>
  ));
}

function ActiveNavLinks() {
  return <NavLinks active={usePathname()} />;
}

/** Nawigacja SPA: next/link zmienia widok bez przeładowania strony. */
export default function NavBar() {
  return (
    <nav className="nav">
      <Link href="/" className="logo">
        ScienceNet
      </Link>
      {/* adres jest znany dopiero w przeglądarce – do tego czasu linki bez podświetlenia */}
      <Suspense fallback={<NavLinks active={null} />}>
        <ActiveNavLinks />
      </Suspense>
    </nav>
  );
}
