const API = "http://127.0.0.1:8000";

const statusEl = document.getElementById("status");
const startBtn = document.getElementById("start");
const stopBtn = document.getElementById("stop");

async function refresh() {
  const { recordingId } = await chrome.storage.local.get("recordingId");
  statusEl.textContent = recordingId ? `Recording: ${recordingId}` : "Not recording";
}
startBtn.addEventListener("click", async () => {
  try {
    // The MVP uses a client-generated session ID; events are submitted together on stop.
    const recordingId = crypto.randomUUID();
    await chrome.storage.local.set({ recordingId, recordedEvents: [] });
    statusEl.textContent = "Recording started. Browse normally.";
  } catch (e) {
    statusEl.textContent = `Could not start recording: ${e.message}`;
  }
});
stopBtn.addEventListener("click", async () => {
  const data = await chrome.storage.local.get(["recordingId", "recordedEvents"]);
  if (!data.recordingId) {
    statusEl.textContent = "No active recording.";
    return;
  }
  const input = prompt("Name this workflow:", "My browser workflow");
  if (input === null) {
    statusEl.textContent = "Save cancelled. Still recording.";
    return;
  }
  const name = input.trim() || "Recorded workflow";
  try {
    const response = await fetch(`${API}/api/v1/workflows/from-events`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, events: data.recordedEvents || [] })
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.detail || "Could not save workflow");
    await chrome.storage.local.remove(["recordingId", "recordedEvents"]);
    statusEl.textContent = `Saved: ${result.name}`;
  } catch (e) {
    statusEl.textContent = `Save failed: ${e.message}`;
  }
});
refresh();
