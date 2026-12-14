(() => {
  // 1. Reveal Framer appear-animated blocks smoothly (excluding sr-only labels & rmc-card animated layers)
  const hiddenBlocks = Array.from(document.querySelectorAll('[style*="opacity:0"], [style*="opacity: 0"]'))
    .filter((el) => el.getAttribute("data-framer-name") !== "Screen reader label" && !el.closest(".rmc-card"));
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
    const rows = Array.from(document.querySelectorAll('a[data-framer-name="Archive Row"], a.hidm-hub-card, .hidm-hub-grid .rmc-card'));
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

  // 7. Reading Morph Cards (spring-driven Continue Reading cards + scene carousel)
  const rmcCards = Array.from(document.querySelectorAll(".rmc-card"));
  if (rmcCards.length) {
    const R_OUT = 22;
    const INSET = 7;
    const R_IN = R_OUT - INSET;
    const OMEGA = 6;
    const clamp01 = (x) => (x < 0 ? 0 : x > 1 ? 1 : x);
    const lerp = (a, b, t) => a + (b - a) * t;
    const seg = (x, a, b) => {
      const t = clamp01((x - a) / (b - a));
      return t * t * (3 - 2 * t);
    };
    const springStep = (x, v, targetVal, omega, dt) => {
      const d = x - targetVal;
      const c = v + omega * d;
      const e = Math.exp(-omega * dt);
      return [targetVal + (d + c * dt) * e, (c - omega * (d + c * dt)) * e];
    };
    const ringOffset = (j, s, n) => {
      const k = j + n * Math.round((s - j) / n);
      return k - s;
    };
    const lead = (p, k) => 1 - Math.pow(1 - clamp01(p), k);
    const inkCut = (y, h, fb) => {
      const cut = Math.min(Math.max(fb - y, 0), h);
      return [h - cut, cut];
    };

    const mq = window.matchMedia("(prefers-reduced-motion: reduce)");

    rmcCards.forEach((card) => {
      const ghostA = card.querySelector(".rmc-ghost-a");
      const ghostB = card.querySelector(".rmc-ghost-b");
      if (!ghostA || !ghostB) return;

      const L = {
        frame: card.querySelector(".rmc-frame"),
        scrim: card.querySelector(".rmc-scrim"),
        ctl: card.querySelector(".rmc-ctl"),
        title: card.querySelector("[data-rmc-live='title']"),
        author: card.querySelector("[data-rmc-live='author']"),
        btn: card.querySelector(".rmc-btn"),
        btnShadow: card.querySelector(".rmc-btnshadow"),
        glass: card.querySelector(".rmc-glass"),
        solid: card.querySelector(".rmc-solid"),
        labelL: card.querySelector(".rmc-bl-l"),
        labelD: card.querySelector(".rmc-bl-d"),
        syn: card.querySelector(".rmc-live.rmc-syn"),
        slides: Array.from(card.querySelectorAll(".rmc-slide")),
        stats: Array.from(card.querySelectorAll("[data-rmc-live-stat]")),
        dividers: Array.from(card.querySelectorAll("[data-rmc-div]")),
        dots: Array.from(card.querySelectorAll(".rmc-dot")),
      };

      const n = Math.max(L.slides.length, 1);
      const anim = { m: 0, mv: 0, s: 0, sv: 0, raf: 0, last: 0, reduced: mq.matches };
      const target = { m: 0, s: 0 };
      let hovered = false;
      let focusOpen = false;
      let tapped = false;
      let index = 0;
      let geo = null;

      const updateDots = () => {
        const cur = ((index % n) + n) % n;
        L.dots.forEach((dot, j) => dot.setAttribute("aria-current", j === cur ? "true" : "false"));
        L.slides.forEach((img, j) => {
          if (j === cur) {
            img.removeAttribute("aria-hidden");
          } else {
            img.setAttribute("aria-hidden", "true");
          }
        });
      };

      const draw = () => {
        if (!geo) return;
        const s = anim.s;
        const m = seg(anim.m, 0, 1);
        const mf = lead(m, 1.5);
        const mt = lead(m, 2.4);
        const mb = lead(m, 3);
        const at = (p, k) => ({
          x: lerp(p[0].x, p[1].x, k),
          y: lerp(p[0].y, p[1].y, k),
          w: lerp(p[0].w, p[1].w, k),
          h: lerp(p[0].h, p[1].h, k),
        });
        const place = (el, b) => {
          el.style.transform = "translate3d(" + b.x + "px," + b.y + "px,0)";
        };
        const ink = (el, b, fb) => {
          const c = inkCut(b.y, b.h, fb);
          const l = el.children[0];
          const d = el.children[1];
          if (l) l.style.clipPath = "inset(-6px -40px " + c[0] + "px -40px)";
          if (d) d.style.clipPath = "inset(" + c[1] + "px -40px -6px -40px)";
        };

        const f = at(geo.frame, mf);
        const fb = f.y + f.h;
        if (L.frame) {
          place(L.frame, f);
          L.frame.style.width = f.w + "px";
          L.frame.style.height = f.h + "px";
          L.frame.style.borderRadius = lerp(R_OUT + 1, R_IN, mf) + "px";
        }
        if (L.scrim) L.scrim.style.opacity = String(1 - seg(m, 0, 0.5));
        const ctl = seg(m, 0.9, 1);
        if (L.ctl) {
          L.ctl.style.opacity = String(ctl);
          L.ctl.style.pointerEvents = ctl > 0.6 ? "auto" : "none";
        }
        L.slides.forEach((img, j) => {
          const o = ringOffset(j, s, n);
          const near = Math.abs(o) < 0.999;
          img.style.transform = "translate3d(" + (near ? o * f.w : 2 * f.w) + "px,0,0)";
          img.style.visibility = near ? "visible" : "hidden";
        });

        const t = at(geo.title, mt);
        if (L.title) {
          place(L.title, t);
          L.title.style.width = t.w + 1 + "px";
          L.title.style.fontSize = lerp(21, 24, mt) + "px";
          ink(L.title, t, fb);
        }
        const a = at(geo.author, mt);
        if (L.author) {
          place(L.author, a);
          L.author.style.width = a.w + 1 + "px";
          ink(L.author, a, fb);
        }
        const b = at(geo.btn, mb);
        const cut = inkCut(b.y, b.h, fb);
        if (L.btn) {
          place(L.btn, b);
          L.btn.style.width = b.w + "px";
          L.btn.style.height = b.h + "px";
        }
        if (L.btnShadow) {
          place(L.btnShadow, b);
          L.btnShadow.style.width = b.w + "px";
          L.btnShadow.style.height = b.h + "px";
          L.btnShadow.style.opacity = String(cut[1] / Math.max(b.h, 1));
        }
        const topClip = "inset(0 0 " + cut[0] + "px 0)";
        const bottomClip = "inset(" + cut[1] + "px 0 0 0)";
        if (L.glass) L.glass.style.clipPath = topClip;
        if (L.labelL) L.labelL.style.clipPath = topClip;
        if (L.solid) L.solid.style.clipPath = bottomClip;
        if (L.labelD) L.labelD.style.clipPath = bottomClip;

        geo.stats.forEach((p, i) => {
          const el = L.stats[i];
          if (!el) return;
          const r = at(p, m);
          place(el, r);
          const restOnly = el.getAttribute("data-rest-only") === "1";
          el.style.opacity = String(restOnly ? 1 - seg(m, 0, 0.25) : 1);
          ink(el, r, fb);
        });
        geo.dividers.forEach((d, i) => {
          const el = L.dividers[i];
          if (!el) return;
          place(el, d);
          el.style.height = d.h + "px";
          el.style.opacity = String(1 - seg(m, 0, 0.2));
        });
        const syn = seg(m, 0.84, 1);
        if (L.syn && geo.synopsis) {
          L.syn.style.transform = "translate3d(" + geo.synopsis.x + "px," + (geo.synopsis.y + (1 - syn) * 8) + "px,0)";
          L.syn.style.width = geo.synopsis.w + "px";
          L.syn.style.opacity = String(syn);
        }
      };

      const measure = () => {
        const cr = card.getBoundingClientRect();
        if (!cr.width || !cr.height) return;
        const r = (el) => {
          if (!el) return { x: 0, y: 0, w: 0, h: 0 };
          const q = el.getBoundingClientRect();
          return { x: q.left - cr.left, y: q.top - cr.top, w: q.width, h: q.height };
        };
        const statsA = Array.from(ghostA.querySelectorAll(".rmc-gs")).map(r);
        const statsBEls = Array.from(ghostB.querySelectorAll(".rmc-gs")).map(r);
        let bi = 0;
        const pairs = statsA.map((sa, i) => {
          const liveEl = L.stats[i];
          const restOnly = liveEl && liveEl.getAttribute("data-rest-only") === "1";
          if (restOnly) {
            const prev = statsBEls[Math.max(bi - 1, 0)] || sa;
            const prevA = statsA[Math.max(i - 1, 0)];
            return [sa, { x: prev.x + (sa.x - prevA.x), y: prev.y, w: sa.w, h: sa.h }];
          }
          const sb = statsBEls[bi++] || sa;
          return [sa, sb];
        });
        geo = {
          frame: [{ x: -1, y: -1, w: cr.width + 2, h: cr.height + 2 }, r(ghostB.querySelector(".rmc-gframe"))],
          title: [r(ghostA.querySelector(".rmc-t")), r(ghostB.querySelector(".rmc-t"))],
          author: [r(ghostA.querySelector(".rmc-a")), r(ghostB.querySelector(".rmc-a"))],
          btn: [r(ghostA.querySelector(".rmc-gbtn")), r(ghostB.querySelector(".rmc-gbtn"))],
          stats: pairs,
          dividers: Array.from(ghostA.querySelectorAll(".rmc-gdiv")).map(r),
          synopsis: r(ghostB.querySelector(".rmc-syn")),
        };
        draw();
      };

      const kick = () => {
        if (anim.raf) return;
        anim.last = 0;
        const step = (now) => {
          const dt = anim.last ? Math.min((now - anim.last) / 1000, 1 / 30) : 1 / 60;
          anim.last = now;
          if (anim.reduced) {
            anim.m = target.m; anim.mv = 0; anim.s = target.s; anim.sv = 0;
          } else {
            const mm = springStep(anim.m, anim.mv, target.m, OMEGA, dt);
            anim.m = mm[0]; anim.mv = mm[1];
            const ss = springStep(anim.s, anim.sv, target.s, 7.5, dt);
            anim.s = ss[0]; anim.sv = ss[1];
          }
          const settled =
            Math.abs(anim.m - target.m) < 5e-4 &&
            Math.abs(anim.mv) < 5e-3 &&
            Math.abs(anim.s - target.s) < 5e-4 &&
            Math.abs(anim.sv) < 5e-3;
          if (settled) {
            anim.m = target.m; anim.mv = 0; anim.s = target.s; anim.sv = 0;
          }
          draw();
          anim.raf = settled ? 0 : requestAnimationFrame(step);
        };
        anim.raf = requestAnimationFrame(step);
      };

      const syncOpen = () => {
        const isOpen = hovered || focusOpen || tapped;
        card.setAttribute("data-open", isOpen ? "true" : "false");
        target.m = isOpen ? 1 : 0;
        kick();
      };

      const go = (delta) => {
        index += delta;
        target.s = index;
        updateDots();
        kick();
      };

      const goTo = (j) => {
        const cur = ((index % n) + n) % n;
        let d = j - cur;
        if (d > n / 2) d -= n;
        if (d < -n / 2) d += n;
        go(d);
      };

      card.addEventListener("pointerenter", (e) => {
        if (e.pointerType === "mouse") { hovered = true; syncOpen(); }
      });
      card.addEventListener("pointerleave", (e) => {
        if (e.pointerType === "mouse") { hovered = false; syncOpen(); }
      });
      card.addEventListener("pointerup", (e) => {
        if (e.pointerType === "mouse") return;
        if (e.target.closest("button, a")) return;
        tapped = !tapped;
        syncOpen();
      });
      card.addEventListener("focusin", (e) => {
        let visible = false;
        try { visible = e.target.matches(":focus-visible"); } catch (_) { visible = true; }
        if (visible) { focusOpen = true; syncOpen(); }
      });
      card.addEventListener("focusout", (e) => {
        if (!card.contains(e.relatedTarget)) { focusOpen = false; syncOpen(); }
      });
      card.addEventListener("keydown", (e) => {
        if (e.key === "Escape") { focusOpen = false; tapped = false; syncOpen(); return; }
        const isOpen = hovered || focusOpen || tapped;
        if (!isOpen) return;
        if (e.key === "ArrowRight") { e.preventDefault(); go(1); }
        else if (e.key === "ArrowLeft") { e.preventDefault(); go(-1); }
      });

      const prevBtn = card.querySelector("[data-rmc-prev]");
      const nextBtn = card.querySelector("[data-rmc-next]");
      if (prevBtn) prevBtn.addEventListener("click", (e) => { e.stopPropagation(); go(-1); });
      if (nextBtn) nextBtn.addEventListener("click", (e) => { e.stopPropagation(); go(1); });
      L.dots.forEach((dot, j) => {
        dot.addEventListener("click", (e) => { e.stopPropagation(); goTo(j); });
      });

      document.addEventListener("pointerdown", (e) => {
        if (tapped && !card.contains(e.target)) { tapped = false; syncOpen(); }
      });

      mq.addEventListener("change", () => { anim.reduced = mq.matches; });

      measure();
      if ("ResizeObserver" in window) {
        const ro = new ResizeObserver(() => measure());
        ro.observe(card);
        card.querySelectorAll(".rmc-ghost .rmc-t, .rmc-ghost .rmc-a, .rmc-ghost .rmc-gbtn, .rmc-ghost .rmc-gs, .rmc-ghost .rmc-syn, .rmc-ghost .rmc-gframe")
          .forEach((el) => ro.observe(el));
      }
      if (document.fonts && document.fonts.ready) {
        document.fonts.ready.then(() => measure());
      }
      updateDots();
    });
  }
})();
