"use strict";

(() => {
  let launch = location.hash.slice(1);
  history.replaceState(null, "", "/");
  let session;
  let timer;
  let pendingCheck;
  let exiting = false;
  const retryDelays = [1000, 2000, 4000];
  const relaunch = "Press Ctrl+C in the launch window if it is still running, then relaunch. A refreshed tab cannot reuse the session.";

  async function request(path, method, headers, signal) {
    const timeout = AbortSignal.timeout(5000);
    try {
      return await fetch(path, {
        method, headers, credentials: "omit", redirect: "error",
        signal: signal ? AbortSignal.any([signal, timeout]) : timeout
      });
    } catch {
      return null;
    }
  }

  function unauthorized(response) {
    return response?.status === 401 || response?.status === 403;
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

    function showNotice(label, message) {
      status.classList.remove("online");
      status.textContent = label;
      notice.textContent = message;
      notice.hidden = false;
    }

    function disconnect(label = "Disconnected", message = relaunch) {
      clearTimeout(timer);
      session = undefined;
      exit.disabled = true;
      showNotice(label, message);
    }

    function offerRetry(label, message) {
      showNotice(label, message);
      const retry = document.createElement("button");
      retry.textContent = "Retry connection";
      retry.addEventListener("click", () => {
        showNotice("Reconnecting", "Checking the local service…");
        checkConnection();
      }, {once: true});
      notice.append(" ", retry);
    }

    async function checkConnection(attempt = 0) {
      if (exiting || !session || pendingCheck) return;
      clearTimeout(timer);
      const check = new AbortController();
      pendingCheck = check;
      const response = await request("/api/overview", "GET", {"X-Session": session}, check.signal);
      if (check.signal.aborted) return;
      pendingCheck = undefined;
      if (unauthorized(response)) return disconnect("Session rejected");
      if (response?.ok) {
        notice.hidden = true;
        status.textContent = "Local service connected";
        status.classList.add("online");
        timer = setTimeout(checkConnection, 15000);
      } else if (attempt < retryDelays.length) {
        showNotice("Reconnecting", `Local service unavailable. Retry ${attempt + 1} of ${retryDelays.length} in ${retryDelays[attempt] / 1000} s.`);
        timer = setTimeout(() => checkConnection(attempt + 1), retryDelays[attempt]);
      } else {
        offerRetry("Disconnected", "Automatic retries stopped. Retry here or press Ctrl+C in the launch window to stop the service.");
      }
    }

    exit.addEventListener("click", async () => {
      if (exiting || !session || !confirm("Stop the local InfraSentinel AI service?")) return;
      exiting = true;
      exit.disabled = true;
      clearTimeout(timer);
      pendingCheck?.abort();
      pendingCheck = undefined;
      showNotice("Stopping", "Requesting shutdown…");
      const response = await request("/api/shutdown", "POST", {"X-Session": session});
      if (unauthorized(response)) return disconnect("Session rejected");
      if (response?.ok) return disconnect("Shutting down", "Shutdown requested. You can close this tab.");
      exiting = false;
      exit.disabled = false;
      offerRetry("Shutdown unconfirmed", "Check the launch window. If still running, press Ctrl+C to stop or retry the connection here.");
    });

    if (!launch) return disconnect();
    try {
      const exchange = request("/api/session", "POST", {"X-Launch": launch});
      launch = "";
      const response = await exchange;
      if (!response?.ok) return disconnect();
      session = (await response.json()).session;
    } catch {
      return disconnect();
    }
    if (!session) return disconnect();
    exit.disabled = false;
    await checkConnection();
  });
})();
