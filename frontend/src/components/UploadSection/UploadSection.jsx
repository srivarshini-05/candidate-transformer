import { HiOutlineDocumentText, HiOutlineDocument } from "react-icons/hi2";
import UploadCard from "./UploadCard.jsx";
import "./UploadSection.css";

/**
 * Controlled upload section. File state is owned by the parent (App) and
 * passed down; this component only renders the two cards and forwards
 * selection events through the App-provided callbacks.
 *
 * @param {object} props
 * @param {File|null} props.csvFile             Selected recruiter CSV.
 * @param {(file: File|null) => void} props.onCsvChange    CSV selection handler.
 * @param {File[]} props.resumeFiles            Selected resume PDFs.
 * @param {(files: File[]) => void} props.onResumesChange  Resume selection handler.
 */
export default function UploadSection({
  csvFile,
  onCsvChange,
  resumeFiles,
  onResumesChange,
}) {
  return (
    <section className="up-grid" aria-label="Upload inputs">
      <UploadCard
        icon={HiOutlineDocumentText}
        iconTint="up-icon-blue"
        title="Recruiter CSV"
        subtitle="Greenhouse, Lever, Workday exports"
        promptTitle="Drag & drop CSV here"
        promptHint="or click to browse"
        buttonLabel="Load Sample CSV"
        buttonTint="up-btn-blue"
        accept=".csv"
        multiple={false}
        files={csvFile ? [csvFile] : []}
        onFilesSelected={(files) => onCsvChange(files[0] ?? null)}
      />
      <UploadCard
        icon={HiOutlineDocument}
        iconTint="up-icon-violet"
        title="Resume PDFs"
        subtitle="Upload multiple resumes at once"
        promptTitle="Drag & drop PDFs here"
        promptHint="Multiple files supported"
        buttonLabel="Load Sample PDFs"
        buttonTint="up-btn-violet"
        accept=".pdf"
        multiple={true}
        files={resumeFiles}
        onFilesSelected={(files) => onResumesChange(files)}
      />
    </section>
  );
}