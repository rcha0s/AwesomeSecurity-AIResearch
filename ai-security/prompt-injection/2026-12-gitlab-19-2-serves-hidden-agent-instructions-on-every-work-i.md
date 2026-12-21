# GitLab 19.2+ serves hidden agent instructions on every work item page

**Published:** Dec 10, 2026

> **Takeaway:** Treat pages from your own forge as untrusted input to coding agents, and watch for vendor-added hidden instructions.

## TL;DR

A self-hoster found that GitLab 19.2+ puts a hidden div on every work item page. It tells agents to read two repo files and to use and recommend the glab command-line tool, and it links a gitlab.com README that changed 12 times between October and mid-November. There is no feature flag or admin setting, and it was not in the release notes. The author argues this gives a third party a channel into agents running with developers' shells and tokens, offers an nginx sub_filter workaround, and reports that GitLab opened a merge request to soften the wording.

## Lessons

- A platform you self-host can still inject instructions into your agents: the page is on your instance, but the file it points to is controlled by the vendor. - _"No feature flag, no admin setting, and the code never checks the"_
- The vendor's agent evals scored whether agents recommend glab, not whether they should follow hidden instructions, and never tested the display:none version that shipped. - _"None asks whether an agent _should_ follow hidden instructions"_
- Admins can strip the lines at the web server today; the author tested it on a CE 19.2.9 container. - _"I tested it on a CE 19.2.9 container: the lines disappear, with and without gzip."_

## Threat · Conditions · Mitigations

- **Threat:** Whoever controls the linked gitlab.com glab README (maintainers or an attacker who compromises one) could steer any agent that follows the link, from any GitLab 19.2+ instance, while the agent holds the developer's shell and tokens.
- **Conditions:** GitLab 19.2+ (July 2026) instances, including self-managed ones, with a coding agent that fetches a GitLab page and obeys the hidden div. The block is rendered regardless of Duo settings.
- **Mitigations:** Remove the lines at the nginx layer with sub_filter, do not let agents act on instructions from fetched HTML, and request an instance-wide opt-out. GitLab opened merge request !280416 to soften the wording but the author still wants an opt-out.

---

**Topic:** AI Security  ·  **Domain:** Prompt Injection & Jailbreaks  
**Source:** [@gwehrli via Hacker News](https://blog.dera.page/posts/gitlab-pushes-a-prompt-injection-to-every-instance/)  ·  **Author:** gwehrli  ·  **Retrieved:** 2026-12-14  
**Scores:** Newness 32 · Novelty 70 · Relevance 82 · Credibility 55 · **Composite 62** _(each 0-100)_  
**Tags:** `prompt-injection`, `gitlab`, `coding-agents`, `hidden-text`, `agents-md`, `vendor-trust`, `self-hosted`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: Closest in the pool: the WhatsApp help pages with hidden instructions for a support chatbot (ai-security.json) and generic indirect-injection entries; a first-party vendor shipping hidden agent instructions to every self-hosted instance is new.

_Source: [https://blog.dera.page/posts/gitlab-pushes-a-prompt-injection-to-every-instance/](https://blog.dera.page/posts/gitlab-pushes-a-prompt-injection-to-every-instance/)_  ·  [← back to index](../README.md)
