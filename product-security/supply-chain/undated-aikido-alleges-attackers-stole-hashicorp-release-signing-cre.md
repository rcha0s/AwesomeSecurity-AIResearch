# Aikido alleges attackers stole HashiCorp release-signing credentials via GitHub bot accounts

**Published:** Dec 7, 2026

> **Takeaway:** Treat vendor-signed releases as unverified until the vendor confirms credential rotation: pin known-good versions and cross-check install instructions.

## TL;DR

Aikido researchers claim two HashiCorp bot accounts were used on December 5 to push malicious GitHub Actions workflows into a dozen repositories, stealing CI/CD secrets including release keys and Signore signing credentials. Aikido says it found no malicious code in default or release branches, releases or the developer site, but recommends pausing Terraform and Vault upgrades until HashiCorp confirms rotation. HashiCorp had not responded to The Register's questions at publication.

## Lessons

- Aikido alleges attackers abused two bot accounts to push malicious code to a dozen repositories; how the accounts were obtained is unknown. - _"two HashiCorp bot accounts were used on December 5 to push malicious code to a dozen GitHub repositories belonging to the infrastructure software biz."_
- The workflows were disguised as routine jobs, so CI secrets were exfiltrated by ordinary-looking Actions runs rather than by modifying released code. - _"set up GitHub Actions workflows that stole credentials under the guise of routine jobs, such as checking documentation."_
- GitHub's automatic secret masking in job logs is not a reliable control, since encoding a value before printing defeats it. - _"the attackers got around this by encoding the values before printing them."_
- Signature verification only reassures consumers while signing keys stay secret; if someone other than HashiCorp can sign, verification gives little assurance (Aikido says release keys and signing credentials were taken, and found no malicious release). - _"Terraform verifies signatures when installing providers, but that offers little reassurance if someone other than HashiCorp can sign them."_

## Threat · Conditions · Mitigations

- **Threat:** Allegedly, attackers used two HashiCorp bot accounts to add GitHub Actions workflows that exfiltrated CI/CD secrets from at least six repositories (including Vault, Packer, the developer portal and the AWS, Google Cloud and Azure Terraform providers), reportedly including production release keys, Signore signing credentials, registry publishing tokens and a Vercel API token that could alter download links on the developer site. Claims come from Aikido; HashiCorp has not confirmed.
- **Conditions:** Claims are Aikido's and unconfirmed by HashiCorp. Aikido says it found no malicious code on a default branch, release branch, release or the developer site deploy, and that GitHub controls stopped some jobs and attempts to reach the internal CI Vault failed. The risk is future abuse of stolen credentials until they are revoked.
- **Mitigations:** Per Aikido: stay on known-good versions, suspend upgrades of affected projects until HashiCorp confirms rotation and remediation, and verify installation commands from HashiCorp's website against another source. Reasonable additional hygiene is restricting who and what can create workflows and limiting bot account privileges.

---

**Topic:** Product Security  ·  **Domain:** Software Supply Chain  
**Source:** [The Register](https://www.theregister.com/security/2026/12/07/hashicorps-keys-to-the-kingdom-allegedly-nicked-in-github-raid/5314969)  ·  **Retrieved:** 2026-12-07  
**Scores:** Newness 0 · Novelty 60 · Relevance 86 · Credibility 46 · **Composite 51** _(each 0-100)_  
**Tags:** `hashicorp`, `terraform`, `vault`, `github-actions`, `ci-cd`, `signing-keys`, `supply-chain`, `allegation`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: No earlier HashiCorp item in the pool; related to generic CI secret-theft and Actions-based supply chain compromises. The delta is the alleged theft of a vendor's release-signing and registry-publishing credentials through bot accounts.

_Source: [https://www.theregister.com/security/2026/12/07/hashicorps-keys-to-the-kingdom-allegedly-nicked-in-github-raid/5314969](https://www.theregister.com/security/2026/12/07/hashicorps-keys-to-the-kingdom-allegedly-nicked-in-github-raid/5314969)_  ·  [← back to index](../README.md)
