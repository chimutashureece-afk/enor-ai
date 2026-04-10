import type { SourceType } from "@/lib/safety/types";

type InputMethodsPanelProps = {
  rawInput: string;
  destinationIntent: string;
  sourceType: SourceType;
  jsonPayload: string;
  messageInput: string;
  isRunning: boolean;
  onRawInputChange: (value: string) => void;
  onDestinationIntentChange: (value: string) => void;
  onSourceTypeChange: (value: SourceType) => void;
  onJsonPayloadChange: (value: string) => void;
  onMessageInputChange: (value: string) => void;
  onRun: () => void;
};

export function InputMethodsPanel({
  rawInput,
  destinationIntent,
  sourceType,
  jsonPayload,
  messageInput,
  isRunning,
  onRawInputChange,
  onDestinationIntentChange,
  onSourceTypeChange,
  onJsonPayloadChange,
  onMessageInputChange,
  onRun,
}: InputMethodsPanelProps) {
  return (
    <section className="space-y-5">
      <div>
        <p className="eyebrow">Input methods</p>
        <h2 className="mt-2 text-lg font-semibold text-ink">
          Healthcare AI source input
        </h2>
      </div>

      <label className="field">
        <span>Source adapter</span>
        <select
          value={sourceType}
          onChange={(event) => onSourceTypeChange(event.target.value as SourceType)}
        >
          <option value="openmrs">OpenMRS-style API input</option>
          <option value="dhis2">DHIS2-style input</option>
          <option value="whatsapp">WhatsApp text intake</option>
          <option value="csv">CSV upload</option>
          <option value="excel">Excel upload</option>
          <option value="rest_fhir">Generic REST/FHIR input</option>
        </select>
      </label>

      <label className="field">
        <span>Destination intent</span>
        <input
          value={destinationIntent}
          onChange={(event) => onDestinationIntentChange(event.target.value)}
        />
      </label>

      <label className="field">
        <span>Raw input</span>
        <textarea
          rows={7}
          value={rawInput}
          onChange={(event) => onRawInputChange(event.target.value)}
        />
      </label>

      <label className="field">
        <span>WhatsApp-style message input</span>
        <textarea
          rows={4}
          value={messageInput}
          onChange={(event) => onMessageInputChange(event.target.value)}
        />
      </label>

      <label className="field">
        <span>JSON API payload textarea</span>
        <textarea
          rows={7}
          value={jsonPayload}
          onChange={(event) => onJsonPayloadChange(event.target.value)}
        />
      </label>

      <div className="rounded border border-dashed border-line bg-white px-4 py-4">
        <p className="text-sm font-medium text-ink">CSV/Excel upload</p>
        <p className="mt-1 text-sm text-muted">
          File intake placeholder for future adapter-backed CSV and Excel normalization.
        </p>
        <button className="mt-4 rounded border border-line px-3 py-2 text-sm text-muted" disabled>
          Upload placeholder
        </button>
      </div>

      <button
        className="w-full rounded bg-ink px-4 py-3 text-sm font-semibold text-white disabled:cursor-not-allowed disabled:bg-muted"
        disabled={isRunning}
        onClick={onRun}
        type="button"
      >
        {isRunning ? "Running safety checks..." : "Run Safety Gateway Demo"}
      </button>
    </section>
  );
}

