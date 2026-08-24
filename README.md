# OtoDavar

**Pray for someone who needs the same thing.**

OtoDavar is a privacy-first web app that quietly connects people who share the same
personal need — an illness, a job search, a difficult time — so each can keep the
other in mind. You never search for people or browse a database. The service finds
**one** person for you, and someone, somewhere, is doing the same for you.

🌐 **Live:** [otodavar.org](https://otodavar.org)

![OtoDavar landing page](docs/images/landing.png)

---

## The idea (no background required)

It's built on a 1,500-year-old teaching (Talmud, Bava Kamma 92a): *someone who prays
for another person while needing the very same thing is answered first.* You don't
have to share that belief to appreciate the design goal:

> Take people who are each quietly struggling with the **same** thing, and — without
> exposing anyone's identity — give each of them one other person to hold in mind.

The hard part isn't the sentiment; it's doing it **without turning private pain into
a searchable directory.** That constraint drove every technical decision below.

### How it works
1. You register a display name and one or more **needs** (e.g. health, employment).
2. The app normalizes your free-text need into a canonical category.
3. You're placed in a private pool with others who share it.
4. You see a name to keep in mind; they (and others) see yours. **Reciprocity is
   emergent — never a direct, exposed pairing.**
5. If no one shares your need yet, you get a gentle message and links to real support
   resources — never an empty error.

![A matching pool](docs/images/pool.png)

---

## Tech stack

| Layer | Choice | Why |
|---|---|---|
| **Backend** | Django 5 (Python 3.12) | Batteries-included auth, ORM, admin-as-moderation-console; fast to build safely |
| **Database** | PostgreSQL (SQLite for local/tests) | Portable via `dj-database-url`; one config, both environments |
| **Frontend** | Server-rendered templates + Tailwind CSS + HTMX | No SPA overhead; a small, fast, accessible UI. Assets self-hosted (see Security) |
| **Hosting** | Google Cloud Run (containers) + Cloud SQL | Scales to zero; deploy from source with one command |
| **Delivery** | Docker + Cloud Build | Reproducible image; migrations + optional seed run on container start |
| **Static** | WhiteNoise (compressed, hashed, immutable) | No CDN dependency; strict CSP compatible |
| **Tests** | Django test suite + Playwright | Unit + integration + real-browser end-to-end |

---

## Architecture & engineering highlights

This is a small app deliberately engineered like a real one. Notable pieces:

- **Two-layer need matching.** Users pick a broad category and add free-text sub-tags.
  An admin-managed **normalization engine** (regex / keyword / exact rules, evaluated
  by priority) maps raw input like `"cancer"` to a canonical tag like `"serious
  illness"`. Matching ranks people who share a canonical tag above the broader
  category, with a **thin-pool fallback** so small pools never feel empty.
  → `needs/normalization.py`, `needs/matching.py`
- **Privacy as an invariant, not a feature.** No person-search endpoint exists. Pool
  views render display names only — never emails, usernames, or IDs. Pool URLs use
  **unguessable UUIDs**, not enumerable integers. Sensitive typed terms travel by
  **POST**, never in a URL/query string (so they never hit logs or `Referer`).
  Enforced by a dedicated privacy test suite. → `tests/test_privacy.py`
- **Defense-in-depth web security.** Strict **Content-Security-Policy**
  (`connect-src 'self'`, `script-src 'self'`) so an injected/compromised third-party
  script can't exfiltrate data; **all JS/CSS self-hosted** (no CDN scripts); HSTS,
  secure cookies, `Referrer-Policy`, `X-Frame-Options: DENY`; brute-force lockout
  (django-axes). Passes `manage.py check --deploy` clean.
- **Thoughtful, low-friction UX.** An **on-screen Hebrew keyboard** (opt-in,
  collapses on mobile where a native keyboard exists), plus guidance on naming
  conventions — small touches that make the product feel like it *understands* its
  users. → `static/js/app.js`
- **Data minimization & consent** built in: explicit consent at signup, a privacy
  page, and one-click account deletion (right-to-erasure).

![On-screen Hebrew keyboard](docs/images/hebrew-keyboard.png)

---

## Testing

```bash
python manage.py test tests          # unit + integration (fast)
RUN_E2E=1 python manage.py test tests.test_e2e   # Playwright browser e2e
```

- **Integration tests** drive real HTTP flows through Django's test client against a
  live (throwaway) database — auth, matching, pool rendering, and privacy invariants.
- **End-to-end tests** drive a real Chromium via Playwright through the full
  signup → add-need → pool journey, assert the self-hosted CSS loads under the strict
  CSP, and capture screenshots. Headed/slow-mo/trace modes via env flags.
- Coverage of remaining browser-level gaps is tracked in
  [`docs/e2e-coverage.md`](docs/e2e-coverage.md).

---

## Run it locally

```bash
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
python manage.py migrate            # schema + seeded categories
python manage.py seed_demo          # optional: demo people so pools aren't empty
python manage.py runserver          # http://127.0.0.1:8000/
```

Local dev uses SQLite and `DEBUG=1` automatically. Production reads `DATABASE_URL`
(Postgres), `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0`, and host/CSRF settings from the
environment — **no secrets are ever committed** (they live in Google Secret Manager).

---

## Deployment

Containerized and deployed to Google Cloud Run from source:

```bash
gcloud run deploy otodavar --source . --region=us-central1
```

Cloud Build builds the Dockerfile; `entrypoint.sh` runs migrations (and optional demo
seed) on start, then serves via Gunicorn. Postgres is Cloud SQL over a Unix socket.
See [`docs/deploy-gcp.md`](docs/deploy-gcp.md).

---

## Roadmap

Planned (see [`docs/notifications-strategy.md`](docs/notifications-strategy.md)):
daily reminder delivery via a channel-adapter pipeline — **email first**, then
**Web Push (PWA + free Firebase Cloud Messaging)** as the preferred zero-cost channel,
with Telegram and SMS as later options. Also: dynamic category splitting as pools
grow, and voluntary community support with any surplus going to charity.

---

## Project docs

- [Requirements](docs/brainstorms/otodavar-requirements.md) · [Build plan](docs/plans/2026-08-23-001-feat-otodavar-v1-plan.md)
- [Notification strategy](docs/notifications-strategy.md) · [E2E coverage](docs/e2e-coverage.md)

## License

[MIT](LICENSE) — free to use, learn from, and build on.
