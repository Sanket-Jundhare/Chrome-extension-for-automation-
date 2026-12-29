(() => {
  if (window.__oneclickRecorderInstalled) return;
  window.__oneclickRecorderInstalled = true;

  function accessibleTarget(el) {
    const tag = el.tagName.toLowerCase();
    const roleAttr = el.getAttribute("role");
    const role = (roleAttr ? roleAttr.trim().toLowerCase() : null) ||
      (tag === "a" ? "link" : tag === "button" ? "button" : null);
    const text = (el.getAttribute("aria-label") || el.innerText || el.textContent || "")
      .trim().replace(/\s+/g, " ").slice(0, 180);
    if (!role || !["button", "link"].includes(role) || !text) return null;
    return { role, name: text };
  }

  let appendQueue = Promise.resolve();

  function appendEvent(event) {
    appendQueue = appendQueue.then(async () => {
      const data = await chrome.storage.local.get(["recordingId", "recordedEvents"]);
      if (!data.recordingId) return;
      const events = data.recordedEvents || [];
      events.push(event);
      await chrome.storage.local.set({ recordedEvents: events.slice(-500) });
    }).catch(() => {});
    return appendQueue;
  }

  // Record navigation when a recording starts on the currently visible tab.
  chrome.storage.onChanged.addListener((changes, area) => {
    if (area === "local" && changes.recordingId?.newValue && document.visibilityState === "visible") {
      appendEvent({
        event_type: "navigate",
        url: location.href,
        payload: { title: document.title }
      });
    }
  });

  // Record page navigation when this content script is injected during an active recording.
  chrome.storage.local.get("recordingId").then(({ recordingId }) => {
    if (recordingId) {
      appendEvent({
        event_type: "navigate",
        url: location.href,
        payload: { title: document.title }
      });
    }
  });

  document.addEventListener("click", (event) => {
    const el = event.target instanceof Element ? event.target.closest("button,a,[role='button'],[role='link']") : null;
    if (!el) return;
    const target = accessibleTarget(el);
    if (!target) return;
    appendEvent({
      event_type: "click",
      url: location.href,
      payload: { target }
    });
  }, true);

  document.addEventListener("input", (event) => {
    const el = event.target;
    if (!(el instanceof HTMLInputElement || el instanceof HTMLTextAreaElement || el instanceof HTMLSelectElement)) return;
    if (el instanceof HTMLInputElement && ["password", "hidden", "email", "tel"].includes(el.type)) return;
    // Deliberately record only field metadata, never the typed value.
    appendEvent({
      event_type: "input",
      url: location.href,
      payload: {
        tag: el.tagName.toLowerCase(),
        name: el.getAttribute("name"),
        label: el.getAttribute("aria-label") || "",
        value_recorded: false
      }
    });
  }, true);
})();
