/**
 * API service.
 *
 * Talks to the FastAPI backend's POST /transform endpoint using the native
 * fetch API. This module only packages the selected files and configuration
 * into a multipart/form-data request and returns the pipeline's JSON response.
 */

const TRANSFORM_URL = "http://localhost:8000/transform";

/**
 * Run the transformation pipeline over the provided inputs.
 *
 * Sends the recruiter CSV (if any), the resume PDFs, and the projection
 * configuration to the backend as multipart/form-data. The Content-Type header
 * is intentionally not set so the browser can add the correct multipart
 * boundary automatically.
 *
 * @param {object} params
 * @param {File|null} params.csv      Recruiter CSV file, or null if none.
 * @param {File[]} params.resumes     Resume PDF files (zero or more).
 * @param {object} params.config      Projection configuration.
 * @param {boolean} params.config.include_confidence  Attach per-field confidence.
 * @param {boolean} params.config.include_provenance  Attach per-field provenance.
 * @param {boolean} params.config.omit_null           Drop null/empty fields.
 * @returns {Promise<object>} The pipeline output: { candidates, errors }.
 * @throws {Error} If the request fails; the message is the backend's "detail"
 *   field when present, otherwise "Request failed".
 */
export async function transformCandidates({ csv, resumes, config }) {
  const formData = new FormData();

  if (csv) {
    formData.append("csv", csv);
  }

  resumes.forEach((file) => {
    formData.append("resumes", file);
  });

  formData.append("include_confidence", String(config.include_confidence));
  formData.append("include_provenance", String(config.include_provenance));
  formData.append("omit_null", String(config.omit_null));

  const response = await fetch(TRANSFORM_URL, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    let detail;
    try {
      const data = await response.json();
      detail = data.detail;
    } catch {
      detail = undefined;
    }
    throw new Error(detail || "Request failed");
  }

  return await response.json();
}