# Legal Compliance Guide

> **This document is for internal reference only and does not constitute legal advice.** Consult a qualified lawyer for compliance decisions specific to your situation.

## Operator

| Field | Value |
|-------|-------|
| Operator | Gowtham Ram M |
| Grievance Officer | Gowtham Ram M |
| Email | gowthamm161@gmail.com |
| Address | Chennai, Tamil Nadu, India |
| Acknowledgment SLA | 48 hours |
| Resolution SLA | 30 days |

## Applicable Law

- **Digital Personal Data Protection Act, 2023** (DPDP Act)
- **Digital Personal Data Protection Rules, 2025** (DPDP Rules)
- **Information Technology Act, 2000** and **IT Rules, 2021** (Intermediary Guidelines and Digital Media Ethics Code)

## Live (Phase 1 — July 2026)

| Item | Status | Location |
|------|--------|----------|
| About page | Live | `/about/` |
| Disclaimer page | Live | `/disclaimer/` |
| Terms & Conditions | Live | `/terms/` |
| Privacy Policy | Live | `/privacy/` |
| Grievance Officer details | Live | Terms §11, Privacy §13 |
| Young-reader audience framing | Live | About, Terms §4, Privacy §5 |
| Under-18 parent/guardian requirement | Live | Terms §4, Privacy §5, RegisterForm |
| Option-2 pragmatic parental consent (UI + Firestore) | Live | RegisterForm → `users/{uid}` |
| Data inventory (actual fields) | Live | Privacy §3 |
| AI transparency disclosure | Live | Terms §7, Privacy §11, Disclaimer |
| DigiLocker / Rule 10 disclaimer (not yet implemented) | Live (policy) | Terms §4, Privacy §5 |
| Content complaint email template | Live | Terms §11, Privacy §13, Disclaimer §7 |
| IT Rules 2021 grievance path | Live | Terms §11, Privacy §13 |
| DPDP Board escalation mention | Live | Privacy §13 |
| Legal typography (`.legal-prose`) | Live | `globals.css` |
| Navbar About link | Live | `Navbar.tsx` |
| Footer legal links (About, Disclaimer, Terms, Privacy) | Live | `Footer.tsx` |
| Homepage About teaser + Disclaimer link | Live | `page.tsx` |

## Phase 2 (Not Yet Implemented)

| Item | Notes |
|------|-------|
| DigiLocker / Rule 10 identity-token verification | Verifiable digital parental consent for users under 18. Policy explicitly states this is a future enhancement. |
| Cookie consent banner | Analytics cookies disclosed in Privacy §10; no interactive banner yet. |
| Account deletion UX | Privacy §7 describes 30-day purge; no self-service delete button in profile yet. |
| Consent version bump workflow | When Terms/Privacy change materially, re-prompt users and increment `consentVersion`. |
| Data Principal rights self-service | Access/correction/erasure via email only; no in-app request form. |

## Consent Model (Option 2)

Under DPDP Rules 2025, the Platform uses **pragmatic parental consent**:

1. User declares age band at registration.
2. If under 18: parent/guardian name + email required.
3. User affirms parent/guardian approval.
4. System records: affirmation text, timestamp, `consentVersion`.

**Not implemented:** DigiLocker token exchange or government ID verification (Rule 10).

## Data Inventory (as disclosed)

| Field | Purpose |
|-------|---------|
| name | Display, account |
| email | Auth, communication |
| password / auth credentials | Authentication (Firebase) |
| ageBand | Age gating, consent routing |
| parentName, parentEmail | Under-18 consent (Option 2) |
| consent metadata | Affirmation, timestamp, consentVersion |
| reading progress | Sync across devices |
| bookmarks | User preference |
| Q&A interactions | Reader feature, daily limits |

## Content Complaint Process

1. User emails `gowthamm161@gmail.com`.
2. Subject: `[Content Complaint] <story title or empire>`.
3. Grievance Officer acknowledges within 48 hours.
4. Resolution within 30 days per IT Rules 2021.

## Review Checklist (before launch / after changes)

- [ ] All four legal pages render and link to each other
- [ ] Footer and navbar links resolve
- [ ] "Last updated: July 2026" is current
- [ ] No overclaim on DigiLocker or verifiable consent
- [ ] Data inventory matches actual Firestore schema
- [ ] Grievance Officer contact is reachable
- [x] RegisterForm collects age band + parent/adult consent and writes `users/{uid}`
