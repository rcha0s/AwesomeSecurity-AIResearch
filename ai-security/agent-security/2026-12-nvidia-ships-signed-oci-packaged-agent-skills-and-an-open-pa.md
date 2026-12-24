# NVIDIA ships signed OCI-packaged agent skills and an open package specification

**Published:** Dec 16, 2026

> **Takeaway:** Treat skills as signed, versioned release artifacts: pin a digest, verify both signatures, and install only approved versions.

## TL;DR

NVIDIA says skills and plugins change what a coding agent reads and runs, so teams need to know the publisher, whether files match what was signed, and which exact version was approved. It publishes signed skills and plugins on GitHub and as signed Open Container Initiative (OCI) packages in its NGC registry, and open-sourced a draft Agent Package Specification for other registries and agent harnesses. The walkthrough has the user check the manifest digest, verify the package signature with Cosign, then verify the embedded skill signature with model_signing before installing; two signatures cover different objects and the user should stop if either fails.

## Lessons

- Approval needs three facts: publisher identity, file integrity, and that the installed version is the approved one. - _"whether the files match what the publisher signed, and whether developers are installing the exact version that was approved"_
- Package-level and content-level signatures protect different things, so verify both and fail closed. - _"The two signatures cover different objects: the OCI signature authenticates the package manifest, while the skill signature verifies the included skill content."_
- A signature proves who published and that content is unchanged, not that the skill is safe; NVIDIA pairs it with separate evaluation evidence. - _"signature verification checks publisher identity and content integrity against a trusted NVIDIA signing key or certificate"_
- Mirroring an approved skill into an internal registry is not just a copy: signatures and verification material must travel with it, and NVIDIA says its demo does not validate the disconnected workflow. - _"Copying an approved release into a customer-controlled registry requires tooling that also transfers its required signatures and verification materials"_

## Threat · Conditions · Mitigations

- **Threat:** A tampered or unapproved skill or plugin installed into a coding agent, which can include executable scripts.
- **Conditions:** Teams install skills or plugins from public sources or registries without checking publisher signature and exact version.
- **Mitigations:** Distribute skills as signed, versioned packages through a controlled registry; verify package and skill signatures; review SBOM and evaluation reports before approval.

---

**Topic:** AI Security  ·  **Domain:** Agent & Harness Security  
**Source:** [source](https://developer.nvidia.com/blog/making-agentic-artifact-distribution-more-secure-with-verifiable-oci-packaged-skills/)  ·  **Retrieved:** 2026-12-17  
**Scores:** Newness 27 · Novelty 55 · Relevance 66 · Credibility 51 · **Composite 51** _(each 0-100)_  
**Tags:** `agent-skills`, `skill-signing`, `oci`, `supply-chain`, `cosign`, `nvidia`, `sbom`, `agent-package-spec`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: Chainguard's signed and digest-pinned agent skills and the ClawHub skill-registry poisoning item; the new part is NVIDIA's two-layer signature on OCI-packaged skills and the draft Agent Package Specification.

_Source: [https://developer.nvidia.com/blog/making-agentic-artifact-distribution-more-secure-with-verifiable-oci-packaged-skills/](https://developer.nvidia.com/blog/making-agentic-artifact-distribution-more-secure-with-verifiable-oci-packaged-skills/)_  ·  [← back to index](../README.md)
