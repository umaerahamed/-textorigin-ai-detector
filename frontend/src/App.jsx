
import { useState } from "react";
import {
  Activity,
  ArrowRight,
  ArrowUpRight,
  BarChart3,
  Braces,
  Check,
  Clipboard,
  Code2,
  FileText,
  GitBranch,
  Keyboard,
  RotateCcw,
  ScanSearch,
  ShieldCheck,
  Sparkles,
  Terminal,
  Zap,
} from "lucide-react";

import "./index.css";

const EXAMPLE_TEXT =
  "Artificial intelligence is transforming the way people work, communicate, and access information. Modern machine learning systems can identify complex patterns in large datasets and assist with tasks ranging from medical research to software development. However, responsible adoption requires careful evaluation of accuracy, transparency, and the potential limitations of automated decision-making systems.";

function App() {
  const [text, setText] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [copied, setCopied] = useState(false);

  const wordCount = text.trim()
    ? text.trim().split(/\s+/).length
    : 0;

  const canAnalyze = wordCount >= 20 && !loading;

  async function analyzeText() {
    if (!canAnalyze) {
      setError("Please enter at least 20 words.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch("/api/predict", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ text }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Analysis failed."
        );
      }

      setResult(data);
    } catch (err) {
      setError(err.message || "Unable to connect to server.");
    } finally {
      setLoading(false);
    }
  }

  function resetAnalysis() {
    setText("");
    setResult(null);
    setError("");
    setCopied(false);
  }

  function loadExample() {
    setText(EXAMPLE_TEXT);
    setResult(null);
    setError("");
  }

  async function copyResult() {
    if (!result) return;

    const output = [
      `Prediction: ${result.prediction}`,
      `Human score: ${result.human_probability}%`,
      `AI score: ${result.ai_probability}%`,
      result.disclaimer,
    ].join("\n");

    try {
      await navigator.clipboard.writeText(output);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      setError("Could not copy the result.");
    }
  }

  const humanScore = result?.human_probability ?? 0;
  const aiScore = result?.ai_probability ?? 0;

  const isHuman = result?.prediction === "Human-written";
  const closeResult =
    result && Math.abs(humanScore - aiScore) < 20;

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-symbol">
            <Braces size={23} strokeWidth={2.4} />
          </div>

          <div>
            <div className="brand-name">textorigin<span>_</span></div>
            <div className="brand-caption">TEXT FORENSICS</div>
          </div>
        </div>

        <div className="sidebar-heading">WORKSPACE</div>

        <nav className="nav-items" aria-label="Navigation">
          <a className="nav-link active" href="#inspector">
            <ScanSearch size={18} />
            <span>Text inspector</span>
            <span className="nav-index">01</span>
          </a>

          <a className="nav-link" href="#results">
            <BarChart3 size={18} />
            <span>Analysis</span>
            <span className="nav-index">02</span>
          </a>

          <a className="nav-link" href="#about">
            <Code2 size={18} />
            <span>Model details</span>
            <span className="nav-index">03</span>
          </a>
        </nav>

        <div className="sidebar-heading tools-heading">
          SYSTEM
        </div>

        <div className="system-info">
          <div>
            <span className="system-dot" />
            ENGINE CONFIGURED
          </div>
          <div>CLASSIFIER / LR-01</div>
          <div>PIPELINE / TF-IDF</div>
        </div>

        <div className="sidebar-bottom">
          <div className="sidebar-note">
            <Terminal size={17} />
            <p>
              Built from scratch.
              <br />
              Powered by machine learning.
            </p>
          </div>

          <span>TEXTORIGIN © 2026</span>
        </div>
      </aside>

      <div className="main-area">
        <header className="topbar">
          <div className="breadcrumbs">
            WORKSPACE <span>/</span> TEXT INSPECTOR
          </div>

          <div className="topbar-right">
            <span className="shortcut"><Keyboard size={14} /> ML / 001</span>
            <span className="status-pill">
              <span className="status-dot" />
              MODEL LOADED
            </span>
          </div>
        </header>

        <main>
          <section className="workspace" id="inspector">
            <div className="hero">
              <div className="eyebrow">
                <span className="eyebrow-line" />
                01 / THE WRITING INSPECTOR
              </div>

              <h1>
                Every word
                <br />
                leaves a
                <br />
                <em>pattern.</em>
              </h1>

              <p className="hero-description">
                Human or machine? Examine the patterns
                behind your writing with a purpose-built
                machine learning classifier.
              </p>

              <div className="hero-annotation">
                <span className="annotation-icon">
                  <Sparkles size={16} />
                </span>
                <span>
                  BUILT FOR CURIOSITY.
                  <br />
                  DESIGNED FOR CLARITY.
                </span>
              </div>

              <div className="hero-bottom">
                <span>EST. 2026</span>
                <span>SCROLL TO EXPLORE ↓</span>
              </div>
            </div>

            <div className="inspector">
              <div className="inspector-top">
                <div className="inspector-kicker">
                  <span className="inspector-dot" />
                  UNIVERSAL TEXT INPUT
                </div>

                <span className="input-label">INPUT / 001</span>
              </div>

              <div className="inspector-title">
                <h2>Inspect your writing.</h2>
                <p>
                  Paste a paragraph and let the model
                  examine its linguistic patterns.
                </p>
              </div>

              <div className="editor-container">
                <div className="editor-toolbar">
                  <span>
                    <FileText size={15} />
                    UNTITLED DOCUMENT
                  </span>
                  <span>PLAIN TEXT</span>
                </div>

                <textarea
                  aria-label="Text to analyze"
                  value={text}
                  onChange={(event) => {
                    setText(event.target.value);
                    setResult(null);
                    setError("");
                  }}
                  placeholder="The story starts with a sentence. Paste your text here..."
                  maxLength={20000}
                  spellCheck={false}
                />

                <div className="editor-footer">
                  <span>
                    {wordCount < 20
                      ? `${20 - wordCount} MORE WORDS REQUIRED`
                      : "READY FOR ANALYSIS"}
                  </span>

                  <span>{wordCount} WORDS / {text.length} CHARS</span>
                </div>
              </div>

              {error && (
                <div className="error-message" role="alert">
                  {error}
                </div>
              )}

              <div className="action-row">
                <button
                  type="button"
                  className="analyze-button"
                  disabled={!canAnalyze}
                  onClick={analyzeText}
                >
                  <ScanSearch size={18} />
                  {loading ? "ANALYZING..." : "RUN ANALYSIS"}
                  <ArrowUpRight size={18} />
                </button>

                <button
                  type="button"
                  className="reset-button"
                  onClick={resetAnalysis}
                  aria-label="Clear text"
                  title="Clear text"
                >
                  <RotateCcw size={18} />
                </button>
              </div>

              <button
                type="button"
                className="example-button"
                onClick={loadExample}
              >
                DON'T HAVE TEXT? LOAD AN EXAMPLE
                <ArrowRight size={15} />
              </button>

              <div className="inspector-bottom">
                <span><ShieldCheck size={15} /> TEXT IS PROCESSED FOR ANALYSIS</span>
                <span>V 1.0</span>
              </div>
            </div>
          </section>

          <section className="results-section" id="results">
            <div className="section-header">
              <div>
                <div className="eyebrow">
                  <span className="eyebrow-line" />
                  02 / ANALYSIS OUTPUT
                </div>
                <h2>The findings<span>.</span></h2>
              </div>

              <span className="section-code">REPORT / 001</span>
            </div>

            {!result ? (
              <div className="empty-results">
                <div className="empty-symbol">
                  <Activity size={30} strokeWidth={1.4} />
                </div>

                <div>
                  <h3>Awaiting your input.</h3>
                  <p>
                    Your analysis will appear here once
                    you submit a paragraph.
                  </p>
                </div>

                <span className="waiting-pill">
                  {loading ? "PROCESSING..." : "STANDBY"}
                </span>
              </div>
            ) : (
              <div className="result-panel">
                <div className="result-top">
                  <div className="result-title-group">
                    <Activity size={20} />
                    <span>WRITING ASSESSMENT</span>
                  </div>

                  <button
                    type="button"
                    className="copy-button"
                    onClick={copyResult}
                  >
                    {copied ? <Check size={16} /> : <Clipboard size={16} />}
                    {copied ? "COPIED" : "COPY REPORT"}
                  </button>
                </div>

                <div className="result-main">
                  <div>
                    <div className="result-eyebrow">
                      CLASSIFICATION RESULT
                    </div>

                    <h3 className={isHuman ? "human-color" : "ai-color"}>
                      {isHuman ? "Human-like." : "AI-like."}
                    </h3>

                    <p>
                      {closeResult
                        ? "This is a close prediction. Interpret the model scores cautiously."
                        : "The model identified patterns associated with this category."}
                    </p>
                  </div>

                  <div className="result-score">
                    {isHuman ? humanScore : aiScore}%
                    <small>MODEL SCORE</small>
                  </div>
                </div>

                <div
                  className="score-bar"
                  aria-label={`Human ${humanScore}%, AI ${aiScore}%`}
                >
                  <div
                    className="human-bar"
                    style={{ width: `${humanScore}%` }}
                  />
                  <div
                    className="ai-bar"
                    style={{ width: `${aiScore}%` }}
                  />
                </div>

                <div className="score-legend">
                  <div>
                    <span className="legend-dot human-dot" />
                    HUMAN / {humanScore}%
                  </div>
                  <div>
                    <span className="legend-dot ai-dot" />
                    AI / {aiScore}%
                  </div>
                </div>

                <div className="result-disclaimer">
                  <ShieldCheck size={17} />
                  {result.disclaimer}
                </div>
              </div>
            )}
          </section>

          <section className="about-section" id="about">
            <div className="section-header">
              <div>
                <div className="eyebrow">
                  <span className="eyebrow-line" />
                  03 / UNDER THE HOOD
                </div>
                <h2>Small model<span>.</span> Big curiosity.</h2>
              </div>
            </div>

            <div className="detail-grid">
              <div className="detail-card">
                <Braces size={21} />
                <span>FEATURE EXTRACTION</span>
                <strong>TF-IDF</strong>
                <p>Text converted into numerical word and phrase features.</p>
              </div>

              <div className="detail-card">
                <Zap size={21} />
                <span>CLASSIFIER</span>
                <strong>Logistic Regression</strong>
                <p>A lightweight supervised machine learning classifier.</p>
              </div>

              <div className="detail-card">
                <BarChart3 size={21} />
                <span>INTERNAL TEST ACCURACY</span>
                <strong>95.95%</strong>
                <p>Measured on 74 held-out Wikipedia-based examples, not general web text.</p>
              </div>
            </div>
          </section>
        </main>

        <footer className="footer">
          <span>TEXTORIGIN / AI TEXT INSPECTION</span>
          <span>
            BUILT WITH PYTHON, SCIKIT-LEARN & REACT
            <GitBranch size={16} />
          </span>
        </footer>
      </div>
    </div>
  );
}

export default App;
