---
title: "feat: OtoDavar v1 — same-need prayer matching web app"
type: feat
status: completed
created: 2026-08-23
origin: docs/brainstorms/otodavar-requirements.md
depth: deep
---

# feat: OtoDavar v1 — same-need prayer matching web app

Origin requirements: `docs/brainstorms/otodavar-requirements.md`

---

## Summary

Build the v1 of **OtoDavar**: a privacy-first web app where a user registers a
Hebrew name and a need, is silently matched into a same-need pool, and can view the
pool's list of Hebrew names to daven for. Grounded in Bava Kamma 92a. Free, no
person-level search, money never buys spiritual advantage.

**Stack:** Django + PostgreSQL; server-rendered templates with Tailwind CSS + HTMX;
Django admin as the moderation / category / normalization-rule console.

**v1 delivers:** auth, need registration (broad category + free-form sub-tags with
canonical normalization + suggestions), same-need pool view (full Hebrew-name lists),
and the warm empty-pool resource state.

**v1 explicitly excludes** (see Scope Boundaries): one-name/day cadence, SMS,
tefillah-timed sends, dynamic category splitting, contributions/tzedakah, family
accounts.

---

## Problem Frame

Strangers who share a need (refuah, shidduchim, parnassah, etc.) have no private,
low-friction way to daven for one another as *אותו דבר*. Public name-lists expose
sensitive disclosures. OtoDavar matches people privately by need and surfaces only
Hebrew names — never identities.

**Core loop (v1, web-only):** register Hebrew name + need → normalized into a pool →
log in and see the pool's Hebrew names → daven. Reciprocity is emergent (others in
your pool receive your name too), never enforced or exposed.

---

## Key Technical Decisions

- **Server-rendered Django + HTMX**, not an SPA — solo maintainability and fastest
  path to a polished, frum-but-accessible UI. (see origin: design theme)
- **Two-layer tagging.** A user selects one **BroadCategory** (fixed seed set) and
  adds free-form **sub-tags**. Raw sub-tags are normalized to **CanonicalTag** rows
  via an admin-managed **NormalizationRule** table (regex/keyword → canonical). New
  raw tags that match no rule are stored as pending and can be promoted by an admin.
- **Matching model.** A user's pool = other users sharing the same BroadCategory.
  Within that, matches are *ranked/refined* by shared CanonicalTags. When a
  sub-tag-refined pool is thin, fall back to the full broad-category pool. No
  fabricated matches — real same-category members only. (see origin: guardrails)
- **Tag suggestions** come from the set of existing CanonicalTags used within the
  chosen BroadCategory, surfaced via an HTMX typeahead endpoint.
- **Categories, canonical tags, normalization rules, and resource links are data**
  (admin-editable), not hardcoded — so taxonomy growth and partnership links need no
  redeploy, and future dynamic splitting needs no schema change.
- **Privacy invariant.** No endpoint ever exposes user identity, email, or a
  reverse mapping from Hebrew name → account. Pool views render Hebrew name + shared
  need only. No search endpoint exists. (see origin: guardrails)
- **Empty-pool state** is a first-class branch, not an error: warm message + curated,
  admin-managed ResourceLink rows for the category, framed as an optional invitation.

---

## Output Structure

```text
otodavar/
├── manage.py
├── pyproject.toml            # or requirements + devbox.json
├── otodavar/                 # project config
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── accounts/                 # auth + Hebrew-name profile
│   ├── models.py
│   ├── forms.py
│   ├── views.py
│   └── urls.py
├── needs/                    # categories, tags, normalization, matching
│   ├── models.py
│   ├── admin.py
│   ├── normalization.py
│   ├── matching.py
│   ├── views.py
│   ├── urls.py
│   └── fixtures/seed_categories.json
├── templates/
│   ├── base.html
│   ├── accounts/
│   └── needs/                # register, pool view, empty-pool
├── static/
│   └── css/                  # Tailwind build
└── tests/
    ├── test_accounts.py
    ├── test_normalization.py
    ├── test_matching.py
    ├── test_pool_view.py
    └── test_privacy.py
```

Directional guidance for review, not a hard constraint; per-unit Files sections are
authoritative.

---

## Data Model (directional)

*Illustrates intended shape for review, not implementation specification.*

- **User** (Django auth) + **Profile**(user, hebrew_name).
- **BroadCategory**(slug, name, display_order, empty_pool_message).
- **CanonicalTag**(broad_category FK, slug, name, status: active|pending).
- **NormalizationRule**(pattern/regex, match_type, → canonical_tag, priority).
- **Need**(user FK, broad_category FK, raw_text) — a user's registered need.
- **NeedTag**(need FK, canonical_tag FK) — normalized tags for a need (M2M through).
- **ResourceLink**(broad_category FK or canonical_tag FK, label, url, partner flag,
  blurb).

A user may have ≥1 Need. Pool membership derives from Need rows, not stored
denormalized.

---

## Implementation Units

### U1. Project scaffold + stack setup

**Goal:** Bootstrap the Django project, Postgres connection, Tailwind + HTMX asset
pipeline, base template, and dev environment.
**Requirements:** Enables all v1 units.
**Dependencies:** none.
**Files:** `manage.py`, `otodavar/settings.py`, `otodavar/urls.py`, `pyproject.toml`,
`devbox.json`, `templates/base.html`, `static/css/`.
**Approach:** Django project + two apps (`accounts`, `needs`). Postgres via env-based
config; secrets resolved at runtime (no secrets on disk). Tailwind via CLI build;
HTMX included in base template. Frum-but-accessible base layout (typography, warm
palette, clear English copy, name explainer).
**Patterns to follow:** Standard Django project layout; devbox per AGENTS.md.
**Test scenarios:** `Test expectation: none -- scaffolding/config; covered indirectly by later units.`
**Verification:** App boots, connects to Postgres, base template renders with Tailwind + HTMX loaded.

---

### U2. Auth + Hebrew-name profile

**Goal:** Email/password (or magic-link) auth and a Profile capturing the user's
Hebrew name.
**Requirements:** Registration step 1; privacy (identity hidden).
**Dependencies:** U1.
**Files:** `accounts/models.py`, `accounts/forms.py`, `accounts/views.py`,
`accounts/urls.py`, `templates/accounts/`, `tests/test_accounts.py`.
**Approach:** Extend Django auth with a Profile(user, hebrew_name). Signup collects
email/password + Hebrew name. Hebrew-name field supports Hebrew characters; validated
non-empty. Login/logout/session standard Django.
**Patterns to follow:** Django auth views, `OneToOneField` profile pattern.
**Test scenarios:**
- Happy: signup with valid email/password + Hebrew name creates User + Profile; login succeeds.
- Edge: Hebrew name accepts Hebrew unicode; rejects empty/whitespace-only.
- Error: duplicate email rejected; wrong password fails login.
- Privacy: authenticated session never exposes another user's email anywhere in rendered output.
**Verification:** A user can sign up, log out, and log back in; Profile stores the Hebrew name.

---

### U3. Category + tag + normalization data model & admin

**Goal:** Model BroadCategory, CanonicalTag, NormalizationRule, ResourceLink, Need,
NeedTag; expose all taxonomy models in Django admin; seed the broad set.
**Requirements:** Tagging model; admin-managed taxonomy; resource links as data.
**Dependencies:** U1.
**Files:** `needs/models.py`, `needs/admin.py`, `needs/fixtures/seed_categories.json`,
`tests/test_matching.py` (model-level portions).
**Approach:** Implement models per Data Model section. Seed broad categories
(refuah/health, shidduchim, fertility, parnassah/employment, family, financial,
other), each with an empty-pool message. Register admin for categories, tags,
normalization rules, resource links (this is the moderation console).
CanonicalTag has active|pending status for admin promotion.
**Patterns to follow:** Django admin `ModelAdmin`, fixtures loading.
**Test scenarios:**
- Happy: loading seed fixture creates the broad categories with messages.
- Edge: a CanonicalTag belongs to exactly one BroadCategory; pending tags default to pending status.
- Integration: admin can create a NormalizationRule linking a pattern to a CanonicalTag.
**Verification:** Admin lists/edits all taxonomy models; seed data present after migration+loaddata.

---

### U4. Normalization engine (raw sub-tags → canonical tags)

**Goal:** Given a chosen BroadCategory and free-form sub-tags, resolve them to
CanonicalTags via NormalizationRule (regex/keyword), creating pending tags for
unmatched input.
**Requirements:** Regex-based classification (e.g. cancer → health); canonical tags.
**Dependencies:** U3.
**Files:** `needs/normalization.py`, `tests/test_normalization.py`.
**Approach:** Pure function: input(raw_tags, broad_category) → [CanonicalTag].
Rules evaluated by priority; match_type ∈ {regex, keyword, exact}. Unmatched raw
text becomes a pending CanonicalTag scoped to the category (deduped by slug).
Case/whitespace-insensitive.
**Execution note:** Implement test-first — this is the correctness core of matching.
**Patterns to follow:** Keep engine framework-light and unit-testable.
**Test scenarios:**
- Happy: "cancer" under refuah → canonical health/refuah tag via regex rule.
- Happy: multiple raw tags resolve to a deduped canonical set.
- Edge: casing/whitespace variants ("Cancer ", "cancer") resolve identically.
- Edge: unmatched raw tag creates a pending CanonicalTag once, reused on repeat.
- Edge: conflicting rules resolved by priority order (deterministic).
- Error: empty/blank sub-tag input yields no tags without erroring.
**Verification:** Given rules + inputs, engine returns the expected canonical set; pending tags created correctly.

---

### U5. Need registration flow + tag suggestions

**Goal:** Logged-in user registers a need: pick BroadCategory, add sub-tags with
HTMX typeahead suggesting existing canonical tags in that category; on submit,
normalize and persist Need + NeedTags.
**Requirements:** Registration; suggestion layer; free-form sub-tags.
**Dependencies:** U2, U3, U4.
**Files:** `needs/views.py`, `needs/urls.py`, `templates/needs/register.html`,
`tests/test_needs_register.py` (add to `tests/`).
**Approach:** Form: single broad category select + dynamic sub-tag input. HTMX
endpoint returns canonical-tag suggestions filtered by chosen category + typed prefix
(active tags only). On submit, run U4 normalization, persist Need + NeedTag rows.
**Patterns to follow:** Django forms; HTMX partial responses.
**Test scenarios:**
- Happy: submitting category + sub-tags creates a Need with normalized NeedTags.
- Happy: suggestion endpoint returns active canonical tags for the category matching a prefix.
- Edge: suggestion endpoint scopes to the chosen category only; excludes pending tags.
- Edge: a user may register a second need (multiple Need rows).
- Error: submit with no broad category rejected with a clear message.
**Verification:** A user completes registration and sees their need reflected; typeahead suggests real canonical tags.

---

### U6. Matching + pool view

**Goal:** Compute a user's pool (same broad category, refined by shared canonical
tags, thin-pool fallback to broad) and render the full list of Hebrew names to daven
for.
**Requirements:** Core loop; matching model; thin-pool fallback; no fabricated matches.
**Dependencies:** U5.
**Files:** `needs/matching.py`, `needs/views.py`, `templates/needs/pool.html`,
`tests/test_matching.py`, `tests/test_pool_view.py`.
**Approach:** `matching.py` pure function: given a user's Need, return ordered pool
members — those sharing ≥1 canonical tag ranked first, then rest of broad category.
Exclude the requesting user. If refined subset < threshold, show the broad pool.
Pool view renders Hebrew names + the shared need label only.
**Execution note:** Implement matching test-first.
**Patterns to follow:** Keep matching pure/unit-testable; thin view layer.
**Test scenarios:**
- Happy: user with shared canonical tag sees co-tagged members ranked ahead of broad-only members.
- Happy: requesting user is excluded from their own pool.
- Edge: refined subset below threshold → broad-category pool shown (fallback).
- Edge: multiple needs → user sees a pool per need.
- Integration: newly registered same-category user appears in an existing member's pool.
- Privacy: pool response contains Hebrew names only — no email, username, user id, or identity linkage.
**Verification:** Two same-category users each see the other's Hebrew name; co-tagged members rank first; self never appears.

---

### U7. Empty-pool state + resource links

**Goal:** When a user's pool has no other members, render the warm "baruch Hashem
this is rare" message plus admin-managed ResourceLinks for the category, framed as an
optional invitation.
**Requirements:** Empty-pool experience; sensitive-resource framing / duty of care.
**Dependencies:** U6, U3.
**Files:** `needs/views.py`, `templates/needs/empty_pool.html`,
`tests/test_pool_view.py` (empty branch).
**Approach:** Pool view branches to empty-pool template when membership (after
exclusion) is zero. Pull category's empty_pool_message + ResourceLinks. Copy is warm,
non-clinical, optional in tone; partner links flagged. No alarming/diagnostic language.
**Patterns to follow:** Template conditional on pool size; data-driven links.
**Test scenarios:**
- Happy: sole member of a category sees empty-pool message + that category's resource links.
- Edge: category with no resource links still renders the message gracefully (no broken UI).
- Edge: empty-pool copy never implies failure/error.
- Integration: once a second same-category user registers, the first user's view switches from empty-pool to pool.
**Verification:** A lone user sees the warm message and relevant resource links; view flips to pool when a match appears.

---

### U8. Privacy hardening + non-goal guards

**Goal:** Verify and lock the privacy invariants: no search endpoint, no identity
exposure, no reverse Hebrew-name→account mapping; confirm money/efficacy guardrails
are structurally absent in v1.
**Requirements:** Privacy invariant; guardrails (no search, no pay-for-efficacy).
**Dependencies:** U6, U7.
**Files:** `tests/test_privacy.py`, minor hardening in `needs/views.py`,
`accounts/views.py`.
**Approach:** Access-control review: all need/pool endpoints require login and only
expose the requesting user's own pools. No endpoint enumerates users or searches by
name. Add regression tests asserting these properties.
**Test scenarios:**
- Privacy: no route returns another user's email/username/id (crawl rendered pool + profile responses).
- Privacy: there is no endpoint that searches or lists people by Hebrew name.
- Privacy: unauthenticated access to pool/register redirects to login.
- Guardrail: no payment/contribution field influences pool membership or ordering (absent in v1).
**Verification:** Privacy test suite passes; manual attempt to reach a person-search route 404s.

---

## Scope Boundaries

### In scope (v1)
Auth + Hebrew-name profile; two-layer tagging with normalization + suggestions;
matching + pool view; empty-pool + resource links; privacy hardening; Django-admin
moderation console.

### Deferred for later (from origin brainstorm — product roadmap, not this build)
- One-name-per-day delivery cadence.
- SMS channel; WhatsApp.
- Timed sends ~10 min before a chosen tefillah.
- Dynamic category splitting gated on "≥3 others for everyone after split".
- Contribution model ($0/$3/$7/$18/other) and tzedakah-surplus flow.
- Multiple-need management UX, frequency controls, family/community/shul accounts.
- Email delivery of names (include only if trivially cheap; otherwise deferred).

### Outside this product's identity (permanent guardrails — from origin)
- No person-level search / directory.
- Money never buys faster matching, more prayers, wider distribution, or implied efficacy.
- Never fabricate matches to pad thin pools.

### Deferred to follow-up work (plan-local)
- Rabbinic haskama sourcing before wider promotion (launch-readiness, not code).
- Analytics/observability for pool growth.
- Rate-limiting / abuse controls beyond auth.

---

## System-Wide Impact

Greenfield — no existing surfaces affected. New surfaces: public auth pages,
authenticated register + pool views, HTMX suggestion endpoint, Django admin console.
Persistent data: user profiles + needs (sensitive), taxonomy, resource links.

---

## Risks & Mitigations

- **Cold-start thin pools** (online-first launch) → broad-category fallback + warm
  empty-pool state make thin pools acceptable, never hollow.
- **Sensitive data exposure** → privacy invariant enforced by U8 tests; identity
  never rendered.
- **Bad normalization rules mis-tagging needs** → rules are admin-managed and
  priority-ordered; pending tags let admins curate; engine is unit-tested.
- **Resource-link duty of care** → warm, optional framing; vetted/partner links only.

---

## Assumptions

- Names/needs are self-reported and unverified (acceptable for the spiritual mechanism).
- Postgres available in dev via devbox; secrets resolved at runtime from 1Password-style refs.
- Thin-pool fallback threshold is a tunable constant (start small, e.g. <3 co-tagged).

---

## Handoff

Ready for `/ce-work`. Suggested order: U1 → U2 → U3 → U4 → U5 → U6 → U7 → U8.
Initialize git + first commit at U1. Consider a worktree per AGENTS.md ticket-driven
flow if this becomes a tracked ticket.
