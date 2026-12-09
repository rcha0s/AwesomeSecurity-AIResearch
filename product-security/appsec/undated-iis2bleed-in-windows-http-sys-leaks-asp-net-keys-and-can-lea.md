# IIS2Bleed in Windows http.sys leaks ASP.NET keys and can lead to RCE

**Published:** Dec 9, 2026

> **Takeaway:** Install the December 2026 updates, rotate machineKeys on any server that may have been exposed, and disable HTTP/2 and HTTP/3 if you cannot patch.

## TL;DR

IIS2Bleed (CVE-2026-145705) is an out-of-bounds memory read in http.sys, the Windows HTTP kernel driver that IIS uses. A stale range count after an unsatisfiable HTTP/2 or HTTP/3 range is discarded lets an unauthenticated request read past a cached file, which on IIS can return web.config and its ASP.NET machineKey. With the key an attacker can forge ViewState data and run code. Microsoft patched it on December 8, 2026, a proof of concept exists, and no exploitation had been reported.

## Lessons

- The root cause is a stale range count in http.sys, and only HTTP/2 and HTTP/3 are affected, so a protocol-level workaround exists. - _"A stale range count in http.sys lets an unauthenticated HTTP/2 or HTTP/3 request read past the end of a cached file"_
- In the lab the memory read chained to code execution quickly, which makes an exposed machineKey as serious as a direct RCE. - _"Remote code execution was achieved in 39 requests and approximately one second."_
- If patching is not possible, turning off HTTP/2 and HTTP/3 in http.sys removes the vulnerable path, and HTTP/1.1 is not affected. - _"the recommendation is to disable both HTTP/2 and HTTP/3 in http.sys"_
- A patch does not undo earlier theft: stolen machineKeys keep working, so rotating them is part of remediation. - _"Patching does not invalidate previously stolen machineKeys, so rotating them is prudent if exposure occurred previously."_

## Threat · Conditions · Mitigations

- **Threat:** An unauthenticated HTTP/2 or HTTP/3 range request reads server memory, exposing web.config secrets such as the machineKey and database passwords, and can crash the host with a blue screen.
- **Conditions:** Windows hosts using http.sys for range processing over HTTP/2 or HTTP/3; the RCE step needs IIS with ASP.NET configurations that expose a usable machineKey. HTTP/1.1 is not affected.
- **Mitigations:** Apply the December 2026 updates, disable HTTP/2 and HTTP/3 in http.sys if patching is not possible, and rotate machineKeys after possible exposure.

---

**Topic:** Product Security  ·  **Domain:** Application Security  
**Source:** [BleepingComputer](https://www.bleepingcomputer.com/news/security/windows-iis2bleed-flaw-lets-hackers-steal-aspnet-keys-gain-rce/)  ·  **Retrieved:** 2026-12-09  
**Scores:** Newness 0 · Novelty 55 · Relevance 70 · Credibility 45 · **Composite 44** _(each 0-100)_  
**Tags:** `http-sys`, `iis`, `asp-net`, `machinekey`, `viewstate`, `memory-disclosure`, `http2`, `http3`, `proof-of-concept`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: No http.sys or IIS2Bleed entry in the pool. The machineKey and ViewState deserialization route to RCE and Heartbleed-style memory reads are known classes; the http.sys range-count trigger is the new part.

_Source: [https://www.bleepingcomputer.com/news/security/windows-iis2bleed-flaw-lets-hackers-steal-aspnet-keys-gain-rce/](https://www.bleepingcomputer.com/news/security/windows-iis2bleed-flaw-lets-hackers-steal-aspnet-keys-gain-rce/)_  ·  [← back to index](../README.md)
