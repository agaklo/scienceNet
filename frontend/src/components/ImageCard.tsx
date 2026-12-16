import Link from "next/link";

import LazyImage from "@/components/LazyImage";
import type { ImageItem } from "@/lib/api";

export default function ImageCard({ image }: { image: ImageItem }) {
  return (
    <Link href={`/zdjecie/${image.id}`} className="card">
      <LazyImage sources={[image.thumb_url, image.image_url]} alt={image.title} className="card-image" />
      <span className="card-title">{image.title_pl ?? image.title}</span>
      <span className={`badge badge-${image.source}`}>{image.source === "nasa" ? "NASA" : "Moje"}</span>
    </Link>
  );
}
