# Andy Site Factory — deployment registry

## 2026-12-04 · Pilot 001 — FreeJSONL
- User need: validate JSON Lines/NDJSON datasets and locate invalid lines; JSON Lines specification https://jsonlines.org/ and existing tools https://openreplay.com/tools/jsonl-validator/ and https://tidypane.dev/json/jsonl-to-json/ demonstrate the use case, not proven search volume. Differentiator: syntax validation then raw-line joining preserves large integer text and original record contents without JSON reserialization.
- Status: **BUILT — public deployment not yet verified.** Do not count as LIVE.
- Source: https://github.com/AIPMAndy/AIPMAndy.github.io/blob/cbc54f191e9495b21f813f021619411c8c67338c/jsonl-validator/index.html
- Candidate URL: https://aipmandy.github.io/jsonl-validator/
- Commit: cbc54f191e9495b21f813f021619411c8c67338c; exact tested blob SHA 59ec1add782061cce7631fe94f15aa3bd2f5a2e5 verified from GitHub.
- Local Chromium: PASS for valid JSONL, invalid line reporting, blank lines, scalar/null values, BOM rejection, invalid UTF-8, large integer preservation, JSON download, 375px mobile layout without horizontal overflow, canonical and no uncaught JS errors. Browser loaded the exact source locally; this is not a deployed-origin test. Copy permission on actual HTTPS origin not verified.
- Public check: initial URL fetch inaccessible; GitHub push workflow lookup returned no runs. Existing root site accessible but does not prove this new route is published. Local environment cannot resolve external host.
- Cost: no new paid resource or domain purchased; no backend API. Traffic: unknown/not instrumented.
- Next run: prioritize live URL and deployed-origin browser verification, including clipboard, before creating another site. If Pages cannot publish this route, investigate existing authorized publishing configuration without modifying shared production config. Confirm platform use complies with hosting policies. Only set LIVE with actual proof. GPT Sites and Cloudflare publishing access not yet verified.
