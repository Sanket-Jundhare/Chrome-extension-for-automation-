"use client";

import { useEffect, useState } from "react";

const API = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

type Workflow = {
  id: string;
  name: string;
  definition: { workflow?: { steps?: Array<{ id: string; type: string; url?: string; target?: { role: string; name: string } }> } };
  created_at: string;
};

export default function Home() {
  const [workflows, setWorkflows] = useState<Workflow[]>([]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState("");

  async function load() {
    try {
      const res = await fetch(`${API}/api/v1/workflows`, { cache: "no-store" });
      if (!res.ok) throw new Error("Backend returned an error");
      setWorkflows(await res.json());
      setError("");
    } catch {
      setError("Cannot reach the backend. Start FastAPI on port 8000.");
    }
  }

  async function run(id: string) {
    setBusy(id);
    setError("");
    try {
      const res = await fetch(`${API}/api/v1/workflows/${id}/run`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ headless: false })
      });
      const contentType = res.headers.get("content-type") || "";
      const data = contentType.includes("application/json") ? await res.json() : null;
      if (!res.ok) {
        throw new Error(data?.detail || `Execution failed (HTTP ${res.status})`);
      }
      alert(`Workflow completed. Final page: ${data?.result?.final_url ?? "unknown"}`);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Execution failed");
    } finally {
      setBusy("");
      load();
    }
  }

  useEffect(() => { load(); }, []);

  return (
    <main>
      <header>
        <div className="brand">◈ OneClick AI</div>
        <span className="muted">MVP v0.1 · Local development</span>
      </header>

      <section className="hero">
        <h1>Record once. Automate again.</h1>
        <p>Capture browser actions, turn them into reusable workflows, and replay them with one click.</p>
        <button className="btn" onClick={load}>Refresh workflows</button>
      </section>

      <div className="workflow" style={{ marginBottom: 16 }}>
        <div>
          <h2>Your workflows</h2>
          <span className="muted">{workflows.length} saved workflow(s)</span>
        </div>
      </div>

      {error && <div className="error">{error}</div>}

      {workflows.length === 0 ? (
        <section className="card">
          <h3>No workflows yet</h3>
          <p className="muted">Load the OneClick AI Recorder extension in Chrome, start recording, browse a test website, then stop and save.</p>
          <ol>
            <li>Open <code>chrome://extensions</code>.</li>
            <li>Enable Developer mode.</li>
            <li>Load unpacked → choose the <code>extension</code> folder.</li>
            <li>Pin the extension and record a test website.</li>
          </ol>
        </section>
      ) : (
        <section className="grid">
          {workflows.map((workflow) => {
            const steps = workflow.definition.workflow?.steps || [];
            return (
              <article className="card" key={workflow.id}>
                <div className="workflow">
                  <h3>{workflow.name}</h3>
                  <span className="pill">Saved</span>
                </div>
                <p className="muted">{steps.length} replayable step(s)</p>
                <pre>{steps.map(s => `${s.type}${s.url ? `: ${s.url}` : s.target ? `: ${s.target.name}` : ""}`).join("\n")}</pre>
                <button className="btn" disabled={busy === workflow.id} onClick={() => run(workflow.id)}>
                  {busy === workflow.id ? "Running..." : "▶ Run workflow"}
                </button>
              </article>
            );
          })}
        </section>
      )}
    </main>
  );
}
