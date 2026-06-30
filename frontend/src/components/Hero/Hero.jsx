import { HiOutlineBolt } from "react-icons/hi2";
import "./Hero.css";

/**
 * Hero: top badge, gradient title, and subtitle.
 *
 * Copy note: the backend is deterministic (regex/heuristics, no LLM), so the
 * badge reads "Deterministic Pipeline" rather than "AI-Powered" to describe
 * the system accurately. The visual treatment matches the Figma.
 */
export default function Hero() {
  return (
    <header className="hero">
      <span className="hero-badge">
        <HiOutlineBolt className="hero-badge-icon" aria-hidden="true" />
        <span className="hero-badge-text">
          Deterministic Pipeline · Confidence Scoring · Provenance Tracking
        </span>
      </span>

      <h1 className="hero-title">Candidate Transformer</h1>

      <p className="hero-subtitle">
        Merge recruiter databases and resume PDFs into one trusted candidate
        profile with confidence scoring and provenance tracking.
      </p>
    </header>
  );
}