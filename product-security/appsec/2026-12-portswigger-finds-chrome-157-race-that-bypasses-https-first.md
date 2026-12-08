# PortSwigger finds Chrome 157 race that bypasses HTTPS-First upgrades and warning

**Published:** Dec 8, 2026

> **Takeaway:** Browser downgrade protections can be raced; defenders should not treat HTTPS-First as a hard guarantee against HTTP-only origins.

## TL;DR

PortSwigger's Gareth Heyes found that two checks in Chrome's HTTPS-upgrade code disagree about whether a navigation is back/forward. One uses the tab's shared pending entry, the other uses the navigation itself. A page can use an iframe's history.back() to make a plain-HTTP top-level navigation load with no upgrade and no warning, after one earlier blocked navigation to that URL.

## Lessons

- The bug is two security checks that test different things: the interceptor reads the tab's single pending entry while the throttle reads the current navigation. - _"The two conditions don't test the same thing:"_
- The race window is wide because the check runs after an async HSTS lookup, so the first attempt worked. - _"The interceptor's check runs after an async HSTS lookup (a Mojo round trip)."_
- Impact reaches beyond the lab: any page controlling a top-level context can force an HTTP load after one blocked navigation, reopening downgrade and tampering attacks. - _"can make Chrome load an arbitrary http:// URL on port 80 without the HTTPS upgrade"_
- Proposed fix: check the navigation's own transition type instead of shared per-tab state. - _"A pending entry is shared by every frame in the tab and can belong to a different navigation."_

## Threat · Conditions · Mitigations

- **Threat:** A malicious page forces Chrome to load an attacker-chosen http:// URL on port 80 with no HTTPS upgrade and no interstitial, enabling response tampering and use of XSS on HTTP-only origins.
- **Conditions:** Chrome 154 to 157 with Always Use Secure Connections default; the URL must have failed an upgrade once in the same tab, and the attacker needs a top-level browsing context. Port 80 only.
- **Mitigations:** Interceptor should check the navigation's own transition type, as the throttle does. Do not trust HTTP-only origins in CORS; serve all subdomains over HTTPS with HSTS.

---

**Topic:** Product Security  ·  **Domain:** Application Security  
**Source:** [PortSwigger Research](https://portswigger.net/research/racing-past-https-first)  ·  **Retrieved:** 2026-12-08  
**Scores:** Newness 65 · Novelty 78 · Relevance 72 · Credibility 74 · **Composite 72** _(each 0-100)_  
**Tags:** `chrome`, `https-first`, `race-condition`, `cors`, `browser-security`, `portswigger`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: No prior Chrome HTTPS-Upgrades race found; PortSwigger research appears in the pools only for other topics (browser-powered desync attacks, CRLF desync).

_Source: [https://portswigger.net/research/racing-past-https-first](https://portswigger.net/research/racing-past-https-first)_  ·  [← back to index](../README.md)
