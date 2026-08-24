# OtoDavar — Notification Delivery Strategy

**Date:** 2026-08-24
**Status:** Decision note (research captured) — precedes a `/ce-plan` for delivery
**Scope:** How OtoDavar delivers the daily "please daven for [name]" reminder. This
is a **deferred v1 feature** (v1 is web-only; see the requirements/plan docs).

---

## TL;DR recommendation

Deliver reminders through a **channel-adapter pipeline** and let the user choose
their channel. Build in this order:

1. **Email first** — universal, no-install baseline; lowest lift; single-digit $/mo.
2. **PWA + Web Push (via Firebase Cloud Messaging)** — the strategic play: ~$0 per
   message forever, works on modern iOS/Android home screens, **no app store**.
   FCM is the Google-native, free push option (relevant since we're on Google Cloud).
3. **Telegram bot** — near-zero cost, trivial API, no carrier registration.
4. **SMS / WhatsApp** — later fallbacks for users who won't install anything; accept
   the cost and (for SMS) carrier-registration overhead.

**Do not lead with SMS.** It has the highest cost *and* the highest non-code
(regulatory) lift. Push + email beat it on both axes.

---

## Key correction to earlier thinking

An earlier internal take framed this as "SMS (hard) vs email (easy)" and missed the
best option. Two facts reframe it:

- **Firebase Cloud Messaging (FCM) push is free at any volume** and is native to
  Google Cloud/Firebase — so the cheapest good channel is push, not email or SMS.
- **iOS 16.4+ supports Web Push for Home-Screen PWAs with no Apple Developer
  account.** So push is reachable via an installable website, no native app required.

Google Cloud has **no first-party SMS or transactional-email send** (unlike AWS
SNS/SES); those channels always mean a third-party provider. Push (FCM) is the
exception — and it's the Google-native win.

---

## Channel comparison

| Channel | Marginal cost | Eng lift | Google-native | User friction | Role |
|---|---|---|---|---|---|
| **Email** | ~$0 (SES $0.10/1k; Resend free 3k/mo) | Lowest (~½ day) | No (3rd-party) | Almost none | No-install universal baseline |
| **Web Push (PWA + FCM)** | **~$0** | Low–med (~½–2 days) | **Yes (FCM, free)** | Must "install" PWA + allow notifications | Preferred channel; best economics |
| **Telegram bot** | ~$0 | Very low | No | Must use Telegram + start bot | Cheap bonus channel |
| **Calendar reminder** | ~$0 | Low | Google Cal API | Almost none | Secondary; don't push changing names through it |
| **SMS** | Moderate (+ number rental + 10DLC fees) | **High** (10DLC registration) | No | Almost none | Later fallback for non-installers |
| **WhatsApp** | Low | Medium (Meta templates) | No | Must use WhatsApp + opt in | Later fallback |

### Cost intuition at 1,000 daily subscribers
- **Push:** effectively $0/message.
- **Email:** ~30k msgs/mo → **single-digit $/mo** (SES) or free tier (Resend).
- **SMS:** **hundreds of $/mo** + per-number + 10DLC fees.

---

## Why each ranking

- **Email first** — Django already has `django.core.mail`; add `django-anymail`
  (SES/Resend/Postmark/Mailgun) — a config + API-key swap. Only real gate: verify a
  sending domain (SPF/DKIM/DMARC). Proves the daily-name loop cheaply for anyone.
- **Push (PWA + FCM)** — best long-run economics. Requires: a PWA manifest +
  service worker, Web Push subscription UX, FCM project, and a send path. iOS needs
  the user to "Add to Home Screen" first; Android is smoother. Free at scale.
- **Telegram** — `sendMessage` needs only `chat_id` + `text`. User must start the
  bot (`t.me/OtoDavarBot?start=token`); no carrier machinery. Cheapest after email.
- **Calendar** — a recurring event with a link back to the site; great UX, timezone
  handled by the user's device. Don't try to rewrite event contents daily — use it
  as a "tap for today's names" nudge, not the data channel.
- **SMS** — code is trivial (Twilio API), but US A2P **10DLC brand+campaign
  registration** is a days-to-weeks, fee-bearing, strictly-enforced gate, plus
  TCPA opt-in + STOP/HELP. Highest friction; do it only when demand justifies it.
- **WhatsApp** — Meta template/category approval overhead; later.

---

## Architecture (shared across all channels)

```
Cloud Scheduler (cron; per send-window / timezone bucket)
        │
        ▼
Cloud Run endpoint or Job  ──►  build today's reminder per user
        │                        (match name(s) via existing matching.py)
        ▼
   channel dispatch
   ┌───────┬────────┬──────────┬───────┬───────┐
  Email   WebPush  Telegram   SMS    WhatsApp  Calendar
 (anymail)(FCM)    (bot API) (Twilio)(Meta)   (ICS/API)
```

- A `NotificationChannel` per user: `{ channel, address/token, timezone,
  reminder_time, enabled }`.
- One **adapter interface** (`send(user, message)`); each channel implements it.
- **Build email first** → the scheduler, per-user send-time bucketing, dedupe, and
  the adapter seam are then done; every later channel is just another adapter.
- Reuse existing `needs/matching.py` to pick the name(s) to send.

---

## Compliance / non-code costs (flagged by research)

- **Consent + unsubscribe** for every recurring channel from day one (Gmail/Yahoo
  bulk-sender rules: SPF/DKIM/DMARC + one-click unsubscribe; SMS: TCPA opt-in +
  STOP/HELP).
- **Account deletion** — already built (`/account/delete/`); both app stores require
  it *if* we ever ship native apps (Apple in-app; Google in-app + web path).
- **App-store gotchas (only if we go native, which PWA avoids):** Apple guideline 4.2
  rejects thin website wrappers; Google Play now requires a **closed test with ≥12
  testers for 14 days** before production for new *personal* developer accounts.
  These are strong arguments for **PWA + Web Push before any native app.**

---

## Suggested milestones

1. **M1 — Email daily reminder** (~½–1 day code + DNS): `django-anymail` + provider,
   domain verify, `send_daily_names` management command, Cloud Scheduler → Cloud Run,
   per-user opt-in + unsubscribe. Proves retention cheaply.
2. **M2 — PWA + Web Push (FCM):** manifest + service worker, subscription UX, FCM
   send adapter. Make push the preferred channel.
3. **M3 — Telegram** adapter (cheap bonus).
4. **M4 — SMS/WhatsApp** only if non-installer demand justifies the registration.

Channel picker UX: *"How should we remind you? ○ App notification ○ Email ○ Telegram
○ Text message"* — push/email default; SMS last.

---

## Sources (from research)

- Web Push for Home-Screen web apps, iOS 16.4+ (WebKit blog)
- Firebase Cloud Messaging pricing = no per-message fee (Firebase pricing)
- Amazon SES pricing ($0.10/1k) ; Resend free tier (3k/mo)
- Gmail/Yahoo bulk sender requirements (SPF/DKIM/DMARC + one-click unsubscribe)
- Telegram Bot API (`sendMessage`), user-initiated
- Apple review guideline 4.2 (no thin wrappers); Google Play 12-tester/14-day rule;
  Apple/Google account-deletion requirements
