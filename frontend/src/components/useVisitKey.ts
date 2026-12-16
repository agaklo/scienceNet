"use client";

import { useLayoutEffect, useState } from "react";

/**
 * Numer „wizyty” na stronie – zmienia się, gdy użytkownik z niej wychodzi.
 *
 * Next.js (cacheComponents) nie usuwa opuszczonej strony, tylko ją ukrywa (React <Activity>)
 * razem z jej stanem. Po powrocie pokazałby więc stare dane, np. usunięte już zdjęcie.
 * Użyte jako `key` komponentu z danymi wymusza świeże pobranie przy każdym powrocie.
 */
export function useVisitKey(): number {
  const [visit, setVisit] = useState(0);
  useLayoutEffect(() => () => setVisit((v) => v + 1), []); // sprzątanie = strona ukryta
  return visit;
}
