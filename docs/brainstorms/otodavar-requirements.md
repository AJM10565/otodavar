# OtoDavar — Requirements

**Date:** 2026-08-23
**Status:** Brainstorm complete — ready for `/ce-plan`
**Scope tier:** Deep — product (greenfield)

---

## 1. Product thesis

OtoDavar privately connects people who share the same need so each can daven for
the other, based on **Bava Kamma 92a**: one who prays for another while needing
*אותו דבר* ("the same thing") is answered first. It is free, privacy-first,
community-supported, and any money beyond operating costs goes to tzedakah.

**Positioning line:** *OtoDavar — pray for someone who needs the same thing.*

**Guiding principle:** *You don't find people. OtoDavar finds someone for you to daven for.*

---

## 2. Users

- **Primary actor:** any Jew who wants to daven for others and to have others daven
  for them, facing a need such as refuah, shidduchim, fertility, parnassah,
  employment, family difficulty, or financial insecurity.
- **Launch cohort:** **online-first, no seeded community.** Whoever finds it via
  social / word of mouth. Categories fill organically.
- **Fluency assumption:** users range from deeply frum to lay Jews. The product must
  be usable and meaningful without knowledge of the Gemara or Hebrew terminology —
  explaining the name explains the premise.

---

## 3. Core experience (the loop)

1. Register a **Hebrew name** + one or more **needs**.
2. OtoDavar classifies the need and silently places the user in a **same-need pool**.
3. The user is anonymously associated with everyone else in that pool.
4. The user davens for people in their pool; others davening the same need receive
   the user's name in turn (**reciprocity is emergent, never enforced or exposed**).
5. No real-world identity or contact info is ever exchanged.

Long-term delivery vision (see Deferred): **one name per day**, optionally timed
~10 minutes before a chosen tefillah (Shacharis / Mincha / Maariv).

---

## 4. v1 scope (build this)

- Web app + backend database.
- Auth: email/password or magic-link.
- Registration: **Hebrew name** + select need(s) from a **broad** starter category set.
- Logged-in user sees the **full list of Hebrew names** in each of their pools.
- **Empty-pool state:** a warm, emotionally meaningful message — conceptually
  *"Baruch Hashem, this need is rare enough that no one else here shares it"* —
  paired with **curated resource links** (nonprofit / professional help) for that
  category, framed with care (see §7).
- **Email delivery** of a name: include **only if cheap and easy**; otherwise defer.
- **Design theme:** frum but accessible — Jewish/Torah visual identity, warm and
  reverent, legible to a lay Jew. No assumed Hebrew/Gemara fluency in the UI copy.

---

## 5. Deferred (post-v1, explicitly not now)

- One-name-per-day delivery cadence.
- SMS channel; WhatsApp.
- Timed sends ~10 min before a chosen tefillah.
- **Dynamic category splitting:** start broad; split a category into narrower ones
  only when the split still leaves **every** resulting sub-pool member with **≥3
  others**. Otherwise keep broad.
- **Contribution model:** voluntary, Jewish-friendly anchors ($0 / $3 / $7 / $18 /
  other). Covers hosting, DB, SMS, security, moderation; **surplus → tzedakah.**
- Multiple active needs management, frequency controls, family/community/shul accounts.

---

## 6. Guardrails (outside this product's identity)

- **Not a searchable directory.** No person-level search. You receive a name only
  because you yourself need *אותו דבר*.
- **Money never buys spiritual advantage.** No faster matching, more prayers, wider
  distribution of your name, or implied efficacy. The mechanism is identical for
  someone giving $0 and someone giving $100.
- **Never fabricate matches** to pad a thin pool. Real same-need only. Thin pools get
  honesty (rotation/repetition framed as sustained tefillah) or the empty-pool state.
- **Privacy of sensitive disclosures** (infertility, illness, unemployment, divorce,
  financial trouble) is core — identity stays hidden; only the Hebrew name circulates.

---

## 7. Sensitive-resource framing (duty of care)

- Empty-pool and category resource links touch mental-health, medical, and financial
  distress. Framing must be warm and optional, never clinical or alarming.
- **Partnerships with resource organizations are considered plausible/easy** — pursue
  vetted nonprofit partners rather than raw link dumps.
- Present help as an invitation ("if it would help, these people are here"), not a
  diagnosis or an obligation.

---

## 8. Success criteria (v1)

- Strangers will sign up, register a Hebrew name + need, and return to view their pool.
- Pools accumulate real same-need members over time in the broad categories.
- The empty-pool experience reads as meaningful, not as a failure/error state.
- No user can discover *who* another person is; only Hebrew names + shared need surface.

---

## 9. Assumptions & open items (not blocking v1)

- Names/needs are **self-reported and unverified** — acceptable for the spiritual
  mechanism; no verification planned.
- **Rabbinic haskama** is not required to build v1, but is likely valuable for
  credibility before wider promotion — flag as a launch-readiness item.
- **Tagging model (decided):** user picks one **broad category** from a fixed set,
  then adds free-form **sub-tags** (as many as fit). A **regex/keyword normalization
  ruleset** (admin-managed) maps raw input to **canonical tags** (e.g. `cancer` →
  health/refuah). Over time the UI **suggests existing canonical sub-tags** as the
  user types. Matching = same broad category, refined by shared canonical sub-tags,
  falling back to the broad pool when a sub-tag pool is thin.
- Starter broad-category set: refuah/health, shidduchim, fertility,
  parnassah/employment, family, financial, other.
- Email deliverability/cost check determines whether email lands in v1.

---

## 10. Handoff

Next: `/ce-plan` to design v1 — data model (users, Hebrew names, needs, pools,
category taxonomy), auth, pool-view UI, empty-pool state + resource-link system, and
the frum-but-accessible design system. Defer everything in §5.
