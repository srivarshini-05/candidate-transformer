import { Fragment } from "react";
import { FiArrowRight } from "react-icons/fi";
import {
  HiOutlineDocumentText,
  HiOutlineDocument,
  HiOutlineCpuChip,
  HiOutlineFunnel,
  HiOutlineShieldCheck,
  HiOutlineCircleStack,
  HiOutlineCodeBracket,
} from "react-icons/hi2";
import { LuGitMerge } from "react-icons/lu";
import PipelineStep from "./PipelineStep.jsx";
import "./Pipeline.css";

/**
 * The processing pipeline visualization.
 *
 * Copy note: "Extraction" replaces the Figma's "AI Extraction" since the
 * backend extraction is deterministic (regex + heuristics), not model-based.
 */
const STEPS = [
  { label: "Recruiter CSV", icon: HiOutlineDocumentText, tint: "pl-tint-blue" },
  { label: "Resume PDFs", icon: HiOutlineDocument, tint: "pl-tint-slate" },
  { label: "Extraction", icon: HiOutlineCpuChip, tint: "pl-tint-violet" },
  { label: "Normalization", icon: HiOutlineFunnel, tint: "pl-tint-rose" },
  { label: "Validation", icon: HiOutlineShieldCheck, tint: "pl-tint-teal" },
  { label: "Merge Engine", icon: LuGitMerge, tint: "pl-tint-teal" },
  { label: "Canonical Profile", icon: HiOutlineCircleStack, tint: "pl-tint-green" },
  { label: "JSON Output", icon: HiOutlineCodeBracket, tint: "pl-tint-amber" },
];

export default function Pipeline() {
  return (
    <section className="pl-card" aria-label="Processing pipeline">
      <div className="pl-header">
        <h2 className="pl-heading">Processing Pipeline</h2>
        <p className="pl-subheading">
          End-to-end transformation from raw inputs to canonical profile
        </p>
      </div>

      <div className="pl-track">
        {STEPS.map((step, index) => (
          <Fragment key={step.label}>
            <PipelineStep
              icon={step.icon}
              label={step.label}
              tint={step.tint}
            />
            {index < STEPS.length - 1 && (
              <FiArrowRight className="pl-arrow" aria-hidden="true" />
            )}
          </Fragment>
        ))}
      </div>
    </section>
  );
}