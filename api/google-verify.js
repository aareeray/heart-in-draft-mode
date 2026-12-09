export default function handler(req, res) {
  res.setHeader("Content-Type", "text/html; charset=utf-8");
  return res.status(200).send("google-site-verification: googlee427177a47b8e2e6.html\n");
}
