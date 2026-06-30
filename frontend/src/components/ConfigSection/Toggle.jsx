import "./ConfigSection.css";

/**
 * An accessible on/off switch. Controlled via `checked` / `onChange`.
 */
export default function Toggle({ checked, onChange, label }) {
  return (
    <button
      type="button"
      role="switch"
      aria-checked={checked}
      aria-label={label}
      className={`cfg-toggle ${checked ? "cfg-toggle-on" : ""}`}
      onClick={() => onChange(!checked)}
    >
      <span className="cfg-knob" />
    </button>
  );
}