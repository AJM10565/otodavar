# Register otodavar.org via Google Cloud Domains

## 1. Fill in your contact info
Edit `deploy/contacts.yaml` with your real name, email, phone (E.164, e.g.
`+1.7735551234`), and mailing address. WHOIS privacy is on, so these stay private.

## 2. Run the registration (charges ~$12 to your billing account's card)
```bash
gcloud domains registrations register otodavar.org \
  --contact-data-from-file=deploy/contacts.yaml \
  --contact-privacy=private-contact-data \
  --yearly-price="12.00 USD" \
  --project=otodavar-demo-am
```
- It will show the price and ask you to confirm — type `y`.
- A verification email may be sent to the registrant address; click to confirm.
- Registration usually completes in under a minute; the domain then appears in
  `gcloud domains registrations list`.

## 3. Tell me when it's registered
Then I take over:
- Cloud DNS zone is auto-created with the registration.
- Map `otodavar.org` (+ `www`) to the Cloud Run service `otodavar`.
- Add the managed SSL cert (auto-provisions, ~15–60 min).
- Update the app's `DJANGO_ALLOWED_HOSTS` + `DJANGO_CSRF_TRUSTED_ORIGINS` so
  logins/forms work on the new domain.

## Notes
- The ~$12 is charged to your card, **not** the $300 credits (domain fees are excluded).
- Cloud Run hosting stays on the credits.
