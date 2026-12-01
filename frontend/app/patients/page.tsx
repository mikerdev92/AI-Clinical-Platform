"use client";

import Link from "next/link";
import { FormEvent, useEffect, useState } from "react";

import { createPatient, listPatients, type Patient } from "@/lib/api";

const emptyForm = {
  mrn: "",
  given_name: "",
  family_name: "",
  given_name_uk: "",
  family_name_uk: "",
  birth_date: "",
  gender: "unknown" as Patient["gender"],
  phone: "",
  email: "",
  city: "",
  region: "",
  country: "UA",
  notes: "",
  notes_uk: "",
};

export default function PatientsPage() {
  const [patients, setPatients] = useState<Patient[]>([]);
  const [q, setQ] = useState("");
  const [form, setForm] = useState(emptyForm);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function load(search = q) {
    const data = await listPatients(search || undefined);
    setPatients(data);
  }

  useEffect(() => {
    void load().catch((err) =>
      setError(err instanceof Error ? err.message : "Failed to load patients"),
    );
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function onSearch(e: FormEvent) {
    e.preventDefault();
    try {
      await load(q);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Search failed");
    }
  }

  async function onCreate(e: FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await createPatient({
        ...form,
        given_name_uk: form.given_name_uk || null,
        family_name_uk: form.family_name_uk || null,
        phone: form.phone || null,
        email: form.email.trim() ? form.email : null,
        city: form.city || null,
        region: form.region || null,
        notes: form.notes || null,
        notes_uk: form.notes_uk || null,
        address_line: null,
        postal_code: null,
      });
      setForm(emptyForm);
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Create failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
      <section className="card">
        <div className="mb-4 flex flex-wrap items-end justify-between gap-3">
          <div>
            <h1 className="font-[family-name:var(--font-display)] text-2xl font-semibold">
              Patients
            </h1>
            <p className="text-sm text-muted">Search and open patient charts.</p>
          </div>
          <form className="flex gap-2" onSubmit={onSearch}>
            <input
              value={q}
              onChange={(e) => setQ(e.target.value)}
              placeholder="MRN or name"
              className="rounded-lg border border-border px-3 py-2"
            />
            <button className="btn btn-secondary" type="submit">
              Search
            </button>
          </form>
        </div>
        {error ? <p className="error mb-3">{error}</p> : null}
        <table className="table">
          <thead>
            <tr>
              <th>MRN</th>
              <th>Name</th>
              <th>UA name</th>
              <th>Birth</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {patients.map((p) => (
              <tr key={p.id}>
                <td>
                  <span className="badge">{p.mrn}</span>
                </td>
                <td>
                  {p.family_name}, {p.given_name}
                </td>
                <td>
                  {p.family_name_uk || "—"}
                  {p.given_name_uk ? `, ${p.given_name_uk}` : ""}
                </td>
                <td>{p.birth_date}</td>
                <td>
                  <Link className="text-accent font-semibold" href={`/patients/${p.id}`}>
                    Open
                  </Link>
                </td>
              </tr>
            ))}
            {patients.length === 0 ? (
              <tr>
                <td colSpan={5} className="text-muted">
                  No patients found.
                </td>
              </tr>
            ) : null}
          </tbody>
        </table>
      </section>

      <section className="card">
        <h2 className="font-[family-name:var(--font-display)] text-xl font-semibold">
          New patient
        </h2>
        <form className="mt-4 grid gap-3" onSubmit={onCreate}>
          <div className="field">
            <label>MRN</label>
            <input
              required
              value={form.mrn}
              onChange={(e) => setForm({ ...form, mrn: e.target.value })}
            />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div className="field">
              <label>Given name (EN)</label>
              <input
                required
                value={form.given_name}
                onChange={(e) => setForm({ ...form, given_name: e.target.value })}
              />
            </div>
            <div className="field">
              <label>Family name (EN)</label>
              <input
                required
                value={form.family_name}
                onChange={(e) => setForm({ ...form, family_name: e.target.value })}
              />
            </div>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div className="field">
              <label>Given name (UK)</label>
              <input
                value={form.given_name_uk}
                onChange={(e) => setForm({ ...form, given_name_uk: e.target.value })}
              />
            </div>
            <div className="field">
              <label>Family name (UK)</label>
              <input
                value={form.family_name_uk}
                onChange={(e) => setForm({ ...form, family_name_uk: e.target.value })}
              />
            </div>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div className="field">
              <label>Birth date</label>
              <input
                type="date"
                required
                value={form.birth_date}
                onChange={(e) => setForm({ ...form, birth_date: e.target.value })}
              />
            </div>
            <div className="field">
              <label>Gender</label>
              <select
                value={form.gender}
                onChange={(e) =>
                  setForm({ ...form, gender: e.target.value as Patient["gender"] })
                }
              >
                <option value="female">female</option>
                <option value="male">male</option>
                <option value="other">other</option>
                <option value="unknown">unknown</option>
              </select>
            </div>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div className="field">
              <label>Phone</label>
              <input
                value={form.phone}
                onChange={(e) => setForm({ ...form, phone: e.target.value })}
              />
            </div>
            <div className="field">
              <label>City</label>
              <input
                value={form.city}
                onChange={(e) => setForm({ ...form, city: e.target.value })}
              />
            </div>
          </div>
          <div className="field">
            <label>Notes (EN)</label>
            <textarea
              value={form.notes}
              onChange={(e) => setForm({ ...form, notes: e.target.value })}
            />
          </div>
          <div className="field">
            <label>Notes (UK)</label>
            <textarea
              value={form.notes_uk}
              onChange={(e) => setForm({ ...form, notes_uk: e.target.value })}
            />
          </div>
          <button className="btn btn-primary" type="submit" disabled={busy}>
            {busy ? "Saving…" : "Create patient"}
          </button>
        </form>
      </section>
    </div>
  );
}
