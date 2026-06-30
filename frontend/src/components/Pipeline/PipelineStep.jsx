import "./Pipeline.css";

/**
 * A single pipeline tile: a tinted icon square above a label.
 * `tint` selects one of the predefined tint classes in Pipeline.css.
 */
export default function PipelineStep({ icon: Icon, label, tint }) {
  return (
    <div className="pl-step">
      <div className={`pl-tile ${tint}`}>
        <Icon className="pl-icon" aria-hidden="true" />
      </div>
      <span className="pl-step-label">{label}</span>
    </div>
  );
}