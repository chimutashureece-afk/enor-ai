export const DEFAULT_RAW_INPUT =
  "Patient Jane Doe DOB: 1984-05-12 MRN: ABCD-1234 phone +1 555-010-1111. Discharge summary requested for cardiology encounter. Patient reports improved breathing after diuresis.";

export const DEFAULT_MESSAGE_INPUT =
  "WhatsApp intake: clinician asks for a concise grounded discharge handoff using only the supplied case facts.";

export const DEFAULT_PATIENT_CONTEXT = JSON.stringify(
  {
    patient_id: "openmrs-patient-demo",
    encounter_id: "encounter-demo-001",
    department: "cardiology",
  },
  null,
  2,
);

export const DEFAULT_SOURCE_TYPE = "openmrs";
export const DEFAULT_DESTINATION_INTENT = "clinical_summary";

