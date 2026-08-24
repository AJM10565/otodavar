# OtoDavar

Pray for someone who needs the same thing. A privacy-first, same-need prayer-matching
service inspired by Bava Kamma 92a. Free, community-supported.

## Stack
Django 5 · SQLite (dev) / Postgres (prod via `DATABASE_URL`) · Tailwind + HTMX (CDN).

## Run locally
```bash
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
python manage.py migrate           # applies schema + seeds broad categories
python manage.py createsuperuser   # to reach the admin/moderation console
python manage.py runserver
```

Visit `/` to join; `/admin/` to manage categories, canonical tags, normalization
rules, and resource links.

## Tests
```bash
python manage.py test tests
```

## Production
Set `DATABASE_URL` (Postgres), `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0`, and
`DJANGO_ALLOWED_HOSTS`. Secrets resolve from the environment — never commit them.

## Docs
- Requirements: `docs/brainstorms/otodavar-requirements.md`
- Plan: `docs/plans/2026-08-23-001-feat-otodavar-v1-plan.md`

## Deferred (post-v1)
One-name/day delivery, SMS, tefillah-timed sends, dynamic category splitting,
contributions/tzedakah. See the plan's Scope Boundaries.
