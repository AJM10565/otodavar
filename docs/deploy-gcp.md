# Deploying OtoDavar to Google Cloud Run (demo)

Goal: a live HTTPS URL you can share with friends, backed by managed Postgres
(Cloud SQL), invite-code gated, with an early-test banner. Torn down cheaply after.

## Division of labor

**Only you can do these** (they require your Google identity + billing):

1. **Install the gcloud CLI**
   ```bash
   brew install --cask google-cloud-sdk
   ```
2. **Authenticate** (opens a browser)
   ```bash
   gcloud auth login
   gcloud auth application-default login
   ```
3. **Create a project + link billing** (billing link needs the console once)
   ```bash
   gcloud projects create otodavar-demo --name="OtoDavar Demo"
   gcloud config set project otodavar-demo
   # Then in the console, attach a billing account to this project:
   # https://console.cloud.google.com/billing  → link otodavar-demo
   ```
4. Tell me when that's done.

**Then I drive the rest via `gcloud` in bash** — no MCP needed:

- Enable APIs (run, sqladmin, cloudbuild, artifactregistry, secretmanager)
- Create Cloud SQL Postgres instance + database + user
- Store secrets (Django secret key, DB password, invite code) in Secret Manager
- Deploy Cloud Run from source (`gcloud run deploy --source .` → Cloud Build builds
  the Dockerfile remotely)
- Wire the Cloud SQL connection + env vars (DEBUG=0, DATABASE_URL, ALLOWED_HOSTS,
  OTODAVAR_SIGNUP_CODE, OTODAVAR_TEST_BANNER=1, OTODAVAR_SEED_DEMO=1)
- Migrations + demo seed run automatically on container start (entrypoint.sh)
- Create the admin superuser
- Hand you the live URL + the invite code

## Environment variables the deploy will set

| Var | Value | Purpose |
|-----|-------|---------|
| `DJANGO_DEBUG` | `0` | Production mode |
| `DJANGO_SECRET_KEY` | (secret) | Session/CSRF signing |
| `DATABASE_URL` | Cloud SQL socket URL | Postgres connection |
| `DJANGO_ALLOWED_HOSTS` | Cloud Run host | Host validation |
| `OTODAVAR_SIGNUP_CODE` | (secret) | Invite-only signup |
| `OTODAVAR_TEST_BANNER` | `1` | Early-test banner |
| `OTODAVAR_SEED_DEMO` | `1` | Populate demo pools on boot |

Cloud Run injects `CLOUD_RUN_SERVICE_URL`; settings auto-trusts it for host + CSRF.

## Cost & teardown

- Cloud Run scales to zero (~$0 idle). Cloud SQL (smallest instance) ~$8–12/mo while up.
- **Teardown when done** (stops all charges):
  ```bash
  gcloud run services delete otodavar --region=us-central1
  gcloud sql instances delete otodavar-db
  ```
- Deleting the Cloud SQL instance wipes the DB — the intended throwaway behavior.

## Privacy notes

- Invite-code gate keeps randoms out; banner warns friends it's a test.
- DB is disposable; delete it after the feedback round.
- Protect the admin superuser password (admin can see all names/needs).
