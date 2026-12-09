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
})();
