import { useRef, useState } from "react";
import { FiUpload } from "react-icons/fi";
import "./UploadSection.css";

/**
 * A single upload card: a labelled header and a dashed dropzone supporting
 * click-to-browse and drag-and-drop. Controlled — selected files and the
 * change handler are supplied by the parent.
 *
 * @param {object}   props
 * @param {React.ComponentType} props.icon       Header icon component.
 * @param {string}   props.iconTint              Header icon tint class.
 * @param {string}   props.title                 Card title.
 * @param {string}   props.subtitle              Card subtitle.
 * @param {string}   props.promptTitle           Dropzone prompt heading.
 * @param {string}   [props.promptHint]          Dropzone prompt hint.
 * @param {string}   props.buttonLabel           Sample-button label (shown
 *                                               only before any selection).
 * @param {string}   props.buttonTint            Sample-button tint class.
 * @param {string}   props.accept                Accepted extension, e.g. ".csv".
 * @param {boolean}  props.multiple              Allow selecting many files.
 * @param {File[]}   props.files                 Currently selected files.
 * @param {(files: File[]) => void} props.onFilesSelected  Selection handler.
 */
export default function UploadCard({
  icon: Icon,
  iconTint,
  title,
  subtitle,
  promptTitle,
  promptHint,
  buttonLabel,
  buttonTint,
  accept,
  multiple,
  files,
  onFilesSelected,
}) {
  const inputRef = useRef(null);
  const [error, setError] = useState("");
  const [dragOver, setDragOver] = useState(false);

  const hasFiles = files.length > 0;

  function hasValidExtension(file) {
    return file.name.toLowerCase().endsWith(accept);
  }

  function handleFiles(fileList) {
    const incoming = Array.from(fileList);
    if (incoming.length === 0) return;

    const invalid = incoming.filter((f) => !hasValidExtension(f));
    if (invalid.length > 0) {
      setError(`Only ${accept.toUpperCase()} files are accepted.`);
      return;
    }

    setError("");
    onFilesSelected(multiple ? incoming : [incoming[0]]);
  }

  function openBrowser() {
    inputRef.current?.click();
  }

  function onInputChange(event) {
    handleFiles(event.target.files);
    // Reset so selecting the same file again still fires onChange.
    event.target.value = "";
  }

  function onDrop(event) {
    event.preventDefault();
    setDragOver(false);
    handleFiles(event.dataTransfer.files);
  }

  function onDragOver(event) {
    event.preventDefault();
    setDragOver(true);
  }

  function onDragLeave(event) {
    event.preventDefault();
    setDragOver(false);
  }

  function onKeyDown(event) {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      openBrowser();
    }
  }

  return (
    <div className="up-card">
      <div className="up-head">
        <span className={`up-head-icon ${iconTint}`}>
          <Icon aria-hidden="true" />
        </span>
        <div className="up-head-text">
          <h3 className="up-card-title">{title}</h3>
          <p className="up-card-subtitle">{subtitle}</p>
        </div>
      </div>

      <div
        className={`up-dropzone${dragOver ? " up-dropzone-active" : ""}`}
        role="button"
        tabIndex={0}
        onClick={openBrowser}
        onKeyDown={onKeyDown}
        onDrop={onDrop}
        onDragOver={onDragOver}
        onDragLeave={onDragLeave}
      >
        <FiUpload className="up-drop-icon" aria-hidden="true" />
        <p className="up-drop-title">{promptTitle}</p>
        {promptHint && <p className="up-drop-hint">{promptHint}</p>}

        {hasFiles ? (
          <ul className="up-file-list">
            {files.map((file) => (
              <li key={file.name} className="up-file-chip">
  {file.name}
</li>
            ))}
          </ul>
        ) : (
          <button type="button" className={`up-sample-btn ${buttonTint}`}>
            {buttonLabel}
          </button>
        )}

        {error && <p className="up-error">{error}</p>}

        <input
          ref={inputRef}
          type="file"
          accept={accept}
          multiple={multiple}
          className="up-input-hidden"
          onChange={onInputChange}
        />
      </div>
    </div>
  );
}