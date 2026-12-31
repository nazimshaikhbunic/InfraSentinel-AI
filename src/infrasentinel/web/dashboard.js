"use strict";

(() => {
  let launch = location.hash.slice(1);
  history.replaceState(null, "", "/");
  let session;
  let timer;
  let exiting = false;

  async function request(path, method, headers) {
    const response = await fetch(path, {
      method, headers, credentials: "omit", redirect: "error",
      signal: AbortSignal.timeout(5000)
    });
    if (!response.ok) throw new Error("Local request failed");
    return response;
  }

  document.addEventListener("DOMContentLoaded", async () => {
    const status = document.querySelector("#connection");
    const exit = document.querySelector("#exit");
    const notice = document.querySelector("#notice");
    const links = document.querySelectorAll("[data-target]");

    for (const link of links) {
      link.addEventListener("click", () => {
        for (const item of links) item.removeAttribute("aria-current");
        link.setAttribute("aria-current", "location");
        const target = document.getElementById(link.dataset.target);
        target.focus();
        target.scrollIntoView({block: "nearest"});
      });
    }

    function disconnect(label, message) {
      clearTimeout(timer);
      session = undefined;
      exit.disabled = true;
      status.classList.remove("online");
      status.textContent = label;
      notice.textContent = message;
      notice.hidden = false;
    }

    function lost() {
      disconnect("Disconnected", "Press Ctrl+C in the launch window if it is still running, then relaunch. A refreshed tab cannot reuse the session.");
    }

    async function checkConnection() {
      try {
        await request("/api/overview", "GET", {"X-Session": session});
        if (exiting) return;
        status.textContent = "Local service connected";
        status.classList.add("online");
        exit.disabled = false;
        timer = setTimeout(checkConnection, 15000);
      } catch {
        if (!exiting) lost();
      }
    }

    exit.addEventListener("click", async () => {
      if (!confirm("Stop the local InfraSentinel AI service?")) return;
      exiting = true;
      exit.disabled = true;
      clearTimeout(timer);
      try {
        await request("/api/shutdown", "POST", {"X-Session": session});
        disconnect("Shutting down", "Shutdown requested. You can close this tab.");
      } catch {
        lost();
      }
    });

    if (!launch) return lost();
    try {
      const exchange = request("/api/session", "POST", {"X-Launch": launch});
      launch = "";
      session = (await (await exchange).json()).session;
      await checkConnection();
    } catch {
      lost();
    }
  });
})();
