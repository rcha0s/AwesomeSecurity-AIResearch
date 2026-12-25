# PHP pre-announces and ships critical security fixes for all supported versions

**Published:** Dec 16, 2026

> **Takeaway:** Upgrade to the fixed 8.2 to 8.6 builds, and check first whether you run mod_php, gb18030 MySQL connections or legacy locales.

## TL;DR

On 16 Dec 2026 the PHP security team warned that a release due 17 Dec (14:00 to 14:30 UTC) would fix flaws in all supported versions, with a top severity of critical. The fixes shipped as PHP 8.2.37, 8.3.38, 8.4.29, 8.5.14 and 8.6.1. The Hacker News counts 15 flaws, five of them critical (CVSS 4.0 scores 9.2 to 9.3): two use-after-free bugs in Apache mod_php, a SQL injection through gb18030 strings, a shell-escaping bypass in legacy multibyte locales, and an OPcache bug when the JIT (just-in-time compiler) is on. BleepingComputer reports the two mod_php flaws allow unauthenticated remote code execution under specific configurations, with PHP-FPM and PHP-CGI not affected. The PHP team says the critical issues need non-default or uncommon setups, and The Hacker News says no advisory reports attacks and none of the five is in the CISA KEV catalog.

## Lessons

- The project gave a one-day warning with an exact release window, so teams can stage upgrades before details are public. - _"Users are strongly encouraged to prepare to upgrade promptly once the releases become available."_
- The project itself says the critical issues need non-default or uncommon setups, so exposure depends on configuration, not just version. - _"The issues rated CRITICAL require either non-default configuration or uncommon setups."_
- Every supported branch is affected, so no supported PHP version avoids the upgrade. - _"will address security vulnerabilities affecting all supported PHP versions"_
- Fixed versions are published per branch: 8.2.37, 8.3.38, 8.4.29, 8.5.14 and 8.6.1. - _"The PHP development team announces the immediate availability of PHP 8.2.37, PHP 8.3.38, PHP 8.4.29, PHP 8.5.14, and PHP 8.6.1."_

## Threat · Conditions · Mitigations

- **Threat:** Unauthenticated remote code execution in Apache mod_php through use-after-free bugs, plus injection bypasses in PHP escaping functions that apps rely on.
- **Conditions:** mod_php with PHP-backed error pages or virtual()/SSI; gb18030 MySQL connections with client-side escaping; legacy multibyte locales; JIT enabled. The demonstrated mod_php exploit still has to defeat address randomization (ASLR).
- **Mitigations:** Upgrade to the fixed version for your branch; until then use static Apache error pages, avoid virtual() and SSI, use utf8mb4 or server-side prepared statements, keep a C or UTF-8 locale, leave JIT off.

---

**Topic:** Product Security  ·  **Domain:** Application Security  
**Source:** [source](https://www.php.net/archive/2026.php)  ·  **Author:** xd  ·  **Retrieved:** 2026-12-17  
**Scores:** Newness 25 · Novelty 22 · Relevance 72 · Credibility 75 · **Composite 46** _(each 0-100)_  
**Tags:** `php`, `mod-php`, `apache`, `rce`, `sql-injection`, `use-after-free`, `patch-release`, `gb18030`  
**Also reported by:** [BleepingComputer](https://www.bleepingcomputer.com/news/security/php-fixes-two-critical-rce-flaws-in-apache-mod-php/), [The Hacker News](https://thehackernews.com/2026/12/php-patches-four-potential-rce-flaws.html), [The Hacker News](https://thehackernews.com/2026/12/to-me-my-php-admins-get-ready-for.html), [Imperva](https://www.imperva.com/blog/imperva-protects-against-cve-2026-151070-and-cve-2026-151113-php-vulnerabilities/) _(+4 corroborating)_  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: Earlier monthly PHP critical releases in the pool (the November 2026 release with seven critical flaws, PHP2Shell emergency patches).

_Source: [https://www.php.net/archive/2026.php](https://www.php.net/archive/2026.php)_  ·  [← back to index](../README.md)
