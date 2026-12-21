import { useCallback, useEffect, useState } from "react";

import { backendUrl, fetchHealth, type HealthResponse } from "./lib/api";

type ConnectionState = "checking" | "online" | "offline";

export default function App() {
  const [state, setState] = useState<ConnectionState>("checking");
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const check = useCallback(async (signal: AbortSignal) => {
    setState("checking");
    try {
      const body = await fetchHealth(signal);
      setHealth(body);
      setError(null);
      setState(body.status === "ok" ? "online" : "offline");
    } catch (err) {
      if (signal.aborted) return;
      setHealth(null);
      setError(err instanceof Error ? err.message : String(err));
      setState("offline");
    }
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    check(controller.signal);
    const timer = setInterval(() => check(controller.signal), 10_000);
    return () => {
      controller.abort();
      clearInterval(timer);
    };
  }, [check]);

  const badge =
    state === "online"
      ? "bg-emerald-500/15 text-emerald-400 ring-emerald-500/30"
      : state === "offline"
        ? "bg-rose-500/15 text-rose-400 ring-rose-500/30"
        : "bg-amber-500/15 text-amber-400 ring-amber-500/30";

  return (
    <main className="min-h-screen bg-slate-950 text-slate-100">
      <div className="mx-auto flex min-h-screen max-w-3xl flex-col justify-center px-6 py-16">
        <p className="text-sm font-medium uppercase tracking-widest text-indigo-400">
          Autonomous software engineering platform
        </p>
        <h1 className="mt-3 text-5xl font-bold tracking-tight">RepoPilot</h1>
        <p className="mt-4 max-w-xl text-lg text-slate-400">
          Policy-driven, transparent agent workflows that investigate issues, propose fixes,
          run tests and open human-approved pull requests.
        </p>

        <section className="mt-10 rounded-xl border border-slate-800 bg-slate-900/60 p-6">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-semibold">Backend connection</h2>
            <span
              className={`inline-flex items-center gap-2 rounded-full px-3 py-1 text-xs font-semibold ring-1 ${badge}`}
              role="status"
              data-state={state}
            >
              <span className="h-1.5 w-1.5 rounded-full bg-current" />
              {state === "checking" ? "Checking…" : state === "online" ? "Connected" : "Disconnected"}
            </span>
          </div>

          <dl className="mt-4 grid gap-2 text-sm text-slate-300 sm:grid-cols-2">
            <div>
              <dt className="text-slate-500">API base URL</dt>
              <dd className="font-mono text-xs">{backendUrl}</dd>
            </div>
            <div>
              <dt className="text-slate-500">Environment</dt>
              <dd className="font-mono text-xs">{health?.environment ?? "—"}</dd>
            </div>
            <div>
              <dt className="text-slate-500">API version</dt>
              <dd className="font-mono text-xs">{health?.version ?? "—"}</dd>
            </div>
            <div>
              <dt className="text-slate-500">Server time</dt>
              <dd className="font-mono text-xs">{health?.timestamp ?? "—"}</dd>
            </div>
          </dl>

          {state === "offline" && (
            <p className="mt-4 rounded-lg border border-rose-500/30 bg-rose-500/10 p-3 text-xs text-rose-300">
              Cannot reach the backend.{" "}
              {error ? <span className="font-mono">{error}</span> : null}
              <span>
                {" "}
                Start it with{" "}
                <code className="font-mono">uvicorn app.main:app --reload</code> in{" "}
                <code className="font-mono">backend/</code>, and verify{" "}
                <code className="font-mono">VITE_API_URL</code>.
              </span>
            </p>
          )}
        </section>

        <p className="mt-8 text-xs text-slate-600">
          Phase 1 foundation. Agents, workflows and the dashboard arrive in later phases.
        </p>
      </div>
    </main>
  );
}
