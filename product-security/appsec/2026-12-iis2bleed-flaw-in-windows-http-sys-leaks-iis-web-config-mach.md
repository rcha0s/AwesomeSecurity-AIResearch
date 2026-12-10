# IIS2Bleed flaw in Windows http.sys leaks IIS web.config machine keys

**Published:** Dec 9, 2026

> **Takeaway:** Patch December 2026 Windows updates, rotate machineKeys if exposed, and hunt for 404-then-206 patterns in IIS logs.

## TL;DR

IIS2Bleed (CVE-2026-145705) is an out-of-bounds read in the Windows HTTP kernel driver http.sys that lets an unauthenticated attacker read server memory over HTTP/2 or HTTP/3. On IIS it exposes web.config, including the ASP.NET machineKey, which the attacker can use to sign malicious ViewState data and reach remote code execution (RCE). In lab tests the machineKey took 36 requests and RCE 39; Microsoft patched it in December 2026 and no exploitation in the wild was reported. This is a separate bug from NemesIIS (CVE-2026-142748), though both end at stolen machine keys.

## Lessons

- The root cause is a stale range count: after dropping an unsatisfiable HTTP range, the driver kept the old count and read past the cached file. - _"http.sys retains the original range count when discarding an unsatisfiable range, resulting in an out-of-bounds memory read."_
- An info leak becomes RCE when it exposes a signing key: a stolen machineKey makes forged ViewState look legitimate, and deserialization does the rest. - _"The RCE step occurs when ASP.NET deserializes malicious ViewState data, which it trusts because the attackers cryptographically signed it using the stolen machineKey."_
- If you cannot patch, turn off HTTP/2 and HTTP/3 in http.sys; HTTP/1.1 is not affected. - _"If patching is not possible, the recommendation is to disable both HTTP/2 and HTTP/3 in http.sys."_
- Patching does not undo earlier theft, so rotate machine keys, and hunt in IIS logs for a 404 on a short filename followed by a 206 to the same client. - _"Patching does not invalidate previously stolen machineKeys, so rotating them is prudent if exposure occurred previously."_

## Threat · Conditions · Mitigations

- **Threat:** An unauthenticated remote request over HTTP/2 or HTTP/3 reads past the end of a cached file, leaking web.config (machineKey, database passwords), source code and other users' page content, and can lead to RCE through forged ViewState; a single request can also crash the host with a blue screen.
- **Conditions:** Windows with http.sys serving HTTP/2 or HTTP/3 (HTTP/1.1 is not affected); RCE needs an IIS/ASP.NET setup where the leaked machineKey is used for ViewState. Other applications that use http.sys range processing may leak process memory too.
- **Mitigations:** Install the December 2026 Microsoft security updates, or disable HTTP/2 and HTTP/3 in http.sys; rotate machineKeys if exposure may have occurred; look for 404-then-206 patterns in IIS logs, suspicious IIS worker child processes and web shells.

---

**Topic:** Product Security  ·  **Domain:** Application Security  
**Source:** [BleepingComputer](https://www.bleepingcomputer.com/news/security/windows-iis2bleed-flaw-lets-hackers-steal-aspnet-keys-gain-rce/)  ·  **Retrieved:** 2026-12-10  
**Scores:** Newness 58 · Novelty 55 · Relevance 72 · Credibility 45 · **Composite 59** _(each 0-100)_  
**Tags:** `iis`, `http-sys`, `asp-net`, `machine-key`, `viewstate`, `info-leak`, `rce`, `http2`, `http3`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: Out-of-bounds-read leaks in web servers (Heartbleed-style) and ViewState deserialization via leaked machineKeys; the Idunno.AntiCsrf entry in product-security.json covers a different IIS deserialization path.

_Source: [https://www.bleepingcomputer.com/news/security/windows-iis2bleed-flaw-lets-hackers-steal-aspnet-keys-gain-rce/](https://www.bleepingcomputer.com/news/security/windows-iis2bleed-flaw-lets-hackers-steal-aspnet-keys-gain-rce/)_  ·  [← back to index](../README.md)
