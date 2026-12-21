// Verifies frontend-to-backend communication against a running backend.
// Exits 0 when the health endpoint responds; exits 1 when configured but unreachable.
// When REPOPILOT_BACKEND_URL is unset, prints a skip notice and exits 0.

const baseUrl = process.env.REPOPILOT_BACKEND_URL ?? process.env.VITE_API_URL;

if (!baseUrl) {
  console.log("SKIP: no backend URL configured (set REPOPILOT_BACKEND_URL).");
  process.exit(0);
}

const url = `${baseUrl.replace(/\/$/, "")}/api/v1/health`;
try {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 5000);
  const response = await fetch(url, { signal: controller.signal });
  clearTimeout(timer);
  const body = await response.json();
  if (response.ok && body.status === "ok") {
    console.log(`OK: ${url} responded status=${body.status} env=${body.environment}`);
    process.exit(0);
  }
  console.error(`FAIL: unexpected health payload from ${url}: ${JSON.stringify(body)}`);
  process.exit(1);
} catch (err) {
  console.error(`FAIL: could not reach ${url}: ${err?.message ?? err}`);
  process.exit(1);
}
