"use client";

import Link from "next/link";
import { FormEvent, use, useEffect, useState } from "react";

import {
  createCondition,
  createEncounter,
  createNote,
  createPrescription,
  getPatientHistory,
  listMedications,
  type Medication,
  type PatientHistory,
} from "@/lib/api";

export default function PatientDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = use(params);
  const [history, setHistory] = useState<PatientHistory | null>(null);
  const [medications, setMedications] = useState<Medication[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const [encounterForm, setEncounterForm] = useState({
    reason_en: "",
    reason_uk: "",
    started_at: new Date().toISOString().slice(0, 16),
    location: "",
    summary: "",
    encounter_class: "ambulatory",
    status: "finished",
  });

  const [conditionForm, setConditionForm] = useState({
    code: "",
    display_en: "",
    display_uk: "",
    clinical_status: "active",
    onset_date: "",
    encounter_id: "",
  });

  const [rxForm, setRxForm] = useState({
    medication_id: "",
    dosage_instruction: "",
    dosage_instruction_uk: "",
    authored_on: new Date().toISOString().slice(0, 10),
    encounter_id: "",
    status: "active",
  });

  const [noteForm, setNoteForm] = useState({
    title: "",
    title_uk: "",
    body: "",
    body_uk: "",
    note_type: "progress",
    encounter_id: "",
  });

  async function load() {
    const [h, meds] = await Promise.all([getPatientHistory(id), listMedications()]);
    setHistory(h);
    setMedications(meds);
    if (!rxForm.medication_id && meds[0]) {
      setRxForm((prev) => ({ ...prev, medication_id: meds[0].id }));
    }
  }

  useEffect(() => {
    void load().catch((err) =>
      setError(err instanceof Error ? err.message : "Failed to load patient"),
    );
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id]);

  async function wrap(action: () => Promise<void>) {
    setBusy(true);
    setError(null);
    try {
      await action();
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Save failed");
    } finally {
      setBusy(false);
    }
  }

  async function onEncounter(e: FormEvent) {
    e.preventDefault();
    await wrap(async () => {
      await createEncounter({
        patient_id: id,
        status: encounterForm.status,
        encounter_class: encounterForm.encounter_class,
        reason_en: encounterForm.reason_en || null,
        reason_uk: encounterForm.reason_uk || null,
        started_at: new Date(encounterForm.started_at).toISOString(),
        ended_at: null,
        location: encounterForm.location || null,
        summary: encounterForm.summary || null,
      });
    });
  }

  async function onCondition(e: FormEvent) {
    e.preventDefault();
    await wrap(async () => {
      await createCondition({
        patient_id: id,
        encounter_id: conditionForm.encounter_id || null,
        code: conditionForm.code,
        display_en: conditionForm.display_en,
        display_uk: conditionForm.display_uk || null,
        clinical_status: conditionForm.clinical_status,
        onset_date: conditionForm.onset_date || null,
        notes: null,
      });
    });
  }

  async function onRx(e: FormEvent) {
    e.preventDefault();
    await wrap(async () => {
      await createPrescription({
        patient_id: id,
        encounter_id: rxForm.encounter_id || null,
        medication_id: rxForm.medication_id,
        status: rxForm.status,
        dosage_instruction: rxForm.dosage_instruction || null,
        dosage_instruction_uk: rxForm.dosage_instruction_uk || null,
        authored_on: rxForm.authored_on,
        notes: null,
      });
    });
  }

  async function onNote(e: FormEvent) {
    e.preventDefault();
    await wrap(async () => {
      await createNote({
        patient_id: id,
        encounter_id: noteForm.encounter_id || null,
        note_type: noteForm.note_type,
        title: noteForm.title,
        title_uk: noteForm.title_uk || null,
        body: noteForm.body,
        body_uk: noteForm.body_uk || null,
      });
    });
  }

  if (!history) {
    return <p className="text-muted">{error || "Loading patient…"}</p>;
  }

  const { patient } = history;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <Link href="/patients" className="text-sm text-muted hover:text-accent">
            ← Back to patients
          </Link>
          <h1 className="mt-2 font-[family-name:var(--font-display)] text-3xl font-semibold">
            {patient.family_name}, {patient.given_name}
          </h1>
          <p className="text-muted">
            {patient.family_name_uk || "—"}, {patient.given_name_uk || "—"} ·{" "}
            <span className="badge">{patient.mrn}</span>
          </p>
        </div>
        <div className="card text-sm text-muted">
          <div>Birth: {patient.birth_date}</div>
          <div>Gender: {patient.gender}</div>
          <div>City: {patient.city || "—"}</div>
          <div>Phone: {patient.phone || "—"}</div>
        </div>
      </div>

      {error ? <p className="error">{error}</p> : null}

      <div className="grid gap-6 xl:grid-cols-2">
        <section className="card">
          <h2 className="font-[family-name:var(--font-display)] text-xl font-semibold">
            Encounters
          </h2>
          <ul className="mt-3 space-y-3">
            {history.encounters.map((enc) => (
              <li key={enc.id} className="rounded-lg border border-border p-3">
                <div className="font-semibold">
                  {new Date(enc.started_at).toLocaleString()} · {enc.encounter_class}
                </div>
                <div className="text-sm text-muted">
                  {enc.reason_en || "—"} / {enc.reason_uk || "—"}
                </div>
                <div className="mt-1 text-sm">{enc.summary}</div>
              </li>
            ))}
          </ul>
          <form className="mt-4 grid gap-3 border-t border-border pt-4" onSubmit={onEncounter}>
            <h3 className="font-semibold">Add encounter</h3>
            <div className="field">
              <label>Started at</label>
              <input
                type="datetime-local"
                required
                value={encounterForm.started_at}
                onChange={(e) =>
                  setEncounterForm({ ...encounterForm, started_at: e.target.value })
                }
              />
            </div>
            <div className="field">
              <label>Reason (EN)</label>
              <input
                value={encounterForm.reason_en}
                onChange={(e) =>
                  setEncounterForm({ ...encounterForm, reason_en: e.target.value })
                }
              />
            </div>
            <div className="field">
              <label>Reason (UK)</label>
              <input
                value={encounterForm.reason_uk}
                onChange={(e) =>
                  setEncounterForm({ ...encounterForm, reason_uk: e.target.value })
                }
              />
            </div>
            <div className="field">
              <label>Summary</label>
              <textarea
                value={encounterForm.summary}
                onChange={(e) =>
                  setEncounterForm({ ...encounterForm, summary: e.target.value })
                }
              />
            </div>
            <button className="btn btn-primary" disabled={busy} type="submit">
              Save encounter
            </button>
          </form>
        </section>

        <section className="card">
          <h2 className="font-[family-name:var(--font-display)] text-xl font-semibold">
            Diagnoses
          </h2>
          <ul className="mt-3 space-y-3">
            {history.conditions.map((c) => (
              <li key={c.id} className="rounded-lg border border-border p-3">
                <div className="font-semibold">
                  {c.code} · {c.display_en}
                </div>
                <div className="text-sm text-muted">{c.display_uk || "—"}</div>
              </li>
            ))}
          </ul>
          <form className="mt-4 grid gap-3 border-t border-border pt-4" onSubmit={onCondition}>
            <h3 className="font-semibold">Add diagnosis</h3>
            <div className="grid grid-cols-2 gap-3">
              <div className="field">
                <label>ICD code</label>
                <input
                  required
                  value={conditionForm.code}
                  onChange={(e) =>
                    setConditionForm({ ...conditionForm, code: e.target.value })
                  }
                />
              </div>
              <div className="field">
                <label>Encounter (optional)</label>
                <select
                  value={conditionForm.encounter_id}
                  onChange={(e) =>
                    setConditionForm({ ...conditionForm, encounter_id: e.target.value })
                  }
                >
                  <option value="">—</option>
                  {history.encounters.map((enc) => (
                    <option key={enc.id} value={enc.id}>
                      {new Date(enc.started_at).toLocaleDateString()}
                    </option>
                  ))}
                </select>
              </div>
            </div>
            <div className="field">
              <label>Display (EN)</label>
              <input
                required
                value={conditionForm.display_en}
                onChange={(e) =>
                  setConditionForm({ ...conditionForm, display_en: e.target.value })
                }
              />
            </div>
            <div className="field">
              <label>Display (UK)</label>
              <input
                value={conditionForm.display_uk}
                onChange={(e) =>
                  setConditionForm({ ...conditionForm, display_uk: e.target.value })
                }
              />
            </div>
            <button className="btn btn-primary" disabled={busy} type="submit">
              Save diagnosis
            </button>
          </form>
        </section>

        <section className="card">
          <h2 className="font-[family-name:var(--font-display)] text-xl font-semibold">
            Prescriptions
          </h2>
          <ul className="mt-3 space-y-3">
            {history.prescriptions.map((rx) => (
              <li key={rx.id} className="rounded-lg border border-border p-3">
                <div className="font-semibold">
                  {rx.medication?.name_en || rx.medication_id}
                </div>
                <div className="text-sm text-muted">
                  {rx.dosage_instruction || "—"} / {rx.dosage_instruction_uk || "—"}
                </div>
              </li>
            ))}
          </ul>
          <form className="mt-4 grid gap-3 border-t border-border pt-4" onSubmit={onRx}>
            <h3 className="font-semibold">Add prescription</h3>
            <div className="field">
              <label>Medication</label>
              <select
                required
                value={rxForm.medication_id}
                onChange={(e) => setRxForm({ ...rxForm, medication_id: e.target.value })}
              >
                {medications.map((m) => (
                  <option key={m.id} value={m.id}>
                    {m.name_en} {m.strength ? `(${m.strength})` : ""}
                  </option>
                ))}
              </select>
            </div>
            <div className="field">
              <label>Dosage (EN)</label>
              <input
                value={rxForm.dosage_instruction}
                onChange={(e) =>
                  setRxForm({ ...rxForm, dosage_instruction: e.target.value })
                }
              />
            </div>
            <div className="field">
              <label>Dosage (UK)</label>
              <input
                value={rxForm.dosage_instruction_uk}
                onChange={(e) =>
                  setRxForm({ ...rxForm, dosage_instruction_uk: e.target.value })
                }
              />
            </div>
            <button className="btn btn-primary" disabled={busy} type="submit">
              Save prescription
            </button>
          </form>
        </section>

        <section className="card">
          <h2 className="font-[family-name:var(--font-display)] text-xl font-semibold">
            Clinical notes
          </h2>
          <ul className="mt-3 space-y-3">
            {history.clinical_notes.map((note) => (
              <li key={note.id} className="rounded-lg border border-border p-3">
                <div className="font-semibold">
                  {note.title} <span className="badge">{note.note_type}</span>
                </div>
                <pre className="mt-2 whitespace-pre-wrap font-sans text-sm text-muted">
                  {note.body}
                </pre>
                {note.body_uk ? (
                  <pre className="mt-2 whitespace-pre-wrap border-t border-border pt-2 font-sans text-sm">
                    {note.body_uk}
                  </pre>
                ) : null}
              </li>
            ))}
          </ul>
          <form className="mt-4 grid gap-3 border-t border-border pt-4" onSubmit={onNote}>
            <h3 className="font-semibold">Add note</h3>
            <div className="grid grid-cols-2 gap-3">
              <div className="field">
                <label>Type</label>
                <select
                  value={noteForm.note_type}
                  onChange={(e) => setNoteForm({ ...noteForm, note_type: e.target.value })}
                >
                  <option value="progress">progress</option>
                  <option value="soap">soap</option>
                  <option value="discharge">discharge</option>
                  <option value="consult">consult</option>
                  <option value="other">other</option>
                </select>
              </div>
              <div className="field">
                <label>Encounter (optional)</label>
                <select
                  value={noteForm.encounter_id}
                  onChange={(e) =>
                    setNoteForm({ ...noteForm, encounter_id: e.target.value })
                  }
                >
                  <option value="">—</option>
                  {history.encounters.map((enc) => (
                    <option key={enc.id} value={enc.id}>
                      {new Date(enc.started_at).toLocaleDateString()}
                    </option>
                  ))}
                </select>
              </div>
            </div>
            <div className="field">
              <label>Title (EN)</label>
              <input
                required
                value={noteForm.title}
                onChange={(e) => setNoteForm({ ...noteForm, title: e.target.value })}
              />
            </div>
            <div className="field">
              <label>Body (EN)</label>
              <textarea
                required
                value={noteForm.body}
                onChange={(e) => setNoteForm({ ...noteForm, body: e.target.value })}
              />
            </div>
            <div className="field">
              <label>Body (UK)</label>
              <textarea
                value={noteForm.body_uk}
                onChange={(e) => setNoteForm({ ...noteForm, body_uk: e.target.value })}
              />
            </div>
            <button className="btn btn-primary" disabled={busy} type="submit">
              Save note
            </button>
          </form>
        </section>
      </div>
    </div>
  );
}
