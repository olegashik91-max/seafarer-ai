# Seafarer AI — Cloudflare Worker
Pilot backend, disabled by default. No credentials in GitHub. No image upload, CV or document access, no conversation storage in this code. Only an explicitly submitted question and language go to Cloudflare Workers AI; provider processing is subject to Cloudflare terms. Never submit personal details. Model is not a live search or operational navigation system.

Deploy via Cloudflare Workers Builds: connect this repo, production branch main, root directory ai-backend, Worker name seafarer-ai-assistant, deploy command npx wrangler@4 deploy. Keep Free plan for provider quota; do not upgrade automatically. Check model availability and deployed /chat endpoint before enabling. Change AI_ENABLED in wrangler.json only when ready to activate; deploy again. Provide the exact HTTPS workers.dev URL to connect the site. Browser origin checks are not authentication. Rate limits are approximate per location; public production needs stronger anti-abuse controls and a security/privacy review. No automatic employer contact.

Run mock tests: node --test test.mjs.
Docs: https://developers.cloudflare.com/workers-ai/get-started/workers-wrangler/
Pricing: https://developers.cloudflare.com/workers-ai/platform/pricing/
