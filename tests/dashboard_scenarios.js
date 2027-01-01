"use strict";

(() => {
  const scenario = document.currentScript.dataset.scenario;
  if (scenario === "loopback") {
    window.confirm = () => true;
    document.addEventListener("DOMContentLoaded", () => {
      const status = document.querySelector("#connection");
      const observer = new MutationObserver(() => {
        if (status.classList.contains("online") && !location.hash) {
          document.querySelector("#exit").click();
        } else if (status.textContent === "Shutting down") {
          document.title = "PASS";
          observer.disconnect();
        }
      });
      observer.observe(status, {childList: true});
    });
    return;
  }
  const defer = window.setTimeout.bind(window);
  const settle = () => new Promise(resolve => defer(resolve, 0));
  const timers = new Map();
  let nextId = 0;
  let exchanges = 0;
  let reads = 0;
  let shutdowns = 0;
  let outcome = 200;
  let confirmed = true;
  let pending;
  let invalidRequest = false;

  window.setTimeout = (callback, delay) => {
    timers.set(++nextId, {callback, delay});
    return nextId;
  };
  window.clearTimeout = id => timers.delete(id);
  window.confirm = () => confirmed;
  window.fetch = async (path, {method, headers, signal}) => {
    if (path === "/api/session") {
      exchanges++;
      if (method !== "POST" || headers["X-Launch"] !== "synthetic-launch") invalidRequest = true;
      if (scenario === "exchange") throw new TypeError();
      return Response.json({session: "synthetic-session"});
    }
    if (headers["X-Session"] !== "synthetic-session") invalidRequest = true;
    if (path === "/api/overview" && method === "GET") reads++;
    else if (path === "/api/shutdown" && method === "POST") shutdowns++;
    else invalidRequest = true;
    if (outcome === "offline") throw new TypeError();
    if (outcome === "timeout") throw new DOMException("", "TimeoutError");
    if (outcome === "stall") return new Promise(resolve => { pending = {resolve, signal}; });
    return new Response(null, {status: outcome});
  };

  function expect(condition, message) {
    if (!condition) throw new Error(message);
  }

  async function tick(delay, result) {
    expect(timers.size === 1, "Expected one timer");
    const [id, timer] = timers.entries().next().value;
    expect(timer.delay === delay, "Unexpected delay " + timer.delay);
    timers.delete(id);
    outcome = result;
    timer.callback();
    await settle();
  }

  async function run() {
    const status = document.querySelector("#connection");
    const notice = document.querySelector("#notice");
    const exit = document.querySelector("#exit");
    const connected = () => status.classList.contains("online") && !exit.disabled && notice.hidden;
    const retry = () => notice.querySelector("button");
    await settle();
    expect(!location.hash, "Fragment retained");
    if (scenario === "exchange") {
      expect(exit.disabled && !notice.hidden && !reads && !timers.size, "Exchange retried");
      return;
    }
    if (status.textContent === "Connecting") {
      await new Promise(resolve => {
        const observer = new MutationObserver(() => {
          observer.disconnect();
          resolve();
        });
        observer.observe(status, {childList: true});
      });
    }
    expect(connected(), "Initial connection " + status.textContent);
    await tick(15000, "offline");
    expect(status.textContent === "Reconnecting" && !exit.disabled, "Lost session on transport error");
    if (scenario === "reject") {
      await tick(1000, 403);
      expect(exit.disabled && !timers.size && !retry() && status.textContent === "Session rejected",
             "Rejected session still active");
      return;
    }
    if (scenario === "exit") {
      confirmed = false;
      exit.click();
      expect(!shutdowns, "Cancelled shutdown sent");
      await tick(1000, "stall");
      expect(!timers.size, "Poll scheduled with a read pending");
      confirmed = true;
      outcome = 204;
      exit.click();
      exit.click();
      await settle();
      expect(pending.signal.aborted, "Read not aborted");
      pending.resolve(new Response());
      await settle();
      expect(shutdowns === 1 && !timers.size && exit.disabled && status.textContent === "Shutting down",
             "Late read changed shutdown");
      return;
    }

    await tick(1000, "timeout");
    await tick(2000, 200);
    expect(connected(), "Automatic recovery");
    await tick(15000, 503);
    await tick(1000, "offline");
    await tick(2000, "offline");
    await tick(4000, "offline");
    expect(!timers.size && !exit.disabled && !notice.hidden && retry(), "Retry limit");
    const button = retry();
    outcome = "stall";
    button.click();
    button.click();
    expect(reads === 9 && !timers.size, "Overlapping manual reads");
    pending.resolve(new Response());
    await settle();
    expect(connected(), "Manual recovery");
    await tick(15000, "offline");
    exit.click();
    await settle();
    expect(!timers.size && shutdowns === 1 && status.textContent === "Shutdown unconfirmed",
           "Ambiguous shutdown");
    outcome = 200;
    retry().click();
    await settle();
    expect(connected() && timers.size === 1 && shutdowns === 1, "Retried shutdown instead of read");
    await tick(15000, 401);
    expect(exit.disabled && !timers.size && !retry(), "Unauthorized poll");
  }

  document.addEventListener("DOMContentLoaded", async () => {
    try {
      await run();
      expect(exchanges === 1 && !invalidRequest, "Unexpected request or token");
      expect(!localStorage.length && !sessionStorage.length && !document.cookie, "Persistent data");
      expect(!document.body.textContent.includes("synthetic-"), "Secret displayed");
      document.title = "PASS";
    } catch (error) {
      document.title = "FAIL " + error.message;
    }
  });
})();
