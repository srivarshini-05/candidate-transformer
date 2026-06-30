import { FiAlertCircle, FiLoader } from "react-icons/fi";
import "./ResultsSection.css";

const EMPTY = "—";

/**
 * Normalize one field into { value, confidence, provenance }.
 *
 * A projected field may be a bare value (flags off), a
 * { value, confidence?, provenance? } object (flags on), null, or absent.
 * This collapses all of those into a consistent shape; `value` is null when
 * nothing usable is present.
 */
function readField(field) {
  if (field === null || field === undefined) {
    return { value: null, confidence: undefined, provenance: undefined };
  }
  if (typeof field === "object" && !Array.isArray(field)) {
    return {
      value: field.value ?? null,
      confidence: field.confidence,
      provenance: field.provenance,
    };
  }
  // Bare primitive value.
  return { value: field, confidence: undefined, provenance: undefined };
}

/** Display a value or the em-dash placeholder when empty. */
function display(value) {
  return value === null || value === undefined || value === ""
    ? EMPTY
    : value;
}

/** Read the first item of a list field (emails, phones), or an empty field. */
function readFirst(listField) {
  if (Array.isArray(listField) && listField.length > 0) {
    return readField(listField[0]);
  }
  return { value: null, confidence: undefined, provenance: undefined };
}

/** Read all values of a list field as normalized entries. */
function readAll(listField) {
  if (!Array.isArray(listField)) return [];
  return listField.map(readField);
}

/** Collect any confidence scores present on a candidate's main fields. */
function collectConfidences(name, email, phone, skills) {
  const entries = [];
  if (name.confidence !== undefined) entries.push(["Name", name.confidence]);
  if (email.confidence !== undefined) entries.push(["Email", email.confidence]);
  if (phone.confidence !== undefined) entries.push(["Phone", phone.confidence]);
  skills.forEach((s) => {
    if (s.confidence !== undefined) entries.push([`Skill: ${s.value}`, s.confidence]);
  });
  return entries;
}

/** Collect provenance records present on a candidate's main fields. */
function collectProvenance(name, email, phone, skills) {
  const entries = [];
  if (name.provenance) entries.push(["Name", name.provenance]);
  if (email.provenance) entries.push(["Email", email.provenance]);
  if (phone.provenance) entries.push(["Phone", phone.provenance]);
  skills.forEach((s) => {
    if (s.provenance) entries.push([`Skill: ${s.value}`, s.provenance]);
  });
  return entries;
}

function CandidateCard({ candidate }) {
  const name = readField(candidate.full_name);
  const email = readFirst(candidate.emails);
  const phone = readFirst(candidate.phones);
  const skills = readAll(candidate.skills);

  const skillNames = skills
    .map((s) => s.value)
    .filter((v) => v !== null && v !== undefined && v !== "");

  const confidences = collectConfidences(name, email, phone, skills);
  const provenance = collectProvenance(name, email, phone, skills);

  return (
    <article className="rs-card">
      <h3 className="rs-name">{display(name.value)}</h3>

      <dl className="rs-fields">
        <div className="rs-field">
          <dt className="rs-label">Email</dt>
          <dd className="rs-value">{display(email.value)}</dd>
        </div>
        <div className="rs-field">
          <dt className="rs-label">Phone</dt>
          <dd className="rs-value">{display(phone.value)}</dd>
        </div>
        <div className="rs-field">
          <dt className="rs-label">Skills</dt>
          <dd className="rs-value">
            {skillNames.length > 0 ? skillNames.join(", ") : EMPTY}
          </dd>
        </div>
      </dl>

      {confidences.length > 0 && (
        <div className="rs-confidence">
          {confidences.map(([label, score]) => (
            <span key={label} className="rs-confidence-item">
              {label}: {Number(score).toFixed(2)}
            </span>
          ))}
        </div>
      )}

      {provenance.length > 0 && (
        <details className="rs-provenance">
          <summary className="rs-provenance-summary">Provenance</summary>
          <ul className="rs-provenance-list">
            {provenance.map(([label, p]) => (
              <li key={label} className="rs-provenance-row">
                <span className="rs-provenance-label">{label}</span>
                <span className="rs-provenance-detail">
                  {display(p.source_type)} · {display(p.extraction_method)}
                  {p.locator ? ` · ${p.locator}` : ""}
                </span>
              </li>
            ))}
          </ul>
        </details>
      )}
    </article>
  );
}

/**
 * Results section. Renders the outcome of a transform request.
 *
 * @param {object} props
 * @param {object|null} props.result  Backend response: { candidates, errors }.
 * @param {boolean} props.loading     True while a request is in flight.
 * @param {string} props.error        Error message, or "" when none.
 */
export default function ResultsSection({ result, loading, error }) {
  if (loading) {
    return (
      <section className="rs-state-card" aria-label="Results" aria-busy="true">
        <FiLoader className="rs-spinner" aria-hidden="true" />
        <p className="rs-state-text">Transforming candidates...</p>
      </section>
    );
  }

  if (error) {
    return (
      <section className="rs-error-card" aria-label="Results" role="alert">
        <FiAlertCircle className="rs-error-icon" aria-hidden="true" />
        <p className="rs-error-text">{error}</p>
      </section>
    );
  }

  if (result === null || result === undefined) {
    return null;
  }
console.log("ResultsSection received:", result);
  const candidates = Array.isArray(result.candidates) ? result.candidates : [];
  const errors = Array.isArray(result.errors) ? result.errors : [];

  return (
    <section className="rs-results" aria-label="Results">
      <div className="rs-grid">
        {candidates.length > 0 ? (
          candidates.map((candidate, index) => (
            <CandidateCard
              key={candidate.candidate_id ?? index}
              candidate={candidate}
            />
          ))
        ) : (
          <div className="rs-card rs-empty">No candidates were produced.</div>
        )}
      </div>

      {errors.length > 0 && (
        <div className="rs-errors-card">
          <h3 className="rs-errors-heading">Errors</h3>
          <ul className="rs-errors-list">
            {errors.map((message, index) => (
              <li key={index} className="rs-errors-item">
                {message}
              </li>
            ))}
          </ul>
        </div>
      )}
    </section>
  );
}