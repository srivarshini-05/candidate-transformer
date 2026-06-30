import ConfigRow from "./ConfigRow.jsx";
import ConfigSummary from "./ConfigSummary.jsx";
import "./ConfigSection.css";

const TECH = [
  { label: "Python 3.11", tint: "cfg-tech-blue" },
  { label: "Pydantic v2", tint: "cfg-tech-green" },
  { label: "Pandas", tint: "cfg-tech-violet" },
  { label: "PDFPlumber", tint: "cfg-tech-rose" },
  { label: "CLI Support", tint: "cfg-tech-plain" },
];

/**
 * Controlled configuration section. All toggle values, their change handlers,
 * and the Transform button's wiring are supplied by the parent. This component
 * holds no local state.
 *
 * @param {object} props
 * @param {boolean} props.confidence
 * @param {(v: boolean) => void} props.onConfidenceChange
 * @param {boolean} props.provenance
 * @param {(v: boolean) => void} props.onProvenanceChange
 * @param {boolean} props.omitNull
 * @param {(v: boolean) => void} props.onOmitNullChange
 * @param {boolean} props.loading       True while a transform request is in flight.
 * @param {boolean} props.canTransform  True when inputs are ready to transform.
 * @param {() => void} props.onTransform  Click handler for the Transform button.
 */
export default function ConfigSection({
  confidence,
  onConfidenceChange,
  provenance,
  onProvenanceChange,
  omitNull,
  onOmitNullChange,
  loading,
  canTransform,
  onTransform,
  csvFile,
  resumeFiles,
}) {
  return (
    <>
      <section className="cfg-card" aria-label="Processing configuration">
        <div className="cfg-cols">
          <div className="cfg-left">
            <h3 className="cfg-heading">Processing Configuration</h3>

            <div className="cfg-rows">
              <ConfigRow
                title="Include Confidence Scores"
                description="Attach per-field confidence metrics to output JSON"
                checked={confidence}
                onChange={onConfidenceChange}
              />
              <ConfigRow
                title="Include Provenance Tracking"
                description="Record data origin and source for each extracted field"
                checked={provenance}
                onChange={onProvenanceChange}
              />
              <ConfigRow
                title="Omit Null Fields"
                description="Remove fields with empty or null values from output"
                checked={omitNull}
                onChange={onOmitNullChange}
              />
            </div>
          </div>

          <div className="cfg-right">
            <ConfigSummary
    confidence={confidence}
    provenance={provenance}
    omitNull={omitNull}
    csvFile={csvFile}
    resumeFiles={resumeFiles}
/>
            <button
              type="button"
              className="cfg-cta"
              disabled={loading || !canTransform}
              onClick={onTransform}
            >
              {loading ? "Transforming..." : "Transform Candidates"}
            </button>
          </div>
        </div>
      </section>

      <footer className="cfg-footer">
        <p className="cfg-footer-eyebrow">Project Architecture</p>
        <ul className="cfg-tech-list">
          {TECH.map((t) => (
            <li key={t.label} className={`cfg-tech-pill ${t.tint}`}>
              {t.label}
            </li>
          ))}
        </ul>
      </footer>
    </>
  );
}