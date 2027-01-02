# StepSecurity says Ansible Galaxy uploads ran code in its import worker

**Published:** Dec 28, 2026

> **Takeaway:** Do not re-download from Galaxy until Red Hat says which versions were affected, and revoke the Galaxy GitHub OAuth app if you ever used it.

## TL;DR

The Ansible community confirmed a Galaxy incident, and Galaxy has been offline since December 26. StepSecurity says the importer ran ansible-doc on uploaded collections, which executed their Python code inside a worker holding Galaxy's credentials, and the attacker read the results back through the import error log. It found no malicious change in 1,026 recovered collection versions but calls that not an all-clear.

## Lessons

- StepSecurity's analysis is that the importer ran ansible-doc, which imports uploaded Python code inside the worker that holds Galaxy's database, storage and cluster credentials. - _"which executes their Python code inside the import worker"_
- The attacker's payloads read results back through Galaxy's own import error log, so there is no command-and-control domain to block. - _"The code contains no external server and no command-and-control domain."_
- StepSecurity found no malicious change in 1,026 recovered versions but says this is not an all-clear and advises against re-downloading from Galaxy when it returns. - _"Do not re-download from Galaxy when it returns"_
- Community content on Galaxy is unsigned, so signature checks do not help. - _"Community content on Galaxy is unsigned"_
- Operators of self-hosted galaxy_ng can turn off the documentation step that runs uploaded code. - _"set `run_ansible_doc = False` in the importer configuration"_

## Threat · Conditions · Mitigations

- **Threat:** Anyone with a Galaxy publisher account could run code on Galaxy's servers by uploading a collection, which could expose its credentials and user tokens.
- **Conditions:** The root cause is StepSecurity's analysis of public evidence; Red Hat has not published one, and 14 attacker uploads from one namespace on December 7 are the evidence.
- **Mitigations:** Rotate credentials, revoke the Galaxy OAuth app, set run_ansible_doc to False on self-hosted instances, and verify downloads against git release tags.

---

**Topic:** Product Security  ·  **Domain:** Software Supply Chain  
**Source:** [StepSecurity](https://www.stepsecurity.io/blog/ansible-galaxy-compromise-what-we-verified-how-to-check-exposure)  ·  **Retrieved:** 2026-12-29  
**Scores:** Newness 16 · Novelty 38 · Relevance 80 · Credibility 47 · **Composite 46** _(each 0-100)_  
**Tags:** `ansible-galaxy`, `registry-compromise`, `code-execution-on-upload`, `oauth-tokens`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: Registry and build-worker code-execution incidents and the pattern of exfiltrating through the platform's own logs; the delta is the ansible-doc import vector.

_Source: [https://www.stepsecurity.io/blog/ansible-galaxy-compromise-what-we-verified-how-to-check-exposure](https://www.stepsecurity.io/blog/ansible-galaxy-compromise-what-we-verified-how-to-check-exposure)_  ·  [← back to index](../README.md)
