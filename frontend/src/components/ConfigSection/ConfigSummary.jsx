import { FiCheck, FiX, FiActivity } from "react-icons/fi";
import "./ConfigSection.css";

/**
 * The configuration summary card. Reflects the current toggle state passed in
 * by the parent. Controlled and display-only — no local state.
 *
 * @param {object} props
 * @param {boolean} props.confidence
 * @param {boolean} props.provenance
 * @param {boolean} props.omitNull
 */
export default function ConfigSummary({
  confidence,
  provenance,
  omitNull,
  csvFile,
  resumeFiles,
}) {
  return (
    <div className="cfg-summary">
      <p className="cfg-summary-heading">Configuration Summary</p>

      <ul className="cfg-summary-list">
        <SummaryItem
          ok={confidence}
          okText="Confidence scoring enabled"
          offText="Confidence scoring disabled"
        />
        <SummaryItem
          ok={provenance}
          okText="Provenance tracking enabled"
          offText="Provenance tracking disabled"
        />
        <SummaryItem
          ok={omitNull}
          okText="Null fields will be omitted"
          offText="Null fields will be retained"
        />
      </ul>

      <div className="cfg-summary-foot">
        <FiActivity className="cfg-foot-icon" aria-hidden="true" />
        <span>
  {csvFile ? "CSV uploaded" : "No CSV"} · {resumeFiles.length} PDF
  {resumeFiles.length === 1 ? "" : "s"}
</span>
      </div>
    </div>
  );
}

function SummaryItem({ ok, okText, offText }) {
  return (
    <li className="cfg-summary-item">
      {ok ? (
        <FiCheck className="cfg-icon-ok" aria-hidden="true" />
      ) : (
        <FiX className="cfg-icon-no" aria-hidden="true" />
      )}
      <span className={ok ? "cfg-text-ok" : "cfg-text-no"}>
        {ok ? okText : offText}
      </span>
    </li>
  );
}