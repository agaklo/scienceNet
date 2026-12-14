"use client";

import { useEffect, useState } from "react";

import { API_URL, getHealth } from "@/lib/api";

type Status = "checking" | "ok" | "error";

/** Sprawdza w przeglądarce, czy backend odpowiada na /api/health. */
export default function BackendStatus() {
  const [status, setStatus] = useState<Status>("checking");

  useEffect(() => {
    getHealth()
      .then(() => setStatus("ok"))
      .catch(() => setStatus("error"));
  }, []);

  const labels: Record<Status, string> = {
    checking: "Sprawdzam połączenie z backendem…",
    ok: `Backend działa (${API_URL})`,
    error: `Brak połączenia z backendem (${API_URL}) – czy jest uruchomiony?`,
  };

  return (
    <p className={`status status-${status}`} role="status">
      {labels[status]}
    </p>
  );
}
