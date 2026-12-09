const TARGET_EMAIL = "teamoayaan@gmail.com";

export default async function handler(req, res) {
  res.setHeader("Access-Control-Allow-Origin", "*");
  res.setHeader("Access-Control-Allow-Methods", "POST, OPTIONS");
  res.setHeader("Access-Control-Allow-Headers", "Content-Type");

  if (req.method === "OPTIONS") {
    return res.status(204).end();
  }
  if (req.method !== "POST") {
    return res.status(405).json({ ok: false, error: "Method not allowed" });
  }

  let body = req.body;
  if (typeof body === "string") {
    try {
      body = JSON.parse(body);
    } catch {
      body = {};
    }
  }
  const email = String(body?.email || "").trim();
  const sourcePage = String(body?.sourcePage || "/");
  const subscribedAt = String(body?.subscribedAt || new Date().toISOString());

  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
    return res.status(400).json({ ok: false, error: "Valid email address is required" });
  }

  console.log(`[SUBSCRIBER] ${email} | page=${sourcePage} | at=${subscribedAt}`);

  let delivered = false;
  let detail = "";
  try {
    const fsResp = await fetch(`https://formsubmit.co/ajax/${encodeURIComponent(TARGET_EMAIL)}`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
        Origin: "https://heartindraftmode.me",
        Referer: "https://heartindraftmode.me/",
        "User-Agent":
          "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
      },
      body: JSON.stringify({
        email,
        source_page: `https://heartindraftmode.me${sourcePage}`,
        subscribed_at: subscribedAt,
        _subject: `New Subscriber on Heart in Draft Mode: ${email}`,
        _template: "table",
        _captcha: "false",
      }),
    });
    const fsJson = await fsResp.json().catch(() => ({}));
    delivered = fsResp.ok && (fsJson.success === "true" || fsJson.success === true);
    detail = fsJson.message || "";
  } catch (err) {
    console.warn("FormSubmit forward warning:", err?.message || err);
  }

  return res.status(200).json({
    ok: true,
    email,
    delivered,
    detail,
  });
}

