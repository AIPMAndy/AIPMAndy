# Zero-incremental-cost deployment
Verified provider references (2026-12-04):
- Cloudflare static assets: https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/ — static requests free and unlimited under current terms, dynamic Worker execution subject to quotas/pricing. Prefer assets-only configuration, no Worker script, bindings or paid features.
- Cloudflare limits: https://developers.cloudflare.com/workers/platform/limits/
- ChatGPT Sites: https://help.openai.com/en/articles/20001339-creating-and-using-chatgpt-sites — eligible existing plans, shared hosting/storage limits, Codex usage and separate public permissions. Use Work/Sites only when eligible and permitted.
- GitHub Pages: https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits — eligible open-source/documentation/noncommercial uses only, not hosting an online business or commercial SaaS. No sensitive transactions.
- Search guidelines: https://developers.google.com/search/docs/essentials/spam-policies — create unique functional value, not scaled low-value pages.

## Cloudflare path
1. Confirm account is on free tier and existing access is authorized. If setup requests payment, stop. Choose a free provider subdomain; no custom domain required. For a standalone assets-only Worker or Pages project, set manifest canonical to the actual authorized root HTTPS URL (for example, your assigned provider subdomain followed by `/`), not a subdirectory. The builder emits `public/index.html` at the project root. The offline preflight checks the factory's exact canonical link format, rejects missing/duplicate matching links, subpaths, non-HTTPS URLs and common placeholder domains. This is not a general HTML parser or proof that the hostname belongs to your account. For a manually mounted GitHub Pages subdirectory, set the canonical to that subpath and publish the public folder at that exact path; the standalone Cloudflare preflight is not intended for that layout. The example manifest is a local-preview fixture, not deployable unchanged.
2. Build locally. Inspect output. Build contains public/ and wrangler.json; no runtime server, database or secret required. Run `node preflight.mjs --self-test` and `node preflight.mjs dist/<slug>` from the factory directory. The offline gate permits only the factory's minimal assets-only config, rejects unexpected root files, symlinks, selected sensitive filenames and runtime options, and enforces the current Free tier 20,000-file / 25 MiB-per-file limits. A failure blocks deployment; a pass only certifies this local check, not provider account tier, quota, content privacy, or authorization. Review actual assets for embedded secrets and verify the free account in the dashboard before the next step. Do not edit the build between the check and deploy; rerun if it changes.
3. In an authorized environment with Wrangler installed, run `wrangler deploy --config dist/<slug>/wrangler.json` **only after confirming the selected account/free resources**. Alternatively upload public/ to a free static Pages project if available. Never invoke paid build services. The factory cannot certify billing or provision accounts.
4. Record actual returned URL; if different, update manifest, build into a clean directory and redeploy.
5. Open with a fresh unauthenticated browser. Test valid, invalid and edge inputs; mobile viewport, no unexpected network calls, no uncaught errors, canonical/title/description, sitemap. Only then mark LIVE. Submit sitemap and inspect index coverage through authorized Search Console when available.
6. Use free provider analytics or Search Console when accessible. Track dates and actual source. No analytics access = UNKNOWN.

## Triggers and cost controls
Existing ChatGPT hourly automation reads the project and registry, checks deployment health, selects one bottleneck and commits a tested improvement. It skips if an earlier run is active or no meaningful change is justified. Community users may use free local cron/CI within quotas; no mandatory ChatGPT subscription. No secrets in source, paid runners or usage-based billing. Remote deployment remains opt-in after free-tier access and permissions are confirmed. Never deploy from untrusted PRs.

## Reproducible deployment handoff
After a successful preflight, use Python 3.11+ (standard library only) to fingerprint the exact build:
```sh
python3 artifact.py test
python3 artifact.py snapshot dist/<slug> > release.json
python3 artifact.py check dist/<slug> release.json
```
Replace <slug> with the real directory name. Keep release.json outside the build directory and under trusted version control or transfer it with the handoff separately. Check immediately before upload in an authorized environment; a changed, missing or extra file or configuration blocks the handoff. Re-run preflight and generate a new manifest for intentional changes. The manifest covers file paths and SHA-256 bytes, not empty directories; it is neither a signature nor a security scan. Use trusted, unchanged directories with no concurrent writers. This is not an atomic upload lock, provider billing verification, or live-site verification; the anonymous browser and HTTP checks remain mandatory.
