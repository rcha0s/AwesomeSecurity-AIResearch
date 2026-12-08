# Italian spyware vendor hid UltraMob in an App Store app

**Published:** Dec 5, 2026

> **Takeaway:** Treat official app stores as filtered, not clean: for high-risk users, limit sideloading, review app permissions and keep iOS updated.

## TL;DR

Osservatorio Nessuno, an Italian digital rights group, found UltraMob, a cross-platform spyware framework that Robco SpA hid in an iPhone app called MySupport for six months, downloaded fewer than 5,000 times. The app only activated for targeted users who entered a redeem code, and it tricked them into granting microphone, contacts and photo access through fake features. The Android version was spread by phishing pages and used a dropper to get around Google's limits on sideloaded apps.

## Lessons

- Spyware can win permissions by disguising each request as a plausible app feature, so the permission prompt itself is not a safe signal. - _"the application provides an 'audio test' feature that plays a sound"_
- A redeem code gates the malicious path; researchers suspect it exists so that not every installer gets infected. - _"It's suspected that the redeem mechanism is a method used to avoid infecting every user who installs the app."_
- On Android a dropper app bypassed Restricted Settings so that a sideloaded payload could obtain accessibility control of the device. - _"which block sideloaded apps from obtaining Accessibility privileges"_
- The report describes app review being gamed by serving a harmless decoy and then switching behavior after approval, as seen in fake Meta Ads Manager apps. - _"serving a harmless decoy for review and then activating an attacker-controlled path after approval"_

## Threat · Conditions · Mitigations

- **Threat:** Commercial spyware distributed through the Apple App Store (iOS) and phishing-delivered APKs (Android) that records audio, tracks location and reads contacts, photos and messaging chats.
- **Conditions:** iOS users in Italy who installed MySupport and redeemed a code; the WhatsApp sandbox escape needed iOS 26.0 to 26.6.1 or 27.0 beta 4; Android users who sideloaded the phishing-delivered APK.
- **Mitigations:** Apple removed the app; patch iOS; avoid sideloading and do not disable Google Play Protect or grant accessibility rights to unknown apps.

---

**Topic:** Product Security  ·  **Domain:** Mobile & Device Security  
**Source:** [The Hacker News](https://thehackernews.com/2026/12/commercial-iphone-spyware-ultramob-went.html)  ·  **Retrieved:** 2026-12-05  
**Scores:** Newness 66 · Novelty 50 · Relevance 70 · Credibility 45 · **Composite 59** _(each 0-100)_  
**Tags:** `spyware`, `ios`, `android`, `app-store`, `social-engineering`, `accessibility-abuse`, `mercenary-spyware`, `italy`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: product-security.json 'Fake Meta Ads Manager apps pass App Review then switch on remotely'; new here is UltraMob's redeem-code and Shortcut activation, fake-feature permission prompts and Android dropper.

_Source: [https://thehackernews.com/2026/12/commercial-iphone-spyware-ultramob-went.html](https://thehackernews.com/2026/12/commercial-iphone-spyware-ultramob-went.html)_  ·  [← back to index](../README.md)
