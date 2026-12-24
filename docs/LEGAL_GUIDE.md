# Legal Compliance Guide

> **Internal reference, not legal advice.** Have a qualified lawyer read the public pages.
> Law checked on 22 December 2026.

## Operator

| Field | Value |
|-------|-------|
| Operator, Grievance Officer and data contact | Gowtham Ram M |
| Email | gowthamm161@gmail.com |
| Address | Chennai, Tamil Nadu, India |
| First reply | 48 hours |
| Resolution | 30 days |

## The approach

Children read these stories too, so the site avoids collecting children's data instead of trying to
manage consent for it.

- **Reading is open.** No account; place, bookmarks and settings stay in the browser.
- **Accounts are 18+** and only add the owl. A birth month and year are asked before anything
  else, checked in the browser and never stored or sent.
- **The owl needs** a confirmed email, an adult record and the current consent version. The server
  enforces all three (`verify_owl_reader` in `backend/app/dependencies.py`).
- **Google sign-in** on the sign-in page removes a brand-new account at once, because it would have
  skipped the age question and the terms.
- **Deletion** is self-service: profile → Account → Delete my account (`DELETE /api/v1/me`).

## Data inventory

| Data | Where | Kept until |
|------|-------|-----------|
| Name, email, `ageBand`, `adultAffirmedAt`, `consentVersion` | Firestore `users/{uid}` (US) | Account deleted |
| Sign-in details | Firebase Authentication (US) | Account deleted, then up to 180 days at Google |
| Last 20 owl messages per story | Firestore `readerQaThreads` (US) | Conversation cleared or account deleted |
| Questions per day | Firestore `readerQaUsage` (US) | Account deleted |
| Site-wide questions per day | `readerQaUsage/site:{date}` | Holds no personal data |
| IP address, path, browser | Cloud Run logs | 30 days |
| IP address for speed limits | Server memory | Up to about an hour of use, or a restart |
| Place, bookmarks, badges, settings, conversation copy | Reader's browser | Reader clears it |

Sent to Sarvam AI: the question, story context, recent conversation and a hashed session id.

## Abuse limits

| Limit | Default | Setting |
|-------|---------|---------|
| Owl questions per account per day | 30 | `READER_QA_DAILY_LIMIT` |
| Owl questions for the whole site per day | 1,000 | `READER_QA_SITE_DAILY_LIMIT` |
| API requests per visitor per minute | 300 | `PUBLIC_REQUESTS_PER_MINUTE` |
| Stories per visitor per hour | 600 | `PUBLIC_STORIES_PER_HOUR` |

Visitor limits are counted separately by each server instance. They slow copying; they cannot stop it.

## Law this is built around

| Law | Position |
|-----|----------|
| India: DPDP Act 2023 and Rules 2025 | Main duties apply from **13 May 2027**. A child is anyone under 18, and their data needs verifiable parental consent. |
| India: IT Act 2000, 2011 privacy rules | Apply until then. |
| India: IT Rules 2021, amended 2026 | AI-labelling duties are aimed at intermediaries and realistic audio or pictures. Label any future narration as AI. |
| India: Consumer Protection Act 2019 | One-sided terms can be struck down as unfair, so the terms avoid them. |
| US: COPPA, amended rule in force 22 April 2026 | No personal data from under-13s beyond logs used to run the site. |
| EU: AI Act Article 50, from 2 August 2026 | The owl's window always says it is an AI. |
| EU and UK: GDPR | Rights, legal bases and transfers are covered in the Privacy Policy. |

## Known gaps

- **Logs from May 2027.** DPDP Rule 8 asks for certain data and logs to be kept for at least a year.
  Logs are kept 30 days today. Decide with a lawyer before May 2027, then update the Privacy Policy.
- **COPPA and a child-directed site.** A site aimed mainly at children cannot always rely on an age
  question. The position here is that accounts and the owl are offered to adults only.
- **EU or UK representative (GDPR Article 27).** None appointed. The site is not aimed at those
  countries, but it can be read there. Revisit if many account holders come from them.
- **Sarvam AI.** Its policy allows training on inputs unless opted out. Opt out in the Sarvam
  dashboard, and confirm its under-18 terms.
- **Age is self-declared.** Nothing proves it.

## When the terms or privacy policy change

1. Update the date in `*_UPDATED` in the page's content file.
2. If account holders must agree again, raise `CONSENT_VERSION` in `frontend/lib/user-consent.ts`
   **and** `reader_qa_min_consent_version` in `backend/app/config.py`, and deploy both.
3. Check the data inventory above against the code.
