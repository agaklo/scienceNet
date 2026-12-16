/** Komunikacja z backendem FastAPI. */

/** Adres backendu (z pliku .env.local). */
export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type ImageSource = "nasa" | "user";

export interface ImageItem {
  id: number;
  nasa_id: string | null;
  title: string;
  description: string | null;
  date_created: string | null;
  center: string | null;
  keywords: string[];
  thumb_url: string | null;
  image_url: string | null;
  /** Tłumaczenie maszynowe na polski (null = jeszcze nie przetłumaczono). */
  title_pl: string | null;
  description_pl: string | null;
  source: ImageSource;
  created_at: string;
  updated_at: string;
}

/** Dane z formularza dodawania / edycji. */
export interface ImageInput {
  title: string;
  description: string | null;
  date_created: string | null;
  center: string | null;
  keywords: string[];
  thumb_url: string | null;
  image_url: string | null;
}

export interface ImagePage {
  total: number;
  skip: number;
  limit: number;
  items: ImageItem[];
}

export interface SearchMeta {
  query: string;
  source: "database" | "nasa";
  count: number;
}

/** Błąd z backendu z czytelnym komunikatem. */
export class ApiError extends Error {
  status: number;

  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

async function toApiError(response: Response): Promise<ApiError> {
  let message = `Błąd serwera (${response.status})`;
  try {
    const body = await response.json();
    if (typeof body.detail === "string") {
      message = body.detail;
    } else if (Array.isArray(body.detail)) {
      // błędy walidacji FastAPI: [{loc: ["body", "title"], msg: "..."}]
      message = body.detail
        .map((e: { loc?: string[]; msg: string }) => `${e.loc?.at(-1) ?? ""}: ${e.msg}`)
        .join("; ");
    }
  } catch {
    // odpowiedź bez JSON – zostaje komunikat ogólny
  }
  return new ApiError(response.status, message);
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, {
    cache: "no-store",
    ...init,
    // nagłówek tylko przy wysyłaniu danych – zwykły GET nie wymaga wtedy dodatkowego
    // zapytania wstępnego CORS (OPTIONS) przed każdym pobraniem
    headers: init?.body ? { "Content-Type": "application/json", ...init.headers } : init?.headers,
  });
  if (!response.ok) {
    throw await toApiError(response);
  }
  return (response.status === 204 ? undefined : await response.json()) as T;
}

export const getHealth = () => request<{ status: string }>("/api/health");

export function listImages(
  skip: number,
  limit: number,
  source?: ImageSource,
  signal?: AbortSignal,
): Promise<ImagePage> {
  const params = new URLSearchParams({ skip: String(skip), limit: String(limit) });
  if (source) params.set("source", source);
  return request<ImagePage>(`/api/images?${params}`, { signal });
}

export const getImage = (id: number | string, signal?: AbortSignal) =>
  request<ImageItem>(`/api/images/${id}`, { signal });

export const createImage = (data: ImageInput) =>
  request<ImageItem>("/api/images", { method: "POST", body: JSON.stringify(data) });

export const updateImage = (id: number, data: ImageInput) =>
  request<ImageItem>(`/api/images/${id}`, { method: "PUT", body: JSON.stringify(data) });

export const deleteImage = (id: number) =>
  request<void>(`/api/images/${id}`, { method: "DELETE" });

/** Tłumaczy tytuł i opis modelem na backendzie (wynik zapisuje się w bazie). */
export const translateImage = (id: number, signal?: AbortSignal) =>
  request<ImageItem>(`/api/images/${id}/translate`, { method: "POST", signal });

/** Nazwa modelu pokazywana pod tłumaczeniem. */
export const TRANSLATION_MODEL = "Argos Translate (en→pl)";

/**
 * Wyszukiwanie strumieniowe: czyta odpowiedź NDJSON linia po linii
 * i wywołuje onImage dla każdego zdjęcia, gdy tylko dotrze.
 */
export async function searchStream(
  query: string,
  handlers: { onMeta: (meta: SearchMeta) => void; onImage: (image: ImageItem) => void },
  signal?: AbortSignal,
): Promise<void> {
  const response = await fetch(`${API_URL}/api/search/stream?q=${encodeURIComponent(query)}`, {
    signal,
    cache: "no-store",
  });
  if (!response.ok || !response.body) {
    throw await toApiError(response);
  }

  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
  let buffer = "";
  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += value;
    let newline: number;
    while ((newline = buffer.indexOf("\n")) >= 0) {
      const line = buffer.slice(0, newline).trim();
      buffer = buffer.slice(newline + 1);
      if (!line) continue;
      const message = JSON.parse(line);
      if (message.type === "meta") handlers.onMeta(message);
      else if (message.type === "image") handlers.onImage(message.image);
    }
  }
}
