const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export type User = {
  id: string;
  email: string;
  full_name: string;
  role: "admin" | "doctor" | "nurse";
  locale: string;
  is_active: boolean;
};

export type Patient = {
  id: string;
  mrn: string;
  given_name: string;
  family_name: string;
  given_name_uk?: string | null;
  family_name_uk?: string | null;
  birth_date: string;
  gender: "male" | "female" | "other" | "unknown";
  phone?: string | null;
  email?: string | null;
  address_line?: string | null;
  city?: string | null;
  region?: string | null;
  postal_code?: string | null;
  country: string;
  notes?: string | null;
  notes_uk?: string | null;
};

export type Encounter = {
  id: string;
  patient_id: string;
  attending_doctor_id?: string | null;
  status: string;
  encounter_class: string;
  reason_en?: string | null;
  reason_uk?: string | null;
  started_at: string;
  ended_at?: string | null;
  location?: string | null;
  summary?: string | null;
};

export type Condition = {
  id: string;
  patient_id: string;
  encounter_id?: string | null;
  code: string;
  display_en: string;
  display_uk?: string | null;
  clinical_status: string;
  onset_date?: string | null;
  notes?: string | null;
};

export type Medication = {
  id: string;
  code?: string | null;
  name_en: string;
  name_uk?: string | null;
  form?: string | null;
  strength?: string | null;
};

export type Prescription = {
  id: string;
  patient_id: string;
  encounter_id?: string | null;
  medication_id: string;
  status: string;
  dosage_instruction?: string | null;
  dosage_instruction_uk?: string | null;
  authored_on: string;
  notes?: string | null;
  medication?: Medication | null;
};

export type ClinicalNote = {
  id: string;
  patient_id: string;
  encounter_id?: string | null;
  author_id?: string | null;
  note_type: string;
  title: string;
  title_uk?: string | null;
  body: string;
  body_uk?: string | null;
};

export type PatientHistory = {
  patient: Patient;
  encounters: Encounter[];
  conditions: Condition[];
  prescriptions: Prescription[];
  clinical_notes: ClinicalNote[];
};

function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("access_token");
}

export function setToken(token: string | null) {
  if (typeof window === "undefined") return;
  if (token) localStorage.setItem("access_token", token);
  else localStorage.removeItem("access_token");
}

async function request<T>(
  path: string,
  options: RequestInit = {},
  form = false,
): Promise<T> {
  const headers = new Headers(options.headers || {});
  if (!form) headers.set("Content-Type", "application/json");
  const token = getToken();
  if (token) headers.set("Authorization", `Bearer ${token}`);

  const res = await fetch(`${API_URL}${path}`, { ...options, headers });
  if (res.status === 204) return undefined as T;
  const text = await res.text();
  let data: unknown = null;
  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = text;
    }
  }
  if (!res.ok) {
    const detail =
      typeof data === "object" && data && "detail" in data
        ? String((data as { detail: unknown }).detail)
        : res.statusText;
    throw new Error(detail || `Request failed (${res.status})`);
  }
  return data as T;
}

export async function login(email: string, password: string) {
  const body = new URLSearchParams();
  body.set("username", email);
  body.set("password", password);
  const token = await request<{ access_token: string }>(
    "/auth/login",
    { method: "POST", body },
    true,
  );
  setToken(token.access_token);
  return token;
}

export async function me() {
  return request<User>("/auth/me");
}

export async function listPatients(q?: string) {
  const qs = q ? `?q=${encodeURIComponent(q)}` : "";
  return request<Patient[]>(`/patients${qs}`);
}

export async function createPatient(payload: Omit<Patient, "id">) {
  return request<Patient>("/patients", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function updatePatient(id: string, payload: Partial<Patient>) {
  return request<Patient>(`/patients/${id}`, {
    method: "PATCH",
    body: JSON.stringify(payload),
  });
}

export async function getPatientHistory(id: string) {
  return request<PatientHistory>(`/patients/${id}/history`);
}

export async function createEncounter(
  payload: Omit<Encounter, "id" | "attending_doctor_id"> & {
    attending_doctor_id?: string | null;
  },
) {
  return request<Encounter>("/encounters", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function createCondition(payload: Omit<Condition, "id">) {
  return request<Condition>("/conditions", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function listMedications() {
  return request<Medication[]>("/medications");
}

export async function createPrescription(payload: Omit<Prescription, "id" | "medication">) {
  return request<Prescription>("/prescriptions", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function createNote(payload: Omit<ClinicalNote, "id" | "author_id">) {
  return request<ClinicalNote>("/clinical-notes", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function exportDataset() {
  return request<unknown>("/export/json");
}

export async function importDataset(payload: unknown) {
  return request<{
    patients: number;
    encounters: number;
    conditions: number;
    medications: number;
    prescriptions: number;
    clinical_notes: number;
    errors: string[];
  }>("/import/json", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
