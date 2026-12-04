# Andy Site Factory
**An open-source, zero-incremental-cash website factory for useful global web tools.** / 星觉零成本海外网站工厂。

Ship useful browser-side tools, validate real public access, collect genuine usage signals, and improve only what works. No payments, backend AI calls or paid domains required by this starter.

## Quick start
Requirements: Node.js 20+ (no npm install or runtime dependencies).
1. From this directory run `node factory.mjs test`.
2. Copy the example directory and implement your own distinct tool.html and tool.js. Change slug, title, description, intro and **canonical to the actual intended HTTPS public URL**. The example uses example.com as a placeholder and must not be deployed unchanged.
3. Run `node factory.mjs build example/manifest.json dist`.
4. Preview locally with `python3 -m http.server 8000 --directory dist/url-codec/public` (or any free local static server).
5. Follow [DEPLOY.md](DEPLOY.md) for real deployment, then record verified results in [REGISTRY.md](REGISTRY.md).

The builder refuses to overwrite an existing output directory or accept a nonzero cash budget. It produces static HTML, local CSS/JS, sitemap and an assets-only Cloudflare configuration. It does not provision a provider, enforce account-level billing, or mark a site live. Review custom tool source for network calls, privacy and security; renderer checks are not a sandbox.

## Production loop
Demand evidence → unique useful tool → build → functional browser test → free deployment → anonymous public retest → search indexing/real usage → keep, improve or retire.
Use [PLAN.md](PLAN.md) as the operating protocol. Treat **BUILT**, **BLOCKED**, and **LIVE** as separate states. An HTTP 200 alone is not functional proof. Never count unknown traffic as zero or invented visits.

## Hard cost guardrail
Incremental cash budget: USD 0. Existing AI subscriptions are optional sunk expenses, not a guarantee of free inference. Free tiers, quotas and terms can change; stop when free capacity or permission is unavailable. Use provider subdomains, and no paid upgrade, billing activation or paid APIs. See [DEPLOY.md](DEPLOY.md).

## Project status
Starter v0.1: renderer and validation tests, example tool, free hosting decision guide; provider authentication, deployed browser testing, analytics and automatic remote deployment still need setup. The existing pilot is tracked separately. MIT license applies to the newly contributed factory starter files, not third-party resources or unrelated repository content.
