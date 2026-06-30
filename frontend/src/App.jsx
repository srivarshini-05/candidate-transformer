import { useState } from "react";
import Hero from "./components/Hero/Hero.jsx";
import Pipeline from "./components/Pipeline/Pipeline.jsx";
import UploadSection from "./components/UploadSection/UploadSection.jsx";
import ConfigSection from "./components/ConfigSection/ConfigSection.jsx";
import ResultsSection from "./components/ResultsSection/ResultsSection.jsx";
import { transformCandidates } from "./services/api.js";
import "./App.css";

export default function App() {
  // Upload state.
  const [csvFile, setCsvFile] = useState(null);
  const [resumeFiles, setResumeFiles] = useState([]);

  // Projection configuration (lifted here so the API request can read it).
  const [includeConfidence, setIncludeConfidence] = useState(true);
  const [includeProvenance, setIncludeProvenance] = useState(true);
  const [omitNull, setOmitNull] = useState(false);

  // Request state.
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  // Enabled only when a CSV and at least one resume are both selected.
  const canTransform = csvFile !== null && resumeFiles.length > 0 && !loading;

  async function handleTransform() {
    // Require a CSV and at least one resume before calling the backend.
    if (csvFile === null || resumeFiles.length === 0) return;

    setLoading(true);
    setError("");
    try {
      const data = await transformCandidates({
        csv: csvFile,
        resumes: resumeFiles,
        config: {
          include_confidence: includeConfidence,
          include_provenance: includeProvenance,
          omit_null: omitNull,
        },
      });
      // result holds only successful pipeline responses.
      setResult(data);
    } catch (err) {
      // Network/API failures go to error state, not result.
      setError(`Request failed: ${err.message}`);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="page">
      <div className="container">
        <Hero />
        <div className="stack">
          <Pipeline />
          <UploadSection
            csvFile={csvFile}
            onCsvChange={setCsvFile}
            resumeFiles={resumeFiles}
            onResumesChange={setResumeFiles}
          />
          <ConfigSection
            confidence={includeConfidence}
            onConfidenceChange={setIncludeConfidence}
            provenance={includeProvenance}
            onProvenanceChange={setIncludeProvenance}
            omitNull={omitNull}
            onOmitNullChange={setOmitNull}
            loading={loading}
            canTransform={canTransform}
            onTransform={handleTransform}
            csvFile={csvFile}
    resumeFiles={resumeFiles}
          />
          <ResultsSection result={result} loading={loading} error={error} />
        </div>
      </div>
    </div>
  );
}