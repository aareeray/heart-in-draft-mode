(() => {
  // 1. Reveal Framer appear-animated blocks smoothly (excluding sr-only labels)
  const hiddenBlocks = Array.from(document.querySelectorAll('[style*="opacity:0"], [style*="opacity: 0"]'))
    .filter((el) => el.getAttribute("data-framer-name") !== "Screen reader label");
  const revealEl = (el) => {
    if (el.dataset.hidmRevealed) return;
    el.dataset.hidmRevealed = "1";
    const isBook = el.closest('[data-framer-name="Letter Book"]');
    if (isBook) {
      el.classList.add("hidm-book-inner");
      el.style.opacity = "1";
      el.style.transform = "translateY(0px) rotateX(-24deg) rotateZ(0deg) translateX(0px)";
    } else {
      el.classList.add("hidm-reveal");
      el.style.opacity = "1";
      el.style.transform = "none";
    }
  };

  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver((entries) => {
      for (const entry of entries) {
        if (entry.isIntersecting) {
          revealEl(entry.target);
          io.unobserve(entry.target);
        }
      }
    }, { threshold: 0.05, rootMargin: "40px 0px" });
    hiddenBlocks.forEach((el) => {
      if (el.closest('[data-framer-name="Stack"]')) {
        revealEl(el);
      } else {
        io.observe(el);
      }
    });
    // Fallback so elements near top or below viewport settle cleanly
    setTimeout(() => hiddenBlocks.forEach(revealEl), 1200);
  } else {
    hiddenBlocks.forEach(revealEl);
  }

  // 2. Reading progress bar on letter pages
  const bar = document.querySelector(".marginalia-progress-fill");
  if (bar) {
    const updateProgress = () => {
      const doc = document.documentElement;
      const scrollTop = window.scrollY || doc.scrollTop;
      const maxScroll = Math.max(1, doc.scrollHeight - window.innerHeight);
      const pct = Math.min(1, Math.max(0, scrollTop / maxScroll));
      bar.style.transform = "scaleX(" + pct.toFixed(4) + ")";
    };
    window.addEventListener("scroll", updateProgress, { passive: true });
    updateProgress();
  }

  // 3. Newsletter subscribe form handler (works across sidebar, home, and /sign-up)
  document.querySelectorAll("form").forEach((form) => {
    form.setAttribute("data-framer-form-hydrated", "true");
    form.addEventListener("submit", async (ev) => {
      ev.preventDefault();
      const emailInput = form.querySelector('input[type="email"], input[name="email"]');
      const email = emailInput ? emailInput.value.trim() : "";
      if (!email || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
        if (emailInput) {
          emailInput.focus();
          emailInput.reportValidity?.();
        }
        return;
      }

      // Check honeypot fields
      const honeypots = Array.from(form.querySelectorAll('input[type="text"]'));
      if (honeypots.some((hp) => hp.value && hp.value.trim() !== "")) {
        return;
      }

      const btn = form.querySelector('button[type="submit"], button');
      const labelSpan = btn ? btn.querySelector("span") : null;
      const origLabel = labelSpan ? labelSpan.textContent : "";
      if (btn) {
        btn.disabled = true;
        btn.style.opacity = "0.7";
      }
      if (labelSpan) labelSpan.textContent = "Subscribing…";

      let msg = form.parentElement.querySelector(".hidm-subscribe-status");
      if (!msg) {
        msg = document.createElement("p");
        msg.className = "hidm-subscribe-status";
        form.parentElement.appendChild(msg);
      }

      try {
        const resp = await fetch("/_api/forms/subscribe", {
          method: "POST",
          headers: { "Content-Type": "application/json", Accept: "application/json" },
          body: JSON.stringify({
            email,
            sourcePage: window.location.pathname,
            subscribedAt: new Date().toISOString(),
          }),
        });
        const data = await resp.json().catch(() => ({}));
        if (resp.ok && data.ok) {
          form.reset();
          try { localStorage.setItem("hidm_subscribed_email", email); } catch (_) {}
          msg.style.color = "var(--token-sOPqJHfMr, #e8501c)";
          msg.textContent = "Subscribed — thank you for reading Heart in Draft Mode.";
        } else {
          msg.style.color = "#b91c1c";
          msg.textContent = data.error || "Could not subscribe right now — please try again.";
        }
      } catch (_) {
        msg.style.color = "#b91c1c";
        msg.textContent = "Network error — please try again in a moment.";
      } finally {
        if (btn) {
          btn.disabled = false;
          btn.style.opacity = "1";
        }
        if (labelSpan && origLabel) labelSpan.textContent = origLabel;
      }
    });
  });

  // 4. Typo-tolerant fuzzy search in The Archive & Topic Hubs
  const searchInput = document.getElementById("hidm-archive-filter");
  const countBadge = document.getElementById("hidm-archive-count");
  if (searchInput) {
    const rows = Array.from(document.querySelectorAll('a[data-framer-name="Archive Row"], a.hidm-hub-card'));
    const norm = (s) => (s || "").toLowerCase().normalize("NFKD").replace(/[^a-z0-9\u0980-\u09ff\s]/g, " ").replace(/\s+/g, " ").trim();
    const editDist = (a, b) => {
      if (Math.abs(a.length - b.length) > 2) return 99;
      const dp = Array.from({ length: a.length + 1 }, (_, i) => i);
      for (let j = 1; j <= b.length; j++) {
        let prev = dp[0];
        dp[0] = j;
        for (let i = 1; i <= a.length; i++) {
          const cur = dp[i];
          dp[i] = a[i - 1] === b[j - 1] ? prev : 1 + Math.min(prev, dp[i], dp[i - 1]);
          prev = cur;
        }
      }
      return dp[a.length];
    };
    const fuzzyMatch = (haystack, query) => {
      const q = norm(query);
      if (!q) return true;
      const h = norm(haystack);
      if (h.includes(q)) return true;
      const hWords = h.split(" ");
      const qTokens = q.split(" ");
      return qTokens.every((qt) =>
        hWords.some((hw) => hw.includes(qt) || (qt.length >= 4 && editDist(qt, hw.slice(0, qt.length + 1)) <= 1) || (qt.length >= 5 && editDist(qt, hw) <= 2))
      );
    };
    const applyFilter = () => {
      const q = searchInput.value;
      let shown = 0;
      rows.forEach((row) => {
        const hay = row.dataset.search || row.textContent;
        const ok = fuzzyMatch(hay, q);
        row.style.display = ok ? "" : "none";
        if (ok) shown++;
      });
      if (countBadge) countBadge.textContent = shown + " of " + rows.length;
    };
    searchInput.addEventListener("input", applyFilter);
    const params = new URLSearchParams(window.location.search);
    if (params.get("q")) {
      searchInput.value = params.get("q");
      applyFilter();
    }
  }

  // 5. Real human visitor counter in footer (bot-filtered, zero fake numbers)
  const visitorEls = Array.from(document.querySelectorAll("[data-hidm-visitors]"));
  if (visitorEls.length > 0) {
    const setVisitorText = (val) => {
      const text = typeof val === "number" && Number.isFinite(val) ? val.toLocaleString("en-US") : "—";
      visitorEls.forEach((el) => {
        el.textContent = text;
      });
    };

    fetch("/api/visitors", { method: "GET", cache: "no-store" })
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        if (d && d.ok && typeof d.count === "number") setVisitorText(d.count);
      })
      .catch(() => {});

    const alreadyCounted = (() => {
      try {
        return localStorage.getItem("hidm_visitor_counted_v1") === "1";
      } catch {
        return false;
      }
    })();

    const isAutomated =
      navigator.webdriver === true ||
      /headless|phantom|playwright|puppeteer|selenium|webdriver|bot|crawl|spider/i.test(navigator.userAgent || "") ||
      window.screen.width < 200 ||
      window.screen.height < 200;

    if (!alreadyCounted && !isAutomated) {
      const mountedAt = Date.now();
      let sent = false;
      const events = ["pointerdown", "pointermove", "touchstart", "keydown", "wheel", "scroll"];

      const onHumanActivity = (ev) => {
        if (sent || document.visibilityState !== "visible") return;
        const dt = Date.now() - mountedAt;
        if (dt < 80) return;
        sent = true;
        events.forEach((name) => window.removeEventListener(name, onHumanActivity, true));

        fetch("/api/visitors", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            sw: window.screen.width,
            sh: window.screen.height,
            langs: Array.isArray(navigator.languages) ? navigator.languages.slice(0, 3) : [navigator.language || "en"],
            webdriver: Boolean(navigator.webdriver),
            eventType: ev.type,
            dt,
          }),
        })
          .then((r) => (r.ok ? r.json() : null))
          .then((d) => {
            if (d && d.ok && typeof d.count === "number") {
              setVisitorText(d.count);
              try {
                localStorage.setItem("hidm_visitor_counted_v1", "1");
              } catch {}
            }
          })
          .catch(() => {});
      };

      events.forEach((name) => window.addEventListener(name, onHumanActivity, { capture: true, passive: true }));
    }
  }

  // 6. Reader Share buttons (Copy Link clipboard + feedback state)
  const copyButtons = Array.from(document.querySelectorAll("[data-hidm-copy-url]"));
  if (copyButtons.length) {
    const fallbackCopy = (text) => {
      const ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.position = "fixed";
      ta.style.top = "-9999px";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      let ok = false;
      try {
        ok = document.execCommand("copy");
      } catch (_) {}
      ta.remove();
      return ok;
    };

    copyButtons.forEach((btn) => {
      const defaultLabel = btn.textContent || "Copy Link";
      let resetTimer = null;
      btn.addEventListener("click", async () => {
        const targetUrl = btn.getAttribute("data-hidm-copy-url") || window.location.href;
        let copied = false;
        try {
          if (navigator.clipboard && window.isSecureContext) {
            await navigator.clipboard.writeText(targetUrl);
            copied = true;
          }
        } catch (_) {}
        if (!copied) {
          copied = fallbackCopy(targetUrl);
        }
        if (copied) {
          btn.textContent = "Copied ✓";
          btn.classList.add("is-copied");
          if (resetTimer) window.clearTimeout(resetTimer);
          resetTimer = window.setTimeout(() => {
            btn.textContent = defaultLabel;
            btn.classList.remove("is-copied");
          }, 2000);
        }
      });
    });
  }
})();
