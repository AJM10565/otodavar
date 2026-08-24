# E2E (Browser) Test Coverage — Tracker

Playwright browser tests live in `tests/test_e2e.py` and run with:

```bash
RUN_E2E=1 python manage.py test tests.test_e2e
# watch: add E2E_HEADED=1 E2E_SLOWMO=600   |   trace: add E2E_TRACE=1
```

This tracks which user flows have **browser-level** coverage. Many gaps below are
already covered at the faster **integration layer** (Django test client) — noted per
row. The goal is to progressively add real-browser coverage for the important flows.

## Covered (browser e2e)

- [x] **Home page renders** — hero copy, self-hosted CSS applies under CSP, no failed requests (`test_home_design_and_assets_load`)
- [x] **Signup → add need → pool happy path** — consent checkbox, dashboard, add Refuah need, pool shows a real match, no console errors (`test_signup_to_pool_flow`)
- [x] **On-screen Hebrew keyboard** — collapsed by default, toggles open, taps insert Hebrew into the name field (`test_hebrew_keyboard`)

## Gaps to build (browser e2e)

Priority: P1 = core/user-visible, P2 = important, P3 = nice-to-have.

- [ ] **P1 — Login / logout** (returning user) — _integration: `test_accounts.py::test_login_logout`_
- [ ] **P1 — Empty-pool state** — "Baruch Hashem" message + resource links render — _integration: `test_pool_view.py`_
- [ ] **P1 — Consent not checked → signup rejected** — _integration: none yet_
- [ ] **P2 — Invite-code gate** — wrong code rejected, correct code accepted — _integration: `test_safeguards.py`_
- [ ] **P2 — HTMX tag suggestions** — typeahead renders existing canonical tags as you type — _integration: `test_hardening.py::SuggestEndpointTests` (endpoint only, not rendered)_
- [ ] **P2 — Delete my account** — confirm dialog + data erased, redirected home — _integration: `test_hardening.py::DeleteAccountTests`_
- [ ] **P2 — Empty banner + privacy page** — test banner shows when set; `/privacy/` renders and is linked — _integration: `test_safeguards.py`, `test_hardening.py`_
- [ ] **P3 — Ranked pool** — co-tagged ("needs the same thing") ranked above broad ("same area") — _integration: `test_matching.py`_
- [ ] **P3 — Multiple needs** — user with 2 needs sees a distinct pool per need
- [ ] **P3 — Responsive/mobile viewport** — layout holds at narrow widths
- [ ] **P3 — Privacy: pool never renders another user's email/username in the DOM** — _integration: `test_privacy.py`_

## Notes

- When adding a browser test, delete its row from Gaps and add it to Covered with the
  test method name.
- Prefer integration tests for pure logic/privacy assertions; reserve browser e2e for
  flows where rendering, JS (HTMX), or real navigation matters.
- Consider the standalone Node Playwright + UI Mode setup (agent-explored live-site
  specs) once the flow list stabilizes — see chat history for that discussion.
