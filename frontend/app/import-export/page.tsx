"use client";

import { useState } from "react";

import { exportDataset, importDataset } from "@/lib/api";

export default function ImportExportPage() {
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [importText, setImportText] = useState("");
  const [busy, setBusy] = useState(false);

  async function onExport() {
    setBusy(true);
    setError(null);
    setMessage(null);
    try {
      const data = await exportDataset();
      const blob = new Blob([JSON.stringify(data, null, 2)], {
        type: "application/json",
      });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `clinical-export-${new Date().toISOString().slice(0, 10)}.json`;
      a.click();
      URL.revokeObjectURL(url);
      setMessage("Export downloaded.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Export failed");
    } finally {
      setBusy(false);
    }
  }

  async function onImport() {
    setBusy(true);
    setError(null);
    setMessage(null);
    try {
      const payload = JSON.parse(importText);
      const result = await importDataset(payload);
      setMessage(
        `Imported patients=${result.patients}, encounters=${result.encounters}, conditions=${result.conditions}, medications=${result.medications}, prescriptions=${result.prescriptions}, notes=${result.clinical_notes}` +
          (result.errors.length ? ` · warnings: ${result.errors.join("; ")}` : ""),
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Import failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <section className="card">
        <h1 className="font-[family-name:var(--font-display)] text-2xl font-semibold">
          Export dataset
        </h1>
        <p className="mt-1 text-sm text-muted">
          Download structured JSON of patients, encounters, diagnoses, medications,
          prescriptions, and clinical notes.
        </p>
        <button className="btn btn-primary mt-4" disabled={busy} onClick={onExport}>
          Download JSON export
        </button>
      </section>

      <section className="card">
        <h2 className="font-[family-name:var(--font-display)] text-2xl font-semibold">
          Import dataset
        </h2>
        <p className="mt-1 text-sm text-muted">
          Paste a Phase 1 JSON export. Existing MRNs are skipped; source IDs are
          remapped so related encounters, diagnoses, prescriptions, and notes import
          correctly.
        </p>
        <textarea
          className="mt-4 min-h-56 w-full rounded-lg border border-border p-3 font-mono text-sm"
          value={importText}
          onChange={(e) => setImportText(e.target.value)}
          placeholder='{"patients":[],"encounters":[],"conditions":[],"medications":[],"prescriptions":[],"clinical_notes":[]}'
        />
        <button className="btn btn-primary mt-4" disabled={busy} onClick={onImport}>
          Import JSON
        </button>
      </section>

      {message ? <p className="text-accent font-semibold lg:col-span-2">{message}</p> : null}
      {error ? <p className="error lg:col-span-2">{error}</p> : null}
    </div>
  );
}
