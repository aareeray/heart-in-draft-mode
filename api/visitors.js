import { createHash } from "node:crypto";
import { head, list, put } from "@vercel/blob";

const BOT_UA_RE =
  /bot|crawl|spider|slurp|mediapartners|adsbot|bingpreview|facebookexternalhit|facebot|whatsapp|telegram|twitterbot|linkedinbot|discordbot|slackbot|vkshare|applebot|yandex|baidu|duckduck|sogou|exabot|ia_archiver|semrush|ahrefs|mj12bot|dotbot|petalbot|bytespider|gptbot|oai-searchbot|chatgpt-user|claudebot|anthropic|perplexitybot|ccbot|headless|phantomjs|playwright|puppeteer|selenium|webdriver|cypress|nightmare|htmlunit|curl|wget|python|urllib|requests|httpx|aiohttp|scrapy|node-fetch|undici|axios|go-http-client|java\/|okhttp|ruby|perl|php|postman|insomnia|httpie|uptimerobot|pingdom|statuscake|datadog|newrelic|site24x7|lighthouse|pagespeed|gtmetrix|chrome-lighthouse/i;

const VALID_EVENTS = new Set([
  "pointermove",
  "pointerdown",
  "touchstart",
  "keydown",
  "wheel",
  "scroll",
]);

function getClientIp(req) {
  const realIp = req.headers["x-real-ip"];
  if (typeof realIp === "string" && realIp.trim()) return realIp.trim();
  const fwd = req.headers["x-forwarded-for"];
  if (typeof fwd === "string" && fwd.trim()) return fwd.split(",")[0].trim();
  return req.socket?.remoteAddress || "unknown";
}

function getBrowserFamily(ua) {
  if (/Edg\//i.test(ua)) return "Edge";
  if (/OPR\/|Opera/i.test(ua)) return "Opera";
  if (/Firefox\//i.test(ua)) return "Firefox";
  if (/Chrome\/|CriOS\//i.test(ua)) return "Chrome";
  if (/Safari\//i.test(ua)) return "Safari";
  return "Other";
}

function getOsFamily(ua) {
  if (/Windows/i.test(ua)) return "Windows";
  if (/iPhone|iPad|iPod/i.test(ua)) return "iOS";
  if (/Android/i.test(ua)) return "Android";
  if (/Mac OS X|Macintosh/i.test(ua)) return "macOS";
  if (/Linux/i.test(ua)) return "Linux";
  return "Other";
}

function isAllowedOrigin(req) {
  const origin = String(req.headers.origin || "");
  const referer = String(req.headers.referer || "");
  const check = origin || referer;
  if (!check) return false;
  try {
    const u = new URL(check);
    return (
      u.hostname === "heartindraftmode.me" ||
      u.hostname === "www.heartindraftmode.me" ||
      u.hostname.endsWith(".vercel.app") ||
      u.hostname === "localhost" ||
      u.hostname === "127.0.0.1"
    );
  } catch {
    return false;
  }
}

function visitorIdFrom(req) {
  const ip = getClientIp(req);
  const ua = String(req.headers["user-agent"] || "");
  const sig = `hidm-v1:${ip}|${getBrowserFamily(ua)}|${getOsFamily(ua)}`;
  return createHash("sha256").update(sig).digest("hex").slice(0, 24);
}

async function countUniqueVisitors() {
  let total = 0;
  let cursor;
  do {
    const page = await list({
      prefix: "visitors/u_",
      limit: 1000,
      ...(cursor ? { cursor } : {}),
    });
    total += page.blobs.length;
    cursor = page.hasMore ? page.cursor : undefined;
  } while (cursor);
  return total;
}

function isHumanRequest(req, body) {
  const ua = String(req.headers["user-agent"] || "").trim();
  const acceptLang = String(req.headers["accept-language"] || "").trim();
  const secFetchSite = String(req.headers["sec-fetch-site"] || "").toLowerCase();

  if (!ua || ua.length < 16 || BOT_UA_RE.test(ua)) {
    return { ok: false, reason: "bot-ua" };
  }
  if (!acceptLang) {
    return { ok: false, reason: "missing-lang" };
  }
  if (secFetchSite && secFetchSite === "cross-site") {
    return { ok: false, reason: "cross-site" };
  }
  if (!isAllowedOrigin(req)) {
    return { ok: false, reason: "invalid-origin" };
  }

  const sw = Number(body?.sw || 0);
  const sh = Number(body?.sh || 0);
  const dt = Number(body?.dt);
  const eventType = String(body?.eventType || "");
  const langs = body?.langs;

  if (body?.webdriver !== false) {
    return { ok: false, reason: "webdriver" };
  }
  if (!Number.isFinite(sw) || !Number.isFinite(sh) || sw < 200 || sh < 200) {
    return { ok: false, reason: "invalid-screen" };
  }
  if (!Array.isArray(langs) || langs.length === 0) {
    return { ok: false, reason: "invalid-langs" };
  }
  if (!VALID_EVENTS.has(eventType)) {
    return { ok: false, reason: "no-human-event" };
  }
  if (!Number.isFinite(dt) || dt < 80 || dt > 86400000) {
    return { ok: false, reason: "invalid-timing" };
  }

  return { ok: true };
}

export default async function handler(req, res) {
  res.setHeader("Access-Control-Allow-Origin", "*");
  res.setHeader("Access-Control-Allow-Methods", "GET, POST, OPTIONS");
  res.setHeader("Access-Control-Allow-Headers", "Content-Type");

  if (req.method === "OPTIONS") {
    return res.status(204).end();
  }

  if (req.method === "GET") {
    try {
      const count = await countUniqueVisitors();
      res.setHeader("Cache-Control", "public, s-maxage=10, stale-while-revalidate=20");
      return res.status(200).json({ ok: true, count });
    } catch (err) {
      console.error("Visitor GET error:", err?.message || err);
      res.setHeader("Cache-Control", "no-store");
      return res.status(503).json({ ok: false, error: "Counter storage unavailable" });
    }
  }

  if (req.method !== "POST") {
    return res.status(405).json({ ok: false, error: "Method not allowed" });
  }

  res.setHeader("Cache-Control", "no-store");

  let body = req.body;
  if (typeof body === "string") {
    try {
      body = JSON.parse(body);
    } catch {
      body = {};
    }
  }

  const check = isHumanRequest(req, body || {});
  if (!check.ok) {
    try {
      const count = await countUniqueVisitors();
      return res.status(200).json({ ok: true, counted: false, reason: check.reason, count });
    } catch {
      return res.status(200).json({ ok: false, counted: false, reason: check.reason });
    }
  }

  const hash = visitorIdFrom(req);
  const blobPath = `visitors/u_${hash}.txt`;

  try {
    let alreadyExists = false;
    try {
      await head(blobPath);
      alreadyExists = true;
    } catch {
      alreadyExists = false;
    }

    if (!alreadyExists) {
      try {
        await put(blobPath, new Date().toISOString(), {
          access: "private",
          addRandomSuffix: false,
          allowOverwrite: false,
          contentType: "text/plain",
        });
      } catch (putErr) {
        // Ignore concurrent duplicate write race; still means this visitor exists once
        if (!/already exists/i.test(String(putErr?.message || ""))) {
          throw putErr;
        }
      }
    }

    const count = await countUniqueVisitors();
    return res.status(200).json({
      ok: true,
      counted: !alreadyExists,
      count,
    });
  } catch (err) {
    console.error("Visitor POST error:", err?.message || err);
    return res.status(503).json({ ok: false, error: "Counter storage unavailable" });
  }
}
