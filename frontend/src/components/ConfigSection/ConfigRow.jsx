import Toggle from "./Toggle.jsx";
import "./ConfigSection.css";

/**
 * One configuration row: a title and description paired with a toggle.
 * Controlled — its value and change handler come from the parent. No local
 * state.
 *
 * @param {object} props
 * @param {string} props.title
 * @param {string} props.description
 * @param {boolean} props.checked
 * @param {(v: boolean) => void} props.onChange
 */
export default function ConfigRow({ title, description, checked, onChange }) {
  return (
    <div className="cfg-row">
      <div className="cfg-row-text">
        <h4 className="cfg-row-title">{title}</h4>
        <p className="cfg-row-desc">{description}</p>
      </div>
      <Toggle checked={checked} onChange={onChange} label={title} />
    </div>
  );
}