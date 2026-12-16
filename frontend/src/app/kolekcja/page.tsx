import type { Metadata } from "next";

import CollectionView from "@/components/CollectionView";

export const metadata: Metadata = { title: "Kolekcja – ScienceNet" };

export default function CollectionPage() {
  return (
    <>
      <h1>Kolekcja</h1>
      <CollectionView />
    </>
  );
}
