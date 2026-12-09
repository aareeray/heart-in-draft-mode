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

  // 3. Local newsletter subscribe form handler
  document.querySelectorAll("form").forEach((form) => {
    form.addEventListener("submit", async (ev) => {
      ev.preventDefault();
      const emailInput = form.querySelector('input[type="email"], input[name="email"]');
      if (emailInput && !emailInput.value.trim()) {
        emailInput.focus();
        return;
      }
      const btn = form.querySelector('button[type="submit"], button');
      const originalText = btn ? btn.textContent : "";
      if (btn) btn.disabled = true;
      try {
        const fd = new FormData(form);
        const resp = await fetch("/_api/forms/subscribe", { method: "POST", body: fd });
        if (resp.ok) {
          form.reset();
          let msg = form.parentElement.querySelector(".hidm-subscribe-status");
          if (!msg) {
            msg = document.createElement("p");
            msg.className = "hidm-subscribe-status";
            form.parentElement.appendChild(msg);
          }
          msg.textContent = "Subscribed — thank you for reading Heart in Draft Mode.";
        }
      } catch (_) {
        // ignore
      } finally {
        if (btn) {
          btn.disabled = false;
          if (originalText) btn.textContent = originalText;
        }
      }
    });
  });

  // 4. Typo-tolerant fuzzy search in The Archive
  const searchInput = document.getElementById("hidm-archive-filter");
  const countBadge = document.getElementById("hidm-archive-count");
  if (searchInput) {
    const rows = Array.from(document.querySelectorAll('a[data-framer-name="Archive Row"]'));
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
})();
