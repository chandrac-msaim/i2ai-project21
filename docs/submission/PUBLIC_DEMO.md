# Temporary public demonstration

Public HTTPS entry point, started and verified on 2 Dec 2026:

**https://skirts-nominated-string-abstract.trycloudflare.com**

This is a Cloudflare Quick Tunnel to the presenter's running Mac, not a permanent cloud deployment.
Keep the computer powered, online and awake, with Docker, Ollama, the demo server and tunnel running.
Stopping the tunnel ends access. Starting a new Quick Tunnel generates a different URL.
The current process prevents idle sleep while the app runs, but closing the laptop lid or shutting down
still interrupts the service. Quick Tunnels have no uptime guarantee.

## Demo accounts

All accounts below contain synthetic records and use the demo password `demo1234`.

| Account | Role and use |
|---|---|
| `alex.rivera@demo.graydi.local` | New student, ready for a first schedule |
| `priya.raman@demo.graydi.local` | Continuing student with academic history |
| `daniel.okafor@demo.graydi.local` | Student with a low-QPA concern |
| `morgan.lee@demo.graydi.local` | Assigned advisor |

The public instance uses a separate demonstration database. Records are shared among demo visitors.
Use synthetic text only. The deployment check uses Maya Castillo rather than the three primary student
personas. Mail is captured in the local Mailpit inbox; no real institutional email is sent.

## What the public endpoint serves

- A production-built React frontend and the existing FastAPI application, under one HTTPS origin.
- React routes such as `/login`, `/interests`, `/advisor` and `/schedule/S27` support direct navigation.
- API requests use `/api/...` and retain the existing JWT authentication, ownership checks and academic rules.
- A fresh local JWT signing key is stored only in the ignored `.env.public-demo` settings file.
- The tunnel targets only `127.0.0.1:8012`. PostgreSQL, Ollama and Mailpit are not routed through it.
- The model remains the real local `qwen2.5:3b`; MiniLM uses its downloaded local cache.

The adapter is [`backend/app/public_demo.py`](../../backend/app/public_demo.py).
It serves the frontend and mounts the real backend; it is not a static imitation of the application.

## Start or reproduce the demonstration

1. Complete the [normal local setup](../../README.md#getting-started), including Docker, embeddings and Ollama.
2. Prepare a separate synthetic demonstration database. Keep existing student work in its original database.
   Do not run a loader/reset against an existing shared database without the owner's request.
3. Create a local `.env.public-demo` from `.env.example`. Set `DATABASE_URL` to the separate database,
   set `APP_TODAY=2026-11-07`, use a new random `JWT_SECRET`, and configure the local Ollama and SMTP endpoints.
   Keep that file private and uncommitted.
4. Build the frontend once:

   ```sh
   cd frontend
   npm run build
   cd ..
   ```

5. In the backend Python environment, start the loopback app:

   ```sh
   python scripts/serve_public_demo.py --settings .env.public-demo --port 8012
   ```

6. In another terminal, use the official cloudflared client:

   ```sh
   cloudflared tunnel --url http://127.0.0.1:8012 --protocol http2 --no-autoupdate
   ```

7. Copy the generated `https://...trycloudflare.com` URL into `FRONTEND_URL` in `.env.public-demo`,
   restart only the app server, and update the README's public link. Keep the tunnel running.
8. Verify the public login, one student flow and advisor review. Email preview links should use the public
   origin. Existing API validation and permissions still apply.

Stop the app and tunnel with Ctrl+C in their terminals. This does not delete the demonstration database.

## Validation and limits

Five adapter regressions check direct React routes, missing assets, JSON API errors, authentication and a
missing frontend build. The public smoke record is [public-demo-2026-12-02.json](evidence/public-demo-2026-12-02.json).
The validation distinguishes live public operations from the historical full application suite and saved
270-call experiment. This deployment does not imply those larger suites were rerun.

Temporary external access is available. A durable, externally hosted cloud service remains a separate step
if required for final grading or access after the presenter's computer is shut down.

Official service behavior and limitations: [Cloudflare Quick Tunnels](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/).
