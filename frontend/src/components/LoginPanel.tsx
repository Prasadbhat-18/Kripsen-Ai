"use client";

import { useState } from "react";
import type { FormEvent } from "react";
import {
  GoogleAuthProvider,
  signInWithEmailAndPassword,
  signInWithPopup,
} from "firebase/auth";

import { firebaseAuth } from "@/lib/firebase";

type LoginPanelProps = {
  onAuthSuccess: () => void;
};

export function LoginPanel({ onAuthSuccess }: LoginPanelProps) {
  const [email, setEmail] = useState<string>("");
  const [password, setPassword] = useState<string>("");
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string>("");

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setError("");
    setLoading(true);

    try {
      await signInWithEmailAndPassword(firebaseAuth, email.trim(), password);
      onAuthSuccess();
    } catch (err) {
      const message = err instanceof Error ? err.message : "Authentication failed";
      setError(message);
    } finally {
      setLoading(false);
    }
  };

  const handleGoogleSignIn = async () => {
    setError("");
    setLoading(true);
    try {
      const provider = new GoogleAuthProvider();
      provider.setCustomParameters({ prompt: "select_account" });
      await signInWithPopup(firebaseAuth, provider);
      onAuthSuccess();
    } catch (err) {
      const message = err instanceof Error ? err.message : "Google sign-in failed";
      setError(message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="login-shell">
      <div className="login-panel login-layout">
        <aside className="login-brand">
          <p className="eyebrow">Krypsen Ai</p>
          <h1>Security intelligence that sees the signal in the noise.</h1>
          <div className="brand-pill-row">
            <span>Log Threat Detection</span>
            <span>Privacy-First Analysis</span>
            <span>Actionable AI Insights</span>
          </div>
        </aside>

        <div className="login-auth">
          <h2>Sign in to continue</h2>
          <p className="overview">Use your email account or Google to access the secure workspace.</p>

          <form className="login-form" onSubmit={handleSubmit}>
            <label htmlFor="email">Work Email</label>
            <input
              id="email"
              type="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              placeholder="analyst@company.com"
              required
            />

            <label htmlFor="password">Password</label>
            <input
              id="password"
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              minLength={6}
              placeholder="Minimum 6 characters"
              required
            />

            {error ? <p className="error-banner login-error">{error}</p> : null}

            <button type="submit" className="primary-button" disabled={loading}>
              {loading ? "Authenticating..." : "Sign In With Email"}
            </button>

            <div className="login-divider" role="separator" aria-label="or">
              <span>or</span>
            </div>

            <button
              type="button"
              className="google-button"
              onClick={() => void handleGoogleSignIn()}
              disabled={loading}
            >
              Continue With Google
            </button>
          </form>
        </div>
      </div>
    </section>
  );
}
