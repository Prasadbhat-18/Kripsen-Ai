"use client";

import { useEffect, useMemo, useState } from "react";
import type { User } from "firebase/auth";
import { onAuthStateChanged, signOut } from "firebase/auth";

import { InputPanel } from "@/components/InputPanel";
import { LoginPanel } from "@/components/LoginPanel";
import { LogViewer } from "@/components/LogViewer";
import { ResultDashboard } from "@/components/ResultDashboard";
import { analyzeContent, API_BASE_URL } from "@/lib/api";
import { firebaseAuth, initFirebaseAnalytics } from "@/lib/firebase";
import { persistSubmission } from "@/lib/ingestionStore";
import type { AnalyzeRequest, AnalyzeResponse } from "@/lib/types";

export default function HomePage() {
  const [user, setUser] = useState<User | null>(null);
  const [authLoading, setAuthLoading] = useState<boolean>(true);
  const [result, setResult] = useState<AnalyzeResponse | null>(null);
  const [sourceContent, setSourceContent] = useState<string>("");
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string>("");
  const [warning, setWarning] = useState<string>("");
  const [progressText, setProgressText] = useState<string>("");

  const detectedCount = useMemo(() => result?.detected_items.length ?? 0, [result]);

  useEffect(() => {
    void initFirebaseAnalytics();

    const unsub = onAuthStateChanged(firebaseAuth, (nextUser) => {
      setUser(nextUser);
      setAuthLoading(false);
    });

    return () => unsub();
  }, []);

  const handleAnalyze = async (payload: AnalyzeRequest, sourceFile: File | null) => {
    if (!user) {
      setError("Please sign in to submit and store data.");
      return;
    }

    try {
      setLoading(true);
      setError("");
      setWarning("");
      setProgressText("Securing submission in Firebase (best effort)...");
      setSourceContent(payload.content);

      try {
        await Promise.race([
          persistSubmission(user.uid, payload, sourceFile),
          new Promise((_, reject) =>
            setTimeout(
              () => reject(new Error("Firebase storage is slow right now; continuing with analysis only.")),
              4000,
            ),
          ),
        ]);
      } catch (persistError) {
        const persistMessage =
          persistError instanceof Error ? persistError.message : "Submission storage unavailable.";

        const isValidationIssue =
          typeof persistMessage === "string" &&
          (persistMessage.startsWith("Unsupported file type") ||
            persistMessage.startsWith("File exceeds 10MB"));

        if (isValidationIssue) {
          setError(persistMessage);
          setResult(null);
          setProgressText("");
          setLoading(false);
          return;
        }

        setWarning(persistMessage);
      }

      setProgressText("Running AI security analysis...");
      const response = await analyzeContent(payload);
      setResult(response);
      setProgressText("Analysis complete.");
    } catch (err) {
      const message = err instanceof Error ? err.message : "Unexpected request error.";
      setError(message);
      setResult(null);
      setProgressText("");
    } finally {
      setLoading(false);
      setTimeout(() => setProgressText(""), 1800);
    }
  };

  if (authLoading) {
    return (
      <main className="login-shell">
        <div className="login-panel">
          <h1>Loading Krypsen Ai...</h1>
          <p className="hero-copy">Preparing secure authentication context.</p>
        </div>
      </main>
    );
  }

  if (!user) {
    return <LoginPanel onAuthSuccess={() => setError("")} />;
  }

  return (
    <main className="app-shell">
      <header className="hero">
        <p className="eyebrow">Krypsen Ai</p>
        <h1>Analyze risky content before it becomes an incident.</h1>
        <p className="hero-copy">
          Hybrid regex + anomaly intelligence that scores risk, applies policy decisions, and surfaces explainable
          insights.
        </p>
        <div className="hero-meta">
          <span>Backend: {API_BASE_URL}</span>
          <span>Detected items: {detectedCount}</span>
          <span>Signed in as: {user.email ?? user.uid}</span>
          <button className="ghost-button" type="button" onClick={() => void signOut(firebaseAuth)}>
            Sign Out
          </button>
        </div>
      </header>

      {error ? <p className="error-banner">{error}</p> : null}
      {!error && warning ? <p className="warning-banner">{warning}</p> : null}
      {!error && progressText ? <p className="progress-banner">{progressText}</p> : null}

      <section className="content-grid">
        <InputPanel onSubmit={handleAnalyze} loading={loading} loadingLabel={progressText || "Analyzing..."} />
        <ResultDashboard result={result} />
      </section>

      {result && sourceContent ? <LogViewer content={sourceContent} items={result.detected_items} /> : null}
    </main>
  );
}
