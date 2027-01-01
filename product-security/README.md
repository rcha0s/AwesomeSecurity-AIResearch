# Product Security

> Securing products: application security, supply chain, cloud & infra, identity, mobile, plus red teaming and threat modeling (AI-assisted or not).

_10 vetted findings · updated 2027-01-01 · ranked by composite · findings from the latest 31 days · [93 held for review](../REVIEW.md)._

## 📈 Trending & In the News

_Not new ideas - what the field is watching now: the editorial pass and the news gate. News is kept for good; findings are not._

- **[ProjectDiscovery's leaked CI token shipped signed stealer templates and secret-printing actions](https://safedep.io/blog/projectdiscovery-supply-chain-attack-nuclei-templates)**
  _Why now: A live incident reported by three outlets on 1 January 2027: a leaked CI token led to signed credential-stealing templates and secret-printing GitHub Actions, with concrete version windows and mitigations. Held only because verifier-scored… · newsworthy · widely-reported · active-exploitation · timely · high-relevance_
- **[Attackers exploit Mitel MiCollab command injection that needs no login](https://nvd.nist.gov/vuln/detail/CVE-2026-146888)**
  _Why now: Unauthenticated remote code execution in Mitel MiCollab exploited in December 2026 as part of a multi-flaw wave; the exposure test is whether the conferencing component is internet-reachable. · cve · active-exploitation · timely_
- **[Zapier attacker used an employee account to query customer records and configs](https://thehackernews.com/2027/01/zapier-breach-exposes-customer-records.html)**
- **[BreachLock vendor post argues AI pentests should prove exploits, not count findings](https://thehackernews.com/2027/01/ai-powered-autonomous-pentesting-in.html)**
- **[SafeDep says agentic pentests miss malicious packages that steal credentials](https://safedep.io/blog/agentic-pentesting-supply-chain-gap)**
- **[ZeroTier discloses breach via suspected zero-day and tells users to recreate networks](https://thehackernews.com/2026/12/zerotier-discloses-breach-linked-to.html)**
- **[Zoho customer contact data exposed after attackers compromised two employee accounts](https://www.bleepingcomputer.com/news/security/zoho-confirms-data-breach-after-hackers-compromise-employee-accounts/)**
- **[SecurityWeek weekly roundup of breaches, backdoors and AI-lab security news](https://www.securityweek.com/in-other-news-anthropic-foils-cyberattacks-100k-starlink-hack-linux-backdoor/)**
- **[Vim terminal editor flaw lets crafted text files run commands](https://www.bleepingcomputer.com/news/security/vim-flaw-lets-a-crafted-text-file-run-commands-when-opened/)**
- **[P7 iPhone stealer hides its server addresses inside brand logo images](https://thehackernews.com/2026/12/thousands-of-iphones-infected-with.html)**
- **[Ubiquiti patches 10 UniFi OS flaws, including two CVSS 9.6 bugs](https://thehackernews.com/2026/12/ubiquiti-patches-critical.html)**
- **[CISA says attackers are exploiting a PaperCut NG/MF weak authentication flaw](https://nvd.nist.gov/vuln/detail/CVE-2026-94182)**
- **[CISA says attackers are exploiting a VMware vCenter command injection flaw](https://nvd.nist.gov/vuln/detail/CVE-2026-149566)**
- **[CISA says attackers exploit a PaperCut MF file path flaw](https://nvd.nist.gov/vuln/detail/CVE-2026-160618)**
- **[CISA says attackers exploit a PaperCut NG/MF access control flaw](https://nvd.nist.gov/vuln/detail/CVE-2026-160616)**
- **[CISA says attackers exploit a Trellix HX Console server-side request forgery flaw](https://nvd.nist.gov/vuln/detail/CVE-2026-13403)**
- **[Fake IT support scam installs SynkLoader and uploads files with 28 extensions](https://bit.ly/4Dr33Ik)**
- **[New RPG Stealer malware poses as a Chrome update on Macs](https://thehackernews.com/2026/12/new-macos-rpg-stealer-poses-as-chrome.html)**
- **[StepSecurity says Ansible Galaxy uploads ran code in its import worker](https://www.stepsecurity.io/blog/ansible-galaxy-compromise-what-we-verified-how-to-check-exposure)**
  _Why now: Live registry compromise with concrete exposure checks and a clear lesson about code that runs on upload. · newsworthy · widely-reported · timely · high-relevance_
- **[Attacker breached Citrix Endpoint Management cloud through a known Apache Axis flaw](https://www.securityweek.com/citrix-cloud-service-hacked-via-known-apache-vulnerability/)**
- **[Attackers exploited HaloPSA's Halo2Shell zero-day a day after public proof-of-concept](https://www.securityweek.com/halopsa-zero-day-halo2shell-exploited-one-day-after-disclosure/)**
- **[iOS 27 Connectivity Assist lets iPhones bypass Microsoft Defender Web Protection blocks](https://www.bleepingcomputer.com/news/microsoft/microsoft-defender-fails-to-block-malicious-sites-on-iphones/)**
- **[CISA says attackers are exploiting a GLPI file exposure flaw](https://nvd.nist.gov/vuln/detail/CVE-2020-15175)**
- **[CTM360 proposes eight edge rules to counter agentic attack frameworks](https://thehackernews.com/2026/12/a-defensive-framework-to-mitigate.html)**
- **[Livewire patches critical unauthenticated code execution flaw in versions 4.3.2 to 4.4.13](https://thehackernews.com/2026/12/laravel-livewire-patches-critical-flaw.html)**
- **[Global banks shift tech spending to cyber defense as AI aids attackers](https://www.insurancejournal.com/news/international/2026/12/29/897224.htm)**
- **[Apache ActiveMQ Classic flaw allows unauthenticated code execution via WebSocket connector](https://thehackernews.com/2026/12/critical-apache-activemq-flaw-allows.html)**
- **[Hacker News recap tracks W3C and ScyllaDB breaches and malicious agent skills](https://thehackernews.com/2026/12/recap-iphone-0-day-halo2shell.html)**
- **[CISA says attackers are exploiting a SonicWall SMA1000 authentication bypass](https://nvd.nist.gov/vuln/detail/CVE-2026-152654)**
- **[Attackers hijack EZTV torrent site downloads to spread Windows malware](https://securityaffairs.com/206695/hacking/eztv-hacked-hundreds-of-tv-downloads-swapped-for-windows-malware.html)**
- **[Researchers got remote code execution on Starlink terminals before SpaceX patched](https://www.theregister.com/security/2026/12/28/starlink-praised-for-quick-patch-of-rce-vuln-in-dishy-terminal/5318495)**
- **[Cacti flaw lets unauthenticated attackers create admin accounts on some nginx setups](https://thehackernews.com/2026/12/critical-cacti-flaw-lets-attackers.html)**
- **[Calif shows a flaw letting nearby attackers push AirDrop files unprompted](https://thehackernews.com/2026/12/researchers-exploit-ios-certificate.html)**
- **[Adminer fixes a critical pre-login code execution flaw](https://thehackernews.com/2026/12/adminer-fixes-critical-pre-auth-rce.html)**
- **[Lazarus rewrites BLINDINGCAN backdoor and adds Chrome and Edge password theft tools](https://thehackernews.com/2026/12/lazarus-deploys-rewritten-blindingcan.html)**
- **[Palo Alto Networks to acquire AI pentesting startup Terra Security](https://www.securityweek.com/palo-alto-networks-to-acquire-terra-security-in-reported-500-million-deal/)**
- **[PaperCut warns attackers use AI to exploit NG and MF servers](https://www.bleepingcomputer.com/news/security/papercut-ng-mf-servers-targeted-in-ai-assisted-zero-day-attacks/)**
- **[Compromised accounts push secret-dumping code into Frappe and cBioPortal CI](https://safedep.io/blog/frappe-cbioportal-ci-secrets)**
- **[ScyllaDB Cloud breach exposes data of eleven customers and source code](https://www.securityweek.com/scylladb-cloud-breach-exposes-customer-data-and-source-code/)**
- **[Milvus CI bot pushed a credential stealer into pymilvus 3.0.6 on PyPI](https://www.stepsecurity.io/blog/pymilvus-compromised-pypi-3-0-6-credential-stealer)**
  _Why now: A bot account with push access released a credential stealer to PyPI through trusted publishing; widely reported and teaches that release-identity compromise defeats publish-token hygiene. · newsworthy · widely-reported · timely · high-relevance_
- **[Trellix patches three critical HX appliance flaws, at least one exploited as a zero-day](https://www.securityweek.com/critical-trellix-vulnerabilities-linked-to-zero-day-attacks/)**
- **[Wiz CIRT sees 4.5x incident requests as AI-enabled attacks surge](https://www.wiz.io/blog/ai-cyber-incident-trends-data)**
- **[Eclypsium InfraTrust report flags exploited network appliance flaws and AI agent attacks](https://www.bleepingcomputer.com/news/security/infratrust-warns-of-exploited-network-device-flaws-ai-powered-attacks/)**
- **[QuickFetch skimmer hits DigiCert checkout through third-party scripts](https://www.bleepingcomputer.com/news/security/digicert-barnes-and-noble-sites-compromised-to-steal-credit-cards/)**
- **[Grafana patches critical SQL Expressions race condition reachable by Viewer-role users](https://thehackernews.com/2026/12/grafana-patches-critical-sql.html)**
- **[MongoDB Ops Manager flaw lets unauthenticated attackers reset Global Owner passwords](https://thehackernews.com/2026/12/critical-mongodb-ops-manager-flaw-lets.html)**
- **[Anthropic says maintainers patched 25% of 85,077 OSS Scanner reports](https://www.anthropic.com/research/oss-scanner-dec-2026)**
- **[Apple fixes iOS flaw possibly exploited, but not the public sandbox escape](https://www.theregister.com/security/2026/12/22/apple-wraps-up-another-iphone-zero-day-just-in-time-for-christmas/5318126)**
- **[Apple patches exploited iOS MobileBackup flaw and a long-lived BoringSSL certificate bug](https://thehackernews.com/2026/12/apple-patches-iphone-zero-day.html)**
- **[Cloudflare announces Autonomous WAF in closed beta to detect agentic scanning](https://blog.cloudflare.com/autonomous-waf/)**
- **[Ivanti pulls ITSM cloud offline after AI-driven attack steals customer credentials](https://www.theregister.com/security/2026/12/22/ivanti-down-and-out-pulls-it-service-management-cloud-offline-after-ai-powered-attack/5318108)**
- **[Datasette export-database plugin 0.3a3 fixes malicious-filename code execution bug found by Claude](https://simonwillison.net/2026/Dec/22/datasette-export-database/)**
- **[Hijacked sre-ci-robot account ships credential stealer in pymilvus 3.0.6](https://snyk.io/blog/pymilvus-pypi-compromise-credential-stealer/)**
- **[OpenWrt fixes 13-year-old unauthenticated root command execution flaw in uhttpd web server](https://thehackernews.com/2026/12/openwrt-patches-13-year-old-router-web.html)**
- **[Tophant's MopMonk offensive-security LLM beats its DeepSeek base on ExploitGym](https://thehackernews.com/2026/12/tophants-mopmonk-security-llm-lifts.html)**
- **[AuroraEx investment scam installs Android rooting and iOS wallet-stealing malware](https://thehackernews.com/2026/12/investment-scam-spreads-android-rooting.html)**
- **[HMRC confirms 2023 breach of 8.5 million records through unpatched WebLogic flaw](https://www.securityweek.com/british-tax-agency-data-breach-impacts-8-5-million/)**
- **[SecurityWeek year-end essay says vulnerability discovery now outpaces safe remediation](https://www.securityweek.com/2026-the-year-cybersecurity-changed-speed/)**
- **[Unit 42 details agentic offensive frameworks and defenses against them](https://unit42.paloaltonetworks.com/defense-against-agentic-offensive-frameworks/)**
- **[Researcher chains Google Messages attachment bug into zero-click code execution](https://thehackernews.com/2026/12/researcher-chains-rcs-attachment-flaw.html)**
- **[Apache fixes 39 Traffic Server flaws, two rated CVSS 10](https://www.securityweek.com/max-severity-vulnerabilities-patched-in-apache-traffic-server/)**
- **[Konami says hackers may have stolen 2.2 million account records](https://www.securityweek.com/konami-data-breach-may-affect-2-2-million-records/)**
- **[Token Security urges five 2027 deadlines for post-quantum migration](https://thehackernews.com/2026/12/your-post-quantum-migration-needs-five.html)**
- **[Omdia analyst says periodic pen testing cannot keep up with AI-speed attackers](https://www.darkreading.com/cybersecurity-operations/theresa-lanowitz-on-ai-driven-offensive-security-and-cyber-resilience)**
- **[Mitel names eight exploited MiCollab and MiVB SVI flaws](https://www.securityweek.com/mitel-details-eight-exploited-micollab-flaws-as-cisa-sounds-alarm/)**
- **[Fake GitHub issue fixes push malware to Codex and Claude Code users](https://www.bleepingcomputer.com/news/security/fake-fixes-in-openai-codex-claude-code-github-issues-push-malware/)**
- **[Microsoft's Project Hyenas AI scanner finds use-after-free in Linux ksmbd](https://www.microsoft.com/en-us/security/blog/2026/12/17/hyenas-found-missing-reference-ksmbd/)**
  _Why now: Microsoft's worked example of an AI audit workflow finding a ksmbd use-after-free; teaches the lifetime-not-locking bug class and where to look in kernel and C code review. · trending · high-relevance · timely_
- **[Attackers exploit a maximum-severity Cisco ASA and FTD remote code execution flaw](https://nvd.nist.gov/vuln/detail/CVE-2026-131524)**
  _Why now: Maximum-severity unauthenticated code execution on widely deployed Cisco firewalls, exploited in the wild and covered by several outlets this week. · newsworthy · widely-reported · cve · active-exploitation · timely_
- **[ServiceNow patches exploited CVE-2026-138442 unauthenticated sandbox escape in its AI Platform](https://thehackernews.com/2026/12/critical-servicenow-ai-platform-bug.html)**
- **[Mitel MiCollab command injection flaw is exploited in the wild, CISA says](https://nvd.nist.gov/vuln/detail/CVE-2026-155112)**
- **[Mitel MiCollab hard-coded credentials flaw CVE-2026-146879 is exploited in the wild](https://nvd.nist.gov/vuln/detail/CVE-2026-146879)**
- **[Mitel MiCollab insecure-default flaw CVE-2026-155111 is exploited in the wild](https://nvd.nist.gov/vuln/detail/CVE-2026-155111)**
- **[Node.js 26 JSON.parse flaw lets attackers crash servers, maybe run code](https://thehackernews.com/2026/12/critical-nodejs-26-jsonparse-flaw-could.html)**
- **[Elastic finds Rust backdoor SUOMIRAT with worm module in ClickFix attacks](https://thehackernews.com/2026/12/new-rust-based-suomirat-backdoor-with.html)**
- **[Chainguard says agent-driven merge volume outgrew GitHub Actions, builds isolated CI](https://www.chainguard.dev/unchained/when-agents-outpace-ci-how-chainguard-checks-keeps-up-with-2-000-merges-a-day)**
- **[Polish energy firms Orlen and Tauron hit by separate cyberattacks](https://www.bleepingcomputer.com/news/security/polish-energy-giants-hit-by-cyberattacks-disrupting-gas-station-sales/)**
- **[Broadcom patches 13 VMware flaws, three critical, enabling host code execution](https://thehackernews.com/2026/12/four-critical-vmware-flaws-could-enable.html)**
- **[Huntress reports Hostile Harbor phishing kit enrolls attacker authenticator within 18 seconds](https://thehackernews.com/2026/12/threatsday-18-second-account-hijack-ai.html)**
- **[Suspected Iranian hackers use fake Atlantic Council and CBS sites for backdoors](https://thehackernews.com/2026/12/suspected-iranian-hackers-use-fake.html)**
- **[Attackers exploit FortiWeb authentication bypass to plant admin backdoors that survive patching](https://nvd.nist.gov/vuln/detail/CVE-2026-142383)**
  _Why now: FortiWeb authentication bypass is exploited within days of the patch and attackers leave admin backdoors that survive patching, so defenders must audit accounts and rotate secrets, not only upgrade. · newsworthy · widely-reported · cve · active-exploitation · timely · high-relevance_
- **[PHP pre-announces and ships critical security fixes for all supported versions](https://www.php.net/archive/2026.php)**
  _Why now: PHP's monthly security release fixes five critical flaws across all supported branches, including two Apache mod_php code-execution bugs, and the exposure depends on specific configurations teams can check today. · newsworthy · widely-reported · cve · timely_
- **[Citizen Lab links a WeChat zero-click Android exploit to Candiru](https://www.wired.com/story/a-malicious-friend-request-could-hack-wechat-accounts-with-zero-clicks/)**
- **[Microsoft confirms attackers exploit IIS2Bleed HTTP.sys flaw to steal ASP.NET keys](https://www.bleepingcomputer.com/news/microsoft/microsoft-flags-windows-iis2bleed-flaw-as-actively-exploited/)**
- **[Attackers used stolen tokens to plant malicious workflows in Redis GitHub repositories](https://www.theregister.com/security/2026/12/17/redis-recovering-after-attackers-creamed-creds-boosted-backups/5317186)**
- **[OpenAI banned nearly 10,000 accounts over election interference attempts](https://openai.com/index/global-post-election-report)**
- **[PHP fixes two critical Apache mod_php remote code execution flaws](https://www.bleepingcomputer.com/news/security/php-fixes-two-critical-rce-flaws-in-apache-mod-php/)**
- **[Imperva says its protections cover two PHP vulnerabilities](https://www.imperva.com/blog/imperva-protects-against-cve-2026-151070-and-cve-2026-151113-php-vulnerabilities/)**
- **[Drupal core access-control flaw CVE-2026-154269 is exploited in the wild](https://nvd.nist.gov/vuln/detail/CVE-2026-154269)**
- **[Wiz says AI-powered attacks reach impact within minutes of initial access](https://www.wiz.io/blog/defending-against-ai-powered-attacks)**
- **[Node.js 26 JSON.parse flaw CVE-2026-143945 allows crashes and possible code execution](https://socket.dev/blog/nodejs-json-parse-rce?utm_medium=feed)**
- **[Drupal says attackers are exploiting a critical JSON:API flaw](https://thehackernews.com/2026/12/drupal-warns-of-actively-exploited.html)**
- **[OpenAI shows an AI model rewriting an NGINX exploit while it runs](https://www.theregister.com/ai-and-ml/2026/12/16/openai-floats-a-technique-that-makes-exploits-become-more-effective-as-they-run/5316880)**
- **[CISA adds Next.js middleware authorization bypass to its exploited vulnerabilities list](https://nvd.nist.gov/vuln/detail/CVE-2025-29927)**
- **[CISA says attackers exploit 2022 Apple out-of-bounds write flaw](https://nvd.nist.gov/vuln/detail/CVE-2022-32793)**
- **[CISA adds Windows HTTP.sys memory disclosure flaw to exploited vulnerabilities list](https://nvd.nist.gov/vuln/detail/CVE-2026-145705)**
- **[CISA adds exploited Adobe Experience Manager SSRF bug to KEV](https://nvd.nist.gov/vuln/detail/CVE-2025-54249)**
- **[CISA adds exploited Apache HTTP Server mod_rewrite encoding bug to KEV](https://nvd.nist.gov/vuln/detail/CVE-2024-38474)**
- **[CISA adds exploited Argo CD unauthenticated settings exposure bug to KEV](https://nvd.nist.gov/vuln/detail/CVE-2024-37152)**
- **[CISA adds exploited Claris FileMaker Server authorization bypass bug to KEV](https://nvd.nist.gov/vuln/detail/CVE-2026-86934)**
- **[CISA adds exploited F5 BIG-IP iControl REST privileged API bug to KEV](https://nvd.nist.gov/vuln/detail/CVE-2026-41225)**
- **[CISA adds exploited Grafana cross-site scripting and open redirect bug to KEV](https://nvd.nist.gov/vuln/detail/CVE-2025-4123)**
- **[CISA adds exploited Veeam Service Provider Console path traversal bug to KEV](https://nvd.nist.gov/vuln/detail/CVE-2026-58072)**
- **[CISA adds exploited Zyxel firewall authentication bypass bug to KEV](https://nvd.nist.gov/vuln/detail/CVE-2022-0342)**
- **[CISA says attackers exploit Liferay Portal and DXP cross-site scripting flaw](https://nvd.nist.gov/vuln/detail/CVE-2025-4576)**
- **[CISA says attackers exploit Liferay Portal and DXP open redirect flaw](https://nvd.nist.gov/vuln/detail/CVE-2024-25608)**
- **[Veeam Service Provider Console auth bypass CVE-2026-58073 is exploited in the wild](https://nvd.nist.gov/vuln/detail/CVE-2026-58073)**
- **[Oracle fixes 24-year-old Oracle24Shell flaw allowing unauthenticated remote command execution](https://www.bleepingcomputer.com/news/security/24-year-old-oracle24shell-database-flaw-lets-remote-hackers-run-commands/)**
- **[Semperis and Tenable link Active Directory risk findings to exposure management](https://www.semperis.com/blog/semperis-and-tenable-connect-critical-identity-risk-data-to-security-exposure-management/)**
- **[Hostelworld breach exposed guest names, contact details and bookings](https://www.bleepingcomputer.com/news/security/hostelworld-data-breach-exposes-guest-bookings-contact-details/)**
- **[Omega says hackers used a third-party component flaw to reach customer data](https://www.bleepingcomputer.com/news/security/luxury-watchmaker-omega-discloses-data-breach-impacting-customers/)**
- **[Germany's BSI uses the Keenadu backdoor to warn infected Android tablet owners](https://thehackernews.com/2026/12/germany-sends-security-alerts-to.html)**
- **[GitLab patches critical ExifTool flaw that can run code from crafted images](https://thehackernews.com/2026/12/gitlab-patches-critical-exiftool-flaw.html)**
- **[Pendlock Rust backdoor runs only on computers its operators approve](https://thehackernews.com/2026/12/new-pendlock-rust-backdoor-runs-only-on.html)**
- **[CISA adds exploited PingIDM script-execution flaw CVE-2026-80325 to its KEV catalog](https://nvd.nist.gov/vuln/detail/CVE-2026-80325)**
  _Why now: Exploited identity-server flaw where upgrading to the fixed release also needs a configuration update, so a plain version bump may leave you exposed. · newsworthy · cve · active-exploitation · timely_
- **[Fortinet FortiAnalyzer and FortiManager authentication flaw is exploited, CISA warns](https://nvd.nist.gov/vuln/detail/CVE-2026-147577)**
  _Why now: Fresh (Dec 10) unauthenticated command-execution flaw in Fortinet management planes, exploited in the wild with a 3-day CISA deadline; a narrow set of affected versions to check now. · newsworthy · cve · active-exploitation · timely_
- **[Acronis Backup plugins for cPanel and Plesk have an exploited authorization flaw](https://nvd.nist.gov/vuln/detail/CVE-2026-87887)**
  _Why now: Second exploited Acronis Backup plugin flaw in weeks, covered by BleepingComputer, SecurityWeek and The Hacker News; fixed builds and a 1.9.4 to 1.9.3 downgrade path are given. · newsworthy · cve · active-exploitation · widely-reported · timely_
- **[ANY.RUN says loaders overtook infostealers and device-code phishing rose](https://thehackernews.com/2026/12/2026-cyber-threat-trends-no-soc-can.html)**
- **[Malicious commits to Bex repository leak secrets through public CI logs](https://thehackernews.com/2026/12/bex-supply-chain-attack-dumps.html)**
- **[Allstate says an AI-driven cyberattack disrupted systems in November](https://www.insurancejournal.com/news/national/2026/12/15/895995.htm)**
- **[Amnesty names Kryptos Logic as major exploit supplier to Intellexa](https://www.theregister.com/security/2026/12/14/without-them-predator-was-useless-researchers-finger-us-vendor-as-spyware-strains-0-day-source/5316424)**
- **[Mitel updates MiCollab hardening script as exploitation continues before patches](https://thehackernews.com/2026/12/mitel-issues-revised-micollab-hardening.html)**
- **[NemesIIS attacks on Windows IIS keep widening, now hitting US government sites](https://arstechnica.com/security/2026/12/one-of-the-most-critical-windows-vulnerabilities-ever-keeps-getting-hammered/)**
- **[Mailbird Next 4.38.2 Windows installer and updates were trojanized in supply-chain attack](https://www.bleepingcomputer.com/news/security/official-windows-mailbird-installer-compromised-to-push-malware/)**
- **[Attackers poison Popup Maker plugin notice feed to backdoor WordPress sites](https://www.bleepingcomputer.com/news/security/hackers-poison-popup-maker-plugin-feed-to-backdoor-wordpress-websites/)**
- **[Python fastcore path traversal CVE-2026-65320 stays unpatched five months after report](https://www.bleepingcomputer.com/news/security/critical-python-fastcore-flaw-unpatched-5-months-after-disclosure/)**
- **[0day Rubbish open-sources Plumb, its AI zero-day hunting agent](https://0day-rubbish.com/blog)**
- **[StepSecurity adds Terraform registry controls after two provider CI compromises](https://www.stepsecurity.io/blog/secure-registry-now-supports-the-terraform-registry-protect-your-infrastructure-from-compromised-providers-and-modules)**
- **[Tracebit game lures slowed AI attack agents, cutting objectives met by 21%](https://www.bleepingcomputer.com/news/security/ai-powered-cyberattacks-can-be-disrupted-by-tetris-breakout/)**
- **[Microsoft details Turla-linked ShadowWraith backdoor that runs C# in memory](https://thehackernews.com/2026/12/microsoft-details-shadowwraith-windows.html)**
- **[CISA lists Vite code injection bug from improper output escaping as exploited](https://nvd.nist.gov/vuln/detail/CVE-2026-140097)**
- **[Trail of Bits finds unpatched critical flaws in orjson JSON library](https://simonwillison.net/2026/Dec/11/unpatched-critical-vulnerabilities-in-orjson/)**
- **[FL Studio fixes code execution flaw triggered by crafted project files](https://www.bleepingcomputer.com/news/security/fl-studio-tells-users-please-update-to-fix-code-execution-flaw/)**
- **[Trail of Bits discloses unpatched critical flaws in the orjson Python library](https://www.bleepingcomputer.com/news/security/unpatched-critical-orjson-python-library-flaws-allow-code-execution/)**
- **[China-linked Plume Castle exploited SharePoint zero-day two months before patch](https://thehackernews.com/2026/12/sharepoint-0-day-exploited-2-months-pre.html)**
- **[Citrix patches six critical NetScaler flaws, and no exploitation is known](https://thehackernews.com/2026/12/citrix-patches-six-critical-netscaler.html)**
- **[GitHub says the May breach copied about 4,300 internal repositories](https://thehackernews.com/2026/12/github-confirms-enterprise-customer.html)**
- **[Pentera shows its AI pentest agent placing a 1-cent order for a TV](https://thehackernews.com/2026/12/inside-pentera-apps-how-ai-agent.html)**
- **[Unit 42 reports active exploitation of NemesIIS ASP.NET flaw in IIS](https://unit42.paloaltonetworks.com/nemesiis-cve-2026-142748/)**
  _Why now: Critical unauthenticated ASP.NET/IIS flaw mass-exploited within a day of the patch; teachable point is that patching does not evict attackers who stole machine keys, so rotate them. · widely-reported · cve · active-exploitation · timely · high-relevance_
- **[F5 says critical BIG-IP APM flaw and an AI Guardrails flaw are exploited](https://thehackernews.com/2026/12/f5-warns-of-two-actively-exploited.html)**
- **[Wiz Dev Companion scans coding-agent output inside the session via hooks](https://www.wiz.io/blog/introducing-wiz-dev-companion)**
- **[Wazuh sponsored post pitches threat hunting for AWS keys, eBPF and persistence](https://www.bleepingcomputer.com/news/security/threat-hunting-with-wazuh-finding-threats-that-evade-detection/)**
- **[Project Zero's ZForge tool finds uninitialized memory leak in apple-zlib](https://projectzero.google/2026/12/ubiquitous-binary-zlib.html)**
- **[Autonomous AI attacker ARTEX took a lab fintech to Domain Admin](https://agenticir.si/research/artex-vs-mizan-chain)**
- **[orjson has unpatched flaws enabling code execution and altered JSON parsing](https://blog.trailofbits.com/2026/12/10/unpatched-critical-vulnerabilities-in-orjson/)**
- **[Attackers mass-exploit NemesIIS, a critical ASP.NET flaw, within hours of patch](https://arstechnica.com/security/2026/12/critical-windows-vulnerability-is-under-mass-exploitation-by-dozens-of-adversaries/)**
- **[Palo Alto PAN-OS SAML signature flaw added to CISA exploited list](https://nvd.nist.gov/vuln/detail/CVE-2026-0342)**
- **[Cisco Secure Email Gateway root-access flaw is under active exploitation](https://www.theregister.com/patches/2026/12/10/cisco-secure-email-gateway-remote-code-execution-vuln-under-active-exploit-says-cisa/5315861)**
- **[Socket CTO discusses AI agents and package supply chain attacks on podcast](https://socket.dev/blog/changelog-ai-agents?utm_medium=feed)**
- **[Apache HTTP Server 2.4.72 fixes critical mod_http2 flaw enabling possible code execution](https://thehackernews.com/2026/12/apache-patches-critical-http2-flaw-that.html)**
- **[Exposed ransomware server shows attackers held 238 FortiGate firewalls across 27 countries](https://www.bleepingcomputer.com/news/security/exposed-ransomware-server-reveals-238-compromised-fortigate-firewalls/)**
- **[Attackers probe Ivanti ITSM one day after critical remote-code-execution patch](https://thehackernews.com/2026/12/attackers-target-ivanti-itsm-just-one.html)**
- **[Trail of Bits and OpenAI disclose unpatched code-execution flaws in orjson](https://thehackernews.com/2026/12/python-library-with-238-million-monthly.html)**
- **[Shared vendor systems let one breach hit whole industries, insurers say](https://www.darkreading.com/cyber-risk/sector-shared-systems-driving-risk)**
- **[Tracebit lures offensive AI agents into playing video games instead of hacking](https://www.darkreading.com/cybersecurity-operations/researchers-trick-offensive-ai-agents-video-games)**
- **[NemesIIS, a critical ASP.NET flaw, was exploited within hours of disclosure](https://www.imperva.com/blog/nemesiis-cve-2026-142748-critical-remote-code-execution-vulnerability-in-microsoft-iis-and-asp-net/)**
- **[IIS2Bleed in Windows http.sys leaks ASP.NET keys and can lead to RCE](https://www.bleepingcomputer.com/news/security/windows-iis2bleed-flaw-lets-hackers-steal-aspnet-keys-gain-rce/)**
- **[Chrome 159 and Firefox 162 patch 387 flaws, none exploited](https://www.securityweek.com/chrome-firefox-updates-patch-387-vulnerabilities/)**
- **[WhatsApp for Android IP-leak flaw added to CISA exploited-vulnerabilities list](https://nvd.nist.gov/vuln/detail/CVE-2026-23871)**
- **[Microsoft ships emergency hotpatch after December fix failed on some servers](https://www.theregister.com/on-prem/2026/12/09/microsoft-issues-a-hotpatch-for-a-hotpatch-on-the-same-day/5315494)**
- **[Munich Re took all internet-facing systems offline after cyberattacks on group companies](https://www.securityweek.com/cyberattacks-hit-several-munich-re-group-companies/)**
- **[Attackers poisoned ExtendThemes plugin notification feeds to plant hidden WordPress admins](https://thehackernews.com/2026/12/hackers-poison-wordpress-plugin.html)**
- **[Ivanti, SAP and WatchGuard patch critical bugs, three rated CVSS 10.0](https://thehackernews.com/2026/12/ivanti-sap-and-watchguard-patch.html)**
- **[OpenAI describes using Codex to trace and mitigate shared-software vulnerabilities](https://openai.com/index/vulnerability-response-with-ai)**
- **[ExtendThemes plugin feeds poisoned to create rogue WordPress administrator accounts](https://www.bleepingcomputer.com/news/security/extendthemes-supply-chain-attack-creates-rogue-wordpress-admins/)**
- **[SAP fixes eight critical flaws in December patch day](https://www.securityweek.com/sap-patches-critical-flaws-on-december-2026-patch-day/)**
- **[Sponsored Reflectiz piece recaps five 2026 AI-agent attacks on web apps](https://thehackernews.com/2026/12/5-ai-attacks-of-2026-what-to-test-on.html)**
- **[Microsoft's December patches fix 1,330 flaws, two exploited, Talos says](https://blog.talosintelligence.com/microsoft-patch-tuesday-for-december-2026/)**
- **[Researcher r3nzsec releases 400 GB of data from ARTEX agentic attack](https://x.com/r3nzsec/status/2130301812766810417)**
- **[Microsoft's final 2026 Patch Tuesday fixes 1,329 CVEs, two under attack](https://www.theregister.com/patches/2026/12/08/final-patch-tuesday-of-2026-puts-microsoft-on-the-naughty-list-with-1329-cves-2-zero-days/5315419)**
- **[Kora Security exits stealth with $20 million to build security AI agents](https://www.securityweek.com/kora-security-emerges-from-stealth-mode-with-20-million-in-funding/)**
- **[Fortra revokes all Cobalt Strike licenses after an AI-driven security event](https://www.bleepingcomputer.com/news/security/fortra-revokes-all-cobalt-strike-license-keys-after-cyberattack/)**
- **[Microsoft's December Patch Tuesday fixes a record 1,541 flaws, two exploited](https://www.bleepingcomputer.com/news/microsoft/microsoft-december-2026-patch-tuesday-fixes-1-541-flaws-four-zero-days/)**
- **[Nestlé investigates cyberattack claimed by two groups over leaked Entra ID records](https://www.bleepingcomputer.com/news/security/nestl-investigates-cyberattack-claimed-by-two-hacking-groups/)**
- **[Sponsored Acronis post lists five zero-day defense layers for service providers](https://www.bleepingcomputer.com/news/security/when-there-is-no-patch-five-layers-an-msp-needs-against-zero-day-attacks/)**
- **[Fortra revokes all Cobalt Strike license keys after an AI-driven attack](https://thehackernews.com/2026/12/fortra-revokes-all-current-cobalt.html)**
- **[Microsoft's December Patch Tuesday fixes 1,329 CVEs, including NemesIIS](https://www.darkreading.com/vulnerabilities-threats/microsoft-2026-1300-patch-tuesday-fixes)**
- **[Mops Stealer campaign used 3,500 fake GitHub repositories built to look legitimate](https://www.darkreading.com/application-security/github-infostealer-campaign-faked-legitimacy-months)**
- **[TeamViewer patches critical remote code execution chain in its clients, details withheld](https://www.teamviewer.com/en/resources/trust-center/security-bulletins/tv-2026-1017/)**
  _Why now: CVSS 10.0 remote code execution chain in a widely deployed remote-access client, patched today, with a concrete vendor-side mitigation and details withheld: patch now. · newsworthy · cve · timely · high-relevance_
- **[Microsoft says unpatched Exchange flaw is exploited via Outlook Web Access](https://www.bleepingcomputer.com/news/security/microsoft-warns-of-exchange-server-zero-day-exploited-in-attacks/)**
- **[Aikido alleges attackers stole HashiCorp release-signing credentials via GitHub bot accounts](https://www.theregister.com/security/2026/12/07/hashicorps-keys-to-the-kingdom-allegedly-nicked-in-github-raid/5314969)**
- **[Hundreds of fake Windows-app GitHub repos push ClickFix infostealers](https://www.bleepingcomputer.com/news/security/hackers-flood-github-with-fake-windows-apps-in-clickfix-attacks/)**
- **[Poland's prime minister says NSO Group had full access to Pegasus data](https://thehackernews.com/2026/12/polands-pm-says-nso-group-had-full.html)**
- **[Hacker News weekly recap leads with the Exchange zero-day under active attack](https://thehackernews.com/2026/12/weekly-recap-exchange-0-day-iphone.html)**
- **[Flare says GTA VI lures spread infostealers through fake GitHub repositories](https://www.bleepingcomputer.com/news/security/grand-theft-access-how-gta-vi-became-a-lure-in-a-cybercrime-ecosystem/)**
- **[CrowdStrike reports AI-assisted attacker breaching three organizations' Apereo CAS single sign-on](https://www.theregister.com/security/2026/12/07/now-were-starting-to-see-ai-bots-fake-sign-in-credentials-after-learning-from-past-attacks/5315159)**
- **[Pipedream shut down after attacker stole customers' static API keys](https://www.stepsecurity.io/blog/pipedream-security-incident)**
- **[Corelight-contributed piece argues multi-stage detection counters AI-driven attacks](https://thehackernews.com/2026/12/the-detection-gap-ai-driven-attackers.html)**
- **[Patchwork espionage group targeted 123 organizations with BADNEWS backdoor, Group-IB finds](https://thehackernews.com/2026/12/patchwork-hackers-target-123.html)**
- **[Attackers exploit unpatched Exchange Server cross-site scripting zero-day to hijack webmail sessions](https://www.darkreading.com/vulnerabilities-threats/attackers-critical-microsoft-exchange-zero-day)**
- **[Reuters factbox lists dozens of US company cyber incidents in 2026](https://www.insurancejournal.com/news/national/2026/12/07/894835.htm)**
- **[Fake Telegram exploit repo pulls malicious PyPI package that installs Epsilon Stealer](https://safedep.io/blog/pyparserdecode-fake-telegram-cve-epsilon-stealer)**
  _Why now: A live campaign teaches a concrete habit: a fake exploit proof of concept hides its malware in a pinned dependency, and the operator re-uploaded it within hours of PyPI's takedown. · newsworthy · timely · high-relevance_
- **[Italian spyware vendor hid UltraMob in an App Store app](https://thehackernews.com/2026/12/commercial-iphone-spyware-ultramob-went.html)**
  _Why now: Commercial spyware sat in the App Store for six months using redeem-code gating and fake-feature permission prompts; concrete hardening steps for at-risk users. · newsworthy · timely · high-relevance_
- **[Attackers exploit Rejetto HFS flaw to relay attacks on Check Point servers](https://thehackernews.com/2026/12/hackers-exploit-rejetto-hfs-to-target.html)**
  _Why now: CISA-listed exploited flaws (Rejetto HFS weak-PRNG admin-cookie forgery, TYPO3) with a compromised HFS host used as a relay against Check Point servers; teaches that small file servers are attack relays. · cve · active-exploitation · widely-reported · timely_
- **[Attackers exploit two Veeam Service Provider Console flaws and eight OpenEMR flaws](https://thehackernews.com/2026/12/hackers-exploit-10-veeam-and-openemr.html)**
- **[Mixpanel discloses new breach through a flaw in third-party open-source software](https://www.bleepingcomputer.com/news/security/mixpanel-discloses-new-security-breach-impacting-customers/)**
- **[Anthropic model finds pre-boot code execution flaw in EDK II firmware](https://www.anthropic.com/research/server-firmware-vulnerability)**
  _Why now: AI-found 2008-era firmware flaw (CVE-2026-97631) reported by multiple outlets this week; teaches that fuzzed legacy code is no longer presumed safe and that firmware patch lag means operators must cut exposure. · trending · widely-reported · cve · high-relevance_
- **[SecurityWeek roundup covers exploited Veeam bugs and AI-assisted Linux intrusions](https://www.securityweek.com/in-other-news-exploited-veeam-bugs-ai-assisted-linux-hacking-plc2shell-vulnerabilities/)**
- **[YouTube videos push Roblox extensions that steal cookies and AI sessions](https://research.checkpoint.com/2026/hidden-infostealers-in-browser-extensions-a-youtube-campaign-targeting-roblox-players/)**
- **[Woolworths restricts rewards app after cyberattack exposes 14 million members' data](https://www.theregister.com/cyber-crime/2026/12/04/woolworths-suspends-loyalty-program-as-14-million-members-pii-compromised/5314540)**
- **[Kaspersky finds EAGERBEE HiveMind plugin spying on Russian and Belarusian targets](https://thehackernews.com/2026/12/hackers-target-russia-and-belarus-with.html)**
- **[G.SKILL website download links swapped for backdoor malware](https://www.bleepingcomputer.com/news/security/gskill-website-hacked-to-distribute-malware-in-software-downloads/)**
- **[Linux kernel Netfilter flaw lets crafted IPv6 packets bypass firewall rules](https://www.bleepingcomputer.com/news/security/critical-21-year-old-linux-flaw-lets-hackers-bypass-firewall-rules/)**
- **[Intuit and OpenAI open-source NightFalcon to find workflow security flaws](https://openai.com/business/customer-stories/intuit)**
- **[Perplexity blocks autonomous AI agent probing for Amazon Bedrock credentials](https://www.perplexity.ai/hub/blog/how-perplexity-defended-against-an-autonomous-ai-attacker)**
- **[JetBrains patches critical TeamCity flaw that lets attackers hijack build agents](https://thehackernews.com/2026/12/critical-jetbrains-teamcity-flaw-lets.html)**
- **[American Bar Association website down over a week after AI-powered attack](https://www.bleepingcomputer.com/news/security/american-bar-association-battles-ai-powered-cyberattack/)**
- **[CODESYS flaw CVE-2026-127148 lets unauthenticated attackers run code on industrial controllers](https://thehackernews.com/2026/12/critical-codesys-flaw-lets-hackers-take.html)**
- **[DoorDash discloses user data theft by attackers using automated AI tools](https://www.bleepingcomputer.com/news/security/doordash-discloses-data-breach-caused-by-ai-powered-cyberattack/)**
- **[Lunex stealer hits European hospitality firms with new script-based delivery chain](https://thehackernews.com/2026/12/lunex-stealer-targets-european.html)**
- **[vBulletin remote code execution flaw now has a public exploit](https://thehackernews.com/2026/12/critical-vbulletin-flaw-gets-public.html)**
- **[Malicious npm packages stay installable for days, so install-time layers must hold](https://safedep.io/blog/npm-malware-window-databricks-5400-packages)**
  _Why now: Measured takedown latency across about 5,400 malicious npm packages supports cooldown and sandbox defenses (vendor post, data from Databricks). · trending · timely · high-relevance_
- **[WhatsApp and Telegram push older iPhone users to update amid iOS attacks](https://www.securityweek.com/telegram-whatsapp-urge-users-to-immediately-update-older-iphones/)**
- **[HPE patches maximum-severity hard-coded credential flaws in Networking Central On-Premises](https://thehackernews.com/2026/12/hpe-patches-two-100-rated-flaws-that.html)**
- **[ESET finds TZRat Android malware that streams victim screens through ADB](https://thehackernews.com/2026/12/new-tzrat-android-malware-silently.html)**
- **[GoDaddy uses OpenAI Daybreak to automate pentesting on every release](https://openai.com/business/customer-stories/godaddy)**
- **[AI agents used to steal 737,793 payment card numbers from payment platforms](https://www.theregister.com/security/2026/12/02/thieves-steal-thousands-of-payment-cards-and-their-cvvs-in-agentic-attack-on-payment-platforms/5314012)**
- **[Google patches 229 vulnerabilities in Chrome 158, including 21 critical ones](https://www.securityweek.com/chrome-158-update-patches-229-vulnerabilities/)**
- **[Rival Security emerges from stealth with $10 million for security AI agents](https://www.securityweek.com/rival-security-launches-with-10-million-and-a-pay-for-results-pricing-model/)**
- **[AI-assisted attacker planted PHP shells on three ISP servers in 13 minutes](https://thehackernews.com/2026/12/microsoft-details-ai-assisted-isp.html)**
- **[Django patches critical GeoDjango flaw Django4shell that enables RCE](https://thehackernews.com/2026/12/new-django4shell-vulnerability-enables.html)**
- **[Google fixed 85 Android flaws, three allowing code execution without user action](https://thehackernews.com/2026/12/google-fixes-android-video-decoder-and.html)**
- **[Attackers exploit WP Rocket WordPress plugin RCE six days after patch](https://www.securityweek.com/critical-wordpress-wp-rocket-vulnerability-exploited-days-after-patching/)**
- **[Unit 42 urges faster incident response as agentic attacks speed up](https://unit42.paloaltonetworks.com/incident-response-tipping-point/)**
- **[Cisco Talos proposes continuous independent testing of security products for AI attacks](https://blog.talosintelligence.com/the-times-they-are-a-changing-a-look-at-evolving-third-party-testing-in-the-agentic-ai-era/)**
- **[Trail of Bits says Anthropic's lattice algorithms do not break post-quantum cryptography](https://blog.trailofbits.com/2026/12/01/answering-your-questions-about-anthropics-lattice-cryptography-results/)**
- **[Imperva says its protections blocked AI pentesting tool Artex in testing](https://www.imperva.com/blog/stopping-ai-driven-penetration-testing-tools-at-the-edge-how-imperva-detects-and-blocks-tools-like-artex/)**
- **[Miessler asks whether sensitive companies should host their own GitHub and Slack](https://x.com/DanielMiessler/status/2127909797504901608)**
- **[Canada says an AI-assisted attack breached its export permit system](https://www.theregister.com/security/2026/12/01/canada-joins-uk-european-commission-fesses-up-to-being-pwned-by-ai-enabled-attackers/5313677)**
- **[Anthropic's unreleased Claude models found quantum attack on ML-KEM and ML-DSA math](https://thehackernews.com/2026/12/anthropics-ai-discovers-new-attack-on.html)**
- **[StepSecurity traces how stolen GitHub tokens can lead to production access](https://www.stepsecurity.io/blog/developer-github-cicd-cloud-attack-path)**
- **[Attackers exploit critical WP Rocket plugin flaw for unauthenticated RCE](https://thehackernews.com/2026/12/hackers-target-critical-wp-rocket-flaw.html)**
- **[Four trojanized 2FA and AI apps slipped onto Microsoft Store](https://www.bleepingcomputer.com/news/security/fake-2fa-and-ai-apps-on-microsoft-store-hide-backdoors/)**
- **[Specops says AI voice cloning weakens service desk caller verification](https://www.bleepingcomputer.com/news/security/why-the-service-desk-must-rethink-identity-verification/)**
- **[UK pensions department says AI tools enabled cyberattack on its systems](https://www.bleepingcomputer.com/news/security/uk-probes-suspected-ai-powered-cyberattack-on-pensions-department/)**
- **[Ghost Bits Unicode trick lets payloads slip past WAFs to Java backends](https://www.imperva.com/blog/ghost-bits-imperva-customers-protected-against-unicode-encoding-bypass-attacks/)**
- **[RabbitMQ management plugin OAuth2 proxy lets anonymous callers mint admin tokens](https://thehackernews.com/2026/11/critical-rabbitmq-oauth2-flaw-could.html)**
- **[React2Keys campaign used React2Shell to steal secrets from 400 organizations](https://www.bleepingcomputer.com/news/security/ai-powered-react2keys-campaign-steals-secrets-from-400-organizations/)**
- **[GitHub Copilot code review runs several independent reviewers and merges their findings](https://blog.github.com/ai-and-ml/github-copilot/more-agents-fewer-blind-spots-inside-github-copilot-code-review/)**
- **[Erlang/OTP TLS clients accept unauthenticated ECDHE handshakes under CVE-2026-124286](https://thehackernews.com/2026/11/critical-erlangotp-tls-flaw-could-let.html)**
- **[Wiz launches Cloud Guardrails to stop recurring cloud misconfigurations](https://www.wiz.io/blog/closing-the-cloud-security-loop-from-detection-to-prevention)**
- **[VulnCheck adds exploits for three RCEs in Johnson Controls, Magento and LiteLLM](https://x.com/Junior_Baines/status/2127509641999364517)**
- **[Drupal flaw exploited and 1Password breached in week's top security news](https://thehackernews.com/2026/11/weekly-recap-1password-breach-iphone.html)**
- **[RubyGems.org fixes critical flaw letting any publisher run code](https://thehackernews.com/2026/11/critical-rubygems-flaw-could-have-let.html)**
- **[Hackers exploit critical WP Rocket flaw to run PHP on WordPress sites](https://www.bleepingcomputer.com/news/security/hackers-exploit-critical-wordpress-wp-rocket-flaw-to-breach-sites/)**
- **[CISA adds an exploited Drupal core flaw to its known-exploited list](https://nvd.nist.gov/vuln/detail/CVE-2026-136716)**
  _Why now: Drupal core flaw now confirmed exploited (CISA KEV, covered by 5+ outlets); the concrete action is to patch and keep the installer unreachable, especially on never-finished installs. · newsworthy · widely-reported · cve · active-exploitation · timely_
- **[Unpatched Cacti zero-day gives guests remote code execution in four HTTP requests](https://thehackernews.com/2026/11/unpatched-cacti-zero-day-enables-rce-in.html)**
- **[Microsoft Store app acts as a backdoor that installs Vinci RAT](https://thehackernews.com/2026/11/microsoft-store-app-found-delivering.html)**
- **[Attackers trojanized official Q-Dir and DesktopOK installers to deliver a Python RAT](https://thehackernews.com/2026/11/hackers-trojanize-official-q-dir-and.html)**
- **[Attackers accessed ID documents in Colorado's myColorado app, affecting about 100,000](https://www.securityweek.com/100000-potentially-impacted-by-colorado-data-breach/)**
- **[North Korea-linked PolinRider has poisoned over 7,600 GitHub repositories](https://thehackernews.com/2026/11/north-korea-linked-polinrider-poisons.html)**
- **[1Password says a possibly compromised employee GitHub account exposed customer data](https://www.securityweek.com/1password-breach-exposes-customer-data-internal-source-code/)**
- **[Remus infostealer steals Gmail with a fake Google Sheets Chrome extension](https://www.bleepingcomputer.com/news/security/remus-malware-steals-gmail-messages-via-fake-google-sheets-extension/)**
- **[Microsoft says Chinese and North Korean state hackers use ARTEX](https://www.theregister.com/security/2026/11/26/microsoft-hackers-in-china-n-korea-using-artex-ai-tool-to-break-into-global-tech-systems/5312433)**
- **[SYS010 infostealer abuses browser management policies to force-install Gmail-stealing extensions](https://www.bleepingcomputer.com/news/security/sys010-malware-abuses-browser-management-to-spy-on-gmail-outlook/)**
- **[GreyNoise reports suspected AI-driven campaign against Check Point management servers](https://thehackernews.com/2026/11/hackers-compromise-24-check-point.html)**
  _Why now: Live campaign against Check Point management servers, with suspected AI-driven tooling; gives concrete hardening and monitoring steps for firewall management planes. · trending · newsworthy · timely · high-relevance_
- **[WordPress blocks six backdoored WP Connect plugins after suspected developer account compromise](https://thehackernews.com/2026/11/wordpress-blocks-six-backdoored-wp.html)**
  _Why now: Hijacked maintainer account pushed backdoored plugin releases that a registry release hold caught; shows why release holds and cooldowns matter and gives a concrete check list. · newsworthy · timely · widely-reported_
- **[Radware breach exposed customer log-export cloud keys via unauthenticated management API](https://www.bleepingcomputer.com/news/security/radware-discloses-breach-exposing-customer-cloud-access-keys/)**
  _Why now: Vendor breach that exposed customer log-export cloud keys, with customers already reporting AWS alerts; the action is to rotate the keys and review bucket access now. · newsworthy · widely-reported · timely · high-relevance_
- **[WatchTowr sees attackers probing two new GeoServer flaws that chain to RCE](https://www.securityweek.com/two-newly-disclosed-geoserver-vulnerabilities-under-attack/)**
- **[Eclypsium's InfraTrust report finds exploited appliance flaws mostly in bundled components](https://www.bleepingcomputer.com/news/security/infratrust-warns-of-exploited-supply-chain-flaws-in-network-appliances/)**
- **[CISA adds exploited Mitel MiCollab command injection flaw to its KEV catalog](https://nvd.nist.gov/vuln/detail/CVE-2026-133323)**
- **[CISA adds exploited Mitel MiCollab weak authentication flaw to KEV catalog](https://nvd.nist.gov/vuln/detail/CVE-2026-133311)**
- **[CISA adds exploited Vates Xen Orchestra input validation flaw to KEV catalog](https://nvd.nist.gov/vuln/detail/CVE-2026-133469)**
- **[Mitel MiCollab XML injection flaw is exploited in the wild](https://nvd.nist.gov/vuln/detail/CVE-2026-133303)**
- **[Hex.pm package registry servers were compromised through a decade-old RCE flaw](https://thehackernews.com/2026/11/hackers-exploited-cvss-100-hexpm-rce.html)**
- **[OpenAI and Cisco launch Shirudo, agent-written eBPF shields for unpatched Linux](https://thehackernews.com/2026/11/openai-and-cisco-unveil-ai-assisted.html)**
- **[Broadcom patches 23 VMware flaws, including critical vCenter and ESX bugs](https://www.securityweek.com/vmware-updates-patch-critical-esx-vcenter-vulnerabilities/)**
- **[WHMCS patches unauthenticated SQL injection exposing customer records and admin hashes](https://thehackernews.com/2026/11/whmcs-sql-injection-flaw-could-expose.html)**
- **[Elecbrakes Bluetooth trailer brake controllers allow unauthenticated forced braking](https://www.securityweek.com/elecbrakes-bluetooth-vulnerabilities-expose-trailers-to-forced-braking/)**
- **[Sponsored post argues runtime context cuts container vulnerability noise](https://www.bleepingcomputer.com/news/security/from-vulnerability-noise-to-resilience-rethinking-security-in-the-ai-era/)**
- **[AP source says attackers breached an unclassified CIA open-source intelligence system](https://www.securityweek.com/an-unclassified-cia-system-was-breached-in-a-cyberattack-ap-source-says/)**
- **[CISA adds exploited Optimizely Web Experimentation state control flaw to KEV catalog](https://nvd.nist.gov/vuln/detail/CVE-2026-132224)**
- **[nginx HTTP/2 flaw gets a public exploit for unauthenticated code execution](https://www.stepsecurity.io/blog/cve-2026-123007-nginx-http2-rce)**
- **[OpenAI and Cisco release Shirudo to block Linux exploits before patches](https://www.securityweek.com/openai-cisco-unveil-open-source-tool-to-shield-unpatched-linux-systems/)**
- **[Azure API Management flaw exposed secrets, tied to Norwegian energy firm incidents](https://www.securityweek.com/azure-flaw-exploited-to-target-secrets-at-norwegian-energy-firms/)**
- **[GL.iNet's GoodCloud flaw let attackers push malware to routers and KVMs](https://www.securityweek.com/gl-inet-routers-kvms-compromised-via-remote-management-service-flaw/)**
- **[Attackers exploit unauthenticated RCE flaw in abandoned Idunno.AntiCsrf ASP.NET library](https://thehackernews.com/2026/11/hackers-exploit-critical-aspnet-anti.html)**
- **[N-able discloses Mail Assure SSRF flaw CVE-2026-134624 found during breach investigation](https://thehackernews.com/2026/11/n-able-discloses-critical-mail-assure.html)**
- **[Attackers exploit critical Cisco Expressway flaw CVE-2026-76466 for root access](https://www.theregister.com/security/2026/11/23/critical-cisco-remote-code-execution-bug-under-attack/5311722)**
- **[Attackers exploit ScreenConnect flaw CVE-2026-84869 to hijack MSP technician PCs](https://thehackernews.com/2026/11/hackers-exploit-critical-screenconnect.html)**
- **[Weekly recap covers China-linked VMware vCenter zero-day and Java4Shell](https://thehackernews.com/2026/11/weekly-recap-vmware-0-day-java4shell.html)**
- **[binary-parser library flaw lets attackers inject JavaScript via parser definitions](https://thehackernews.com/2026/11/critical-binary-parser-flaw-enables.html)**
- **[pwn.ai shows Ghostscript sandbox escape giving RCE through ordinary file uploads](https://thehackernews.com/2026/11/researchers-demonstrate-ghostscript.html)**
- **[Rackspace Spot breach exposed customer Kubernetes secrets through leaked credentials](https://www.bleepingcomputer.com/news/security/rackspace-spot-breach-let-hackers-access-customer-kubernetes-secrets/)**
- **[BADBOX 3.0 botnet peaked at 40 billion daily ad requests](https://www.bleepingcomputer.com/news/security/badbox-30-botnet-returns-with-record-breaking-40-billion-daily-ad-requests/)**
- **[Bell Canada says an agentic threat actor stole enterprise customer data](https://www.bleepingcomputer.com/news/security/bell-canada-says-agentic-hacker-stole-enterprise-customer-data/)**
- **[VMware and KVM disclose critical vCenter bypass and guest-to-host memory flaws](https://www.theregister.com/security/2026/11/20/flaws-in-vmware-and-kvm-need-attention-if-you-have-time-while-fixing-java-php-and-everything-else/5311193)**
- **[SonicWall will not patch Gen 6 firewalls and urges immediate retirement](https://thehackernews.com/2026/11/sonicwall-warns-gen-6-firewalls-wont.html)**
- **[Attackers exploit critical Cisco Expressway flaw to breach a Russian organization](https://thehackernews.com/2026/11/hackers-exploit-critical-cisco.html)**
- **[Researcher publishes unpatched Windows FastUnlock lock-screen bypass needing physical access](https://thehackernews.com/2026/11/new-unpatched-windows-0-day-fastunlock.html)**
- **[ThreatFabric uncovers Bazuka, an Android trojan that hides theft behind fake screens](https://thehackernews.com/2026/11/bazuka-android-malware-uses-fake-screen.html)**
- **[NordPass says password spreadsheets give admins an incomplete view of company credentials](https://www.bleepingcomputer.com/news/security/still-tracking-company-passwords-in-spreadsheets-youre-flying-blind/)**
- **[F5 ships emergency hotfixes for five critical BIG-IP RCE flaws](https://www.bleepingcomputer.com/news/security/f5-releases-emergency-patches-for-critical-big-ip-rce-flaws/)**
- **[CISA adds Apache Axis 1.x unsafe reflection flaw to exploited vulnerabilities list](https://nvd.nist.gov/vuln/detail/CVE-2026-90436)**
  _Why now: CISA says an Apache Axis 1.x flaw is exploited and the project will not ship a fix, so owners must find and replace or patch the library themselves. · cve · active-exploitation · timely_
- **[CISA adds REDCap unauthenticated code execution flaw to exploited vulnerabilities list](https://nvd.nist.gov/vuln/detail/CVE-2026-90817)**
  _Why now: CISA added unauthenticated REDCap code execution to its exploited list with fixed builds on three release lines and a three-day federal deadline. · cve · active-exploitation · timely_
- **[F5 patches five critical NGINX flaws as public exploit code appears](https://www.securityweek.com/f5-patches-critical-nginx2root-flaws-as-poc-exploits-go-public/)**
- **[PHP releases fix 18 flaws, including critical remote code execution bugs](https://www.bleepingcomputer.com/news/security/php-security-updates-fix-18-flaws-including-critical-rce-bugs/)**
- **[Elastic details five AI attack frameworks seen in real intrusions](https://www.elastic.co/security-labs/threat-command/agentic-offensive-frameworks-detection-artex)**
- **[Phrack issue 73 ships 23 papers on exploitation, reversing and AI](https://phrack.org/issues/73/introduction_md)**
- **[PHP releases fixes for 17 flaws, seven of them critical](https://www.wiz.io/blog/phpaftershell-critical-php-rce-vulnerabilities-cve-2026-126714)**
- **[Drupal patches critical installer flaw allowing unauthenticated site takeover](https://thehackernews.com/2026/11/drupal-patches-critical-installer-flaw.html)**
- **[Broadcom patches critical vCenter authentication bypass and lists no workaround](https://thehackernews.com/2026/11/critical-vmware-vcenter-flaw-cvss-98.html)**
- **[Semperis says incident teams need backup channels after Microsoft 365 outage](https://www.semperis.com/blog/building-cyber-communication-resilience-before-the-storm/)**
- **[PHP patches seven critical remote code execution flaws](https://www.securityweek.com/php-patches-seven-critical-rce-vulnerabilities/)**
- **[Depthfirst researcher shows low-privilege accounts can run code on databases](https://thehackernews.com/2026/11/researcher-demonstrates-database-rce.html)**
- **[PHP fixes phpAfterShell session flaw that can lead to code execution](https://thehackernews.com/2026/11/phpaftershell-explained-how-hackers.html)**
- **[ASUS fixes a hard-coded key flaw in Control Center Express](https://www.bleepingcomputer.com/news/security/asus-warns-of-critical-hard-coded-key-flaw-in-control-center-express/)**
- **[Nvidia says it found no sign of breach after Gentlemen ransomware listing](https://www.securityweek.com/nvidia-responds-to-gentlemen-ransomware-claim/)**
- **[Malicious Microsoft agent-framework PyPI versions steal Azure and CI credentials](https://www.wiz.io/blog/malicious-version-of-microsofts-agent-framework-published-to-pypi)**
  _Why now: Live supply-chain incident in a widely used agent SDK: malicious PyPI releases 1.26.1 and 1.26.2 steal Azure and CI credentials, with concrete checks (pin versions, scan for unexpected .pth files). · newsworthy · active-exploitation · timely · high-relevance_
- **[Malicious WPPConnect npm and Docker releases steal secrets and WhatsApp sessions](https://www.stepsecurity.io/blog/wppconnect-compromised-malicious-releases-steal-secrets-and-whatsapp-sessions)**
  _Why now: Malicious npm and Docker releases from a trusted publisher steal secrets and WhatsApp sessions; trusted provenance did not mean reviewed, so release-age delays and publish approval gates apply. · newsworthy · active-exploitation · timely_
- **[NSA's classified network goes down after patching, with no sign of attack](https://www.cnn.com/2026/11/17/politics/highly-classified-national-security-communications-network-goes-down)**
  _Why now: Reported outage of a classified US national-security network after patching, with no sign of attack, amid attack speculation; the teachable point is to stage and canary emergency patches and keep tested fallbacks. · newsworthy · widely-reported · timely_
- **[Apache Roller unauthenticated deserialization flaw is under active exploitation](https://thehackernews.com/2026/11/critical-apache-roller-rce-flaw-under.html)**
- **[Researchers using AI find critical NGINX HTTP/2 code execution flaws](https://www.theregister.com/security/2026/11/18/ai-found-more-critical-bugs-in-another-widely-used-technology-running-225m-websites/5310887)**
- **[NebuSec claims two Telegram Android widget exploits bypass new security filter](https://thehackernews.com/2026/11/researchers-claim-two-rce-exploits-that.html)**
- **[Infinidat sponsored post pitches immutable snapshots for recovery after AI-driven attacks](https://www.theregister.com/security/2026/11/18/sponsored-ai-powered-cyber-threats-are-changing-the-rules-of-enterprise-recovery/5310515)**
- **[Microsoft's Python agent-framework on PyPI hijacked to steal developer credentials](https://www.theregister.com/security/2026/11/18/microsofts-official-python-agent-framework-hijacked-to-distribute-malware/5310858)**
- **[F5 warns six critical BIG-IP flaws can crash traffic handling](https://thehackernews.com/2026/11/f5-warns-6-critical-big-ip-flaws-can.html)**
- **[OpenAI says NATO and European cyber agencies use Daybreak to find and fix vulnerabilities](https://openai.com/index/strengthening-nato-allied-cyber-defences-ai)**
- **[Midnight Blue researcher finds six Danfoss refrigeration controller zero-days in under an hour](https://www.theregister.com/security/2026/11/17/not-rocket-surgery-claims-researcher-who-found-six-danfoss-fridge-controller-zero-days-in-under-an-hour/5310197)**
- **[Sponsored Hacker News webinar promo on GitHub Actions SHA pinning gaps](https://thehackernews.com/2026/11/hackers-found-way-around-github-sha.html)**
- **[Operation ShadowCloud uses GitDoor and GraphDoor backdoors with GitHub and SharePoint C2](https://thehackernews.com/2026/11/new-gitdoor-and-graphdoor-backdoors.html)**
- **[Trigram campaign impersonates about 50 AI and blockchain brands to infect developers](https://thehackernews.com/2026/11/trigram-campaign-impersonates-about-50.html)**
- **[Anthropic cuts its vulnerability disclosure window from 90 days to 30](https://www.anthropic.com/research/coordinated-vulnerability-disclosure-timelines)**
- **[Nine countries join a US pledge to secure AI supply chains](https://www.theregister.com/systems/2026/11/16/us-allies-deepen-deal-to-guard-ai-supply-chains-against-hostile-actors-cough-china-cough/5310094)**
- **[CodeRabbit partner post says AI agents make code flaws easier to exploit](https://www.theregister.com/security/2026/11/16/partner-content-has-ais-black-october-changed-the-way-you-secure-your-code/5309775)**
- **[Uber says compromised credentials at a provider exposed driver data](https://www.insurancejournal.com/news/national/2026/11/16/892717.htm)**
- **[Wired says low-skill attackers use AI tools to run ransomware](https://www.wired.com/story/beware-the-new-ai-fueled-ransomware-boom/)**
- **[Chainguard details wfx stealer that backdoors cloud roles and can forge checks](https://www.chainguard.dev/unchained/wfx-loot-stolen-github-tokens-pushed-a-ci-secret-stealer-into-60-000-repositories-november-2026)**
  _Why now: Live campaign across 60,000+ repositories; concrete detection steps (missing run numbers, AWS Principal * trust, Azure wfx-ci credentials) and the lesson that secret rotation alone leaves cloud backdoors. · active-exploitation · widely-reported · trending · high-relevance_
- **[StepSecurity finds fake-interview npm look-alikes stayed on npm for seven months](https://www.stepsecurity.io/blog/accurasofthire-fake-interview-developer-machines)**
  _Why now: Live DPRK fake-interview campaign whose loader runs at CSS build time, so install-script controls and short cooldowns miss it; gives an IOC hunt for developer laptops. · active-exploitation · timely · high-relevance_
- **[PostgreSQL fixes a 22-year-old type confusion bug that enables code execution](https://thehackernews.com/2026/11/postgresql-patches-52-flaws-including.html)**
- **[Attackers chain PHP2Shell and a Gaia root bug to plant TSGA backdoor](https://thehackernews.com/2026/11/hackers-exploit-php2shell-flaws-in.html)**
- **[XBOW and Onapsis help uncover 14 SAP NetWeaver vulnerabilities patched in November](https://xbow.com/blog/xbow-and-onapsis-collaborate-to-uncover-14-sap-vulnerabilities)**
- **[Check Point ships hotfixes for a zero-day exploited for root access](https://www.bleepingcomputer.com/news/security/check-point-patches-zero-day-that-lets-hackers-get-root-access/)**
- **[SafeDep tracks wfx stealer pushed into 8,093+ repos, likely via stolen tokens](https://safedep.io/blog/github-actions-wfx-credential-stealer)**
  _Why now: Live supply-chain campaign across 8,093+ repos that reverts its own commits and grabs cloud OIDC tokens; teaches what to audit in Actions logs and federated credentials now. · active-exploitation · widely-reported · timely · high-relevance_
- **[Datadog reproduces pre-auth MongoDB crash planted with two ping requests](https://securitylabs.datadoghq.com/articles/cve-2026-118383-mongodb-server-use-after-free/)**
  _Why now: CVSS 9.5 pre-auth MongoDB bug with fixed versions and concrete log-based detection; authentication does not block the setup. · cve · widely-reported · timely · high-relevance_
- **[Microsoft sees attackers keep Linux server access via GSocket relays after patching](https://www.microsoft.com/en-us/security/blog/2026/11/11/global-socket-how-threat-actors-weaponizing-gsocket-stealthy-c2/)**
  _Why now: Microsoft telemetry shows GSocket relays keep attackers on Linux servers after the entry bug is patched; actionable hunts and egress advice. · newsworthy · trending · high-relevance_
- **[IBM Aspera Faspex authorization bypass gives full admin, exploited in the wild](https://nvd.nist.gov/vuln/detail/CVE-2026-123218)**
  _Why now: Exploited file-transfer admin takeover with a three-day CISA deadline; the vector-vs-description contradiction is a useful triage lesson. · cve · active-exploitation · timely_
- **[ScreenConnect RMM+ extension flaw may have let attackers bypass MFA](https://www.theregister.com/security/2026/11/12/hackers-exploiting-screenconnect-plugin-flaw-to-spread-malware-across-hundreds-of-pcs/5309361)**
- **[Developer uses leaked eMudhra keys to intercept Samsung TV ad traffic](https://www.theregister.com/security/2026/11/12/software-samaritan-revamps-borked-indian-certs-to-block-smart-tv-ads/5309467)**
- **[Imperva Cloud WAF now takes certificates from Palo Alto's Venafi platform](https://www.imperva.com/blog/ssl-integration-center-palo-alto-networks-venafi/)**
- **[N-able investigates new N-central exploits that work against hotfixed on-premise servers](https://thehackernews.com/2026/11/new-n-central-exploits-work-against.html)**
- **[Researcher releases SignDrop Windows zero-day exploit granting SYSTEM privileges](https://www.bleepingcomputer.com/news/security/new-windows-signdrop-zero-day-gives-hackers-system-privileges/)**
- **[Red Hat Quay flaws (CVSS 9.8, 9.9) let attackers overwrite private images](https://thehackernews.com/2026/11/critical-red-hat-quay-flaw-lets.html)**
- **[React patches critical unauthenticated remote code execution (RCE) in Server Components](https://www.stepsecurity.io/blog/cve-2026-126187-react-flight-rce)**
- **[Action1 sponsored post urges customer-controlled signing for endpoint management actions](https://www.bleepingcomputer.com/news/security/your-endpoint-management-platform-could-be-your-biggest-security-risk/)**
- **[Citrix patches 12 NetScaler and Secure Access Client flaws, including authentication bypass](https://thehackernews.com/2026/11/citrix-patches-12-netscaler-and-secure.html)**
- **[Node.js fixes 16 flaws, including HTTP/2 crashes and memory leaks](https://thehackernews.com/2026/11/nodejs-fixes-16-flaws-including-http2.html)**
- **[PTC patches critical deserialization remote code execution (RCE) in Windchill and FlexPLM](https://thehackernews.com/2026/11/ptc-patches-critical-windchill-and.html)**
- **[Microsoft November 2026 Patch Tuesday fixes 1,095 flaws, one exploited](https://blog.talosintelligence.com/microsoft-patch-tuesday-for-november-2026/)**
- **[Microsoft FORGE Lab's AI kernel scans yield 59 Linux bug reports](https://www.microsoft.com/en-us/security/blog/2026/11/11/lessons-from-59-linux-kernel-bug-reports/)**
- **[StepSecurity compares its Secure Registry with GitHub's npm-only package firewall](https://www.stepsecurity.io/blog/github-package-firewall-vs-stepsecurity-secure-registry-protection-beyond-npm)**
- **[Baker Tilly notifies clients of data breach at unnamed third-party provider](https://www.bleepingcomputer.com/news/security/baker-tilly-notifies-clients-of-data-breach-at-third-party-provider/)**
- **[Zoom patches critical Workplace for Windows privilege-escalation flaw (CVSS 9.6)](https://thehackernews.com/2026/11/critical-zoom-workplace-flaw-could.html)**
- **[Compromised Qubole credentials let attackers raid over a dozen customer cloud accounts](https://www.securityweek.com/over-a-dozen-organizations-hit-in-qubole-supply-chain-attack/)**
- **[Attackers used AhsayCBS zero-days to plant a host-locked Python backdoor](https://thehackernews.com/2026/11/attackers-exploit-ahsaycbs-flaws-to.html)**
- **[Binance warns an iOS sandbox escape lets apps read other apps' secrets](https://www.bleepingcomputer.com/news/security/binance-warns-of-ios-flaw-that-could-leak-crypto-wallet-secrets/)**
- **[SAP fixes four maximum-severity unauthenticated takeover flaws](https://www.bleepingcomputer.com/news/security/sap-patches-four-maximum-severity-security-vulnerabilities/)**
- **[OpenAI customer story pitches Cogent's agents for autonomous vulnerability remediation](https://openai.com/index/cogent-security)**
- **[Google patches its eighth exploited Chrome zero-day of 2026](https://www.theregister.com/security/2026/11/10/chrome-zero-day-whack-a-mole-continues-as-2026-tally-hits-8/5308732)**
- **[N-able takes hosted N-central offline after researcher publishes 33 zero-day exploits](https://thehackernews.com/2026/11/n-able-takes-hosted-n-central-offline.html)**
- **[Grok Build vibe-coding agent exposes thousands of users' shared apps](https://arstechnica.com/security/2026/11/grok-build-coding-agent-leaks-oodles-of-confidential-info-some-belonging-to-spacexsi/)**
- **[Check Point links three China-nexus espionage clusters to one malware supplier, CopperDragon](https://research.checkpoint.com/2026/not-all-that-glitters-is-gold-tracking-copperdragons-sparrow-framework-around-the-globe/)**
- **[Attackers exploit Xen Orchestra authentication bypass to take over virtualization hosts](https://www.bleepingcomputer.com/news/security/critical-xen-orchestra-auth-bypass-flaw-exploited-to-hijack-vm-servers/)**
- **[Attackers used Ethersphere's own release pipeline to ship backdoored bee-js and Swarm Desktop](https://socket.dev/blog/bee-js-compromise)**
  _Why now: Live npm and desktop-updater compromise reported by Socket, StepSecurity and SafeDep; teaches that valid trusted-publishing provenance does not prove review, and gives concrete release-workflow gates. · newsworthy · widely-reported · active-compromise · timely · high-relevance_
- **[Google DeepMind's AI agents cut the cost of attacking 1024-bit RSA](https://www.securityweek.com/google-deepminds-ai-agents-make-1024-bit-rsa-keys-cheaper-to-attack/)**
- **[Bitter espionage group deploys new PapRAT backdoor against South Asian targets](https://thehackernews.com/2026/11/bitter-hackers-deploy-new-paprat.html)**
- **[CISA adds exploited SignalWire FreeSWITCH flaw to Known Exploited Vulnerabilities (KEV) catalog](https://nvd.nist.gov/vuln/detail/CVE-2026-116779)**
- **[Attackers try to exploit SSHole, an OpenSSH flaw allowing logins to passwordless accounts](https://thehackernews.com/2026/11/weekly-recap-sshole-exploited-apt-root.html)**
- **[D-Link DGS-3130 switches have unpatched discovery protocol zero-days](https://www.bleepingcomputer.com/news/security/d-link-warns-of-multiple-zero-days-in-dgs-3130-series-switches/)**
- **[OpenAI partners with Hacktron to test its third-party service connections](https://openai.com/index/partnering-with-hacktron)**
- **[Malicious Ruby gem strutil-core runs a credential-stealing worm at install](https://socket.dev/blog/shai-hulud-descendant-malicious-ruby-gem?utm_medium=feed)**
- **[Fake security tools on GitHub infect over 2,000 Windows systems with malware](https://www.bleepingcomputer.com/news/security/fake-security-tools-on-github-push-backdoors-and-infostealers/)**
- **[Microsoft's Paint remote code execution fix ships only through the Store](https://thehackernews.com/2026/11/microsoft-paint-rce-fix-now-available.html)**
- **[Check Point found ARTEX operators letting AI agents run cybercrime campaigns unattended](https://research.checkpoint.com/2026/hacking-on-autopilot-inside-artex-cybercrime-campaigns/)**
  _Why now: First look inside criminals' agent consoles (models, prompts, costs) shows autonomous fleets finding commodity web gaps at scale; it continues the ARTEX abuse story and gives concrete gaps to close. · trending · newsworthy · high-relevance_
- **[OpenSSH ships an emergency workaround for a critical musl-specific vulnerability](https://hachyderm.io/@damienmiller/117563026759098135)**
  _Why now: Critical OpenSSH bug on musl/no-PAM hosts (Alpine) with a fix released a day after discovery and a one-line mitigation (PasswordAuthentication=no) to apply now; the maintainer cites AI rediscovery as the reason for skipping a long embargo. · timely · newsworthy · high-relevance · actionable_
- **[OpenAI pipeline finds, exploits and patches hundreds of Linux kernel root bugs](https://openai.com/index/a-thousand-fewer-paths-to-root/)**
- **[Midnight Blizzard hit iOS and Android users through watering-hole exploit chains](https://www.securityweek.com/russia-linked-hackers-hit-ios-android-devices-with-exploit-chains-via-watering-holes/)**
- **[SonicWall says it will not fix two flaws in end-of-life GMS](https://www.securityweek.com/cisco-watchguard-release-patches-sonicwall-wont-fix-gms-flaws/)**
- **[Daniel Miessler lists three security priorities against AI-driven attacks](https://danielmiessler.com/blog/post-ai-security-floor)**
- **[Zyxel GS1900 switch attacks used a new zero-day, not the old bug](https://www.securityweek.com/zyxel-switch-hacks-blamed-on-patched-flaw-actually-exploited-a-zero-day/)**
- **[Attackers backdoor Linux servers through a trojanized Control Web Panel web server](https://www.bleepingcomputer.com/news/security/hackers-backdoor-linux-servers-using-trojanized-cwp-web-server/)**
- **[Chainguard adds a separate feed for security fixes that break compatibility](https://www.chainguard.dev/unchained/chainguard-endpoints-now-handle-breaking-changes)**
- **[Attackers raised freezer temperature limits at three French blood bank sites](https://www.securityweek.com/cyberattack-hits-french-blood-bank-site-but-no-blood-products-are-compromised/)**
- **[Apache OFBiz patches 46 flaws, including a pre-auth RCE](https://thehackernews.com/2026/11/threatsday-apache-ofbiz-rce-dreamhost.html)**
- **[Backdoored ARTEX Docker image gives root shell on 62 consoles](https://thehackernews.com/2026/11/backdoored-docker-image-for-artex-ai.html)**
- **[Check Point sponsored post lists five tests for exposure management platforms](https://thehackernews.com/2026/11/is-your-exposure-management-platform.html)**
- **[OpenAI pipeline built 948 working Linux root exploits in 30 hours](https://thehackernews.com/2026/11/openai-ai-pipeline-generates-948-linux.html)**
- **[Cisco ASA and FTD VPN crash bug is exploited, CISA gives three days](https://nvd.nist.gov/vuln/detail/CVE-2026-76418)**
  _Why now: Actively exploited unauthenticated VPN-edge DoS in CISA KEV with a three-day deadline; exposure is scoped by one config check (secondary authentication on a tunnel group). · cve · active-exploitation · timely_
- **[Exploited VMware ESX flaw lets attacker with admin rights act unlogged](https://nvd.nist.gov/vuln/detail/CVE-2026-41709)**
  _Why now: Exploited ESX logging gap in KEV; the transferable lesson is that clean hypervisor logs are not proof of no tampering, so keep an out-of-band log source. · cve · active-exploitation · high-relevance_
- **[Rails patches critical Active Storage flaw letting uploads write server files](https://thehackernews.com/2026/11/critical-rails-flaw-lets-attackers.html)**
- **[Hackers tampered with the NIKKE PC game launcher to spread malware](https://www.bleepingcomputer.com/news/security/nikke-pc-game-launcher-hacked-to-spread-remote-access-data-stealing-malware/)**
- **[US indicts two Canadians for hacking universities to mine cryptocurrency](https://www.bleepingcomputer.com/news/security/us-charges-two-canadians-accused-of-hacking-us-universities/)**
- **[China-aligned SlippyNunchucks hijacks Sogou Input Method updates to install DarkVigil](https://thehackernews.com/2026/11/china-aligned-hackers-hijack-sogou.html)**
- **[Google patches a critical Android flaw allowing zero-click remote code execution](https://thehackernews.com/2026/11/google-patches-critical-android-flaw.html)**
- **[Barracuda patches ESG auth bypass chaining to root command injection](https://www.bleepingcomputer.com/news/security/barracuda-warns-of-critical-flaws-allowing-root-access-to-devices/)**
- **[Wiz markets Green Agent as removing cross-team bottlenecks in cloud remediation](https://www.wiz.io/blog/green-agent-agentic-remediation)**
- **[Socket publishes guide to hardening GitHub Actions against outside attackers](https://socket.dev/blog/hardening-github-actions-against-outside-threats?utm_medium=feed)**
- **[mSecure asks users to reset passwords without explaining why](https://www.theregister.com/security/2026/11/03/password-manager-msecure-tells-users-to-change-passwords-wont-say-why/5307296)**
- **[Attackers exploit critical Node-RED missing-authentication flaw to drop bots and webshells](https://www.securityweek.com/critical-node-red-flaw-exploited-in-attacks/)**
- **[Attackers exploit maximum-severity Siemens IoT2050 flaw to plant command backdoors](https://thehackernews.com/2026/11/attackers-exploit-critical-siemens.html)**
- **[Attackers target unpatched CryptoPayment Gateway WordPress plugin flaw exposing wallet credentials](https://thehackernews.com/2026/11/attackers-target-unpatched.html)**
- **[cPGuard update channel hijacked to push backdoor to Linux servers](https://thehackernews.com/2026/11/cpguard-update-channel-hijacked-to.html)**
- **[Trail of Bits uses Codex to backport security fixes to stable Linux](https://blog.trailofbits.com/2026/11/02/backporting-security-fixes-at-scale-with-codex/)**
- **[Google disrupts 1.3 million-device Android botnet, blames TV box maker Videostrong](https://thehackernews.com/2026/11/google-disrupts-13-million-device.html)**
- **[Criminals exploit maximum-severity Node-RED flaw to deploy a Linux bot](https://www.theregister.com/security/2026/11/02/max-severity-bug-in-widely-used-ot-programming-tool-exploited-to-deliver-linux-malware/5307086)**
- **[uCreator Android spyware clones WeChat accounts and targets mobile wallet users](https://thehackernews.com/2026/11/weekly-recap-critical-cves-linux-ddos.html)**
- **[Microsoft dissects the SSH backdoor in a trojanized Claude Code extension](https://www.microsoft.com/en-us/security/blog/2026/10/30/inside-malicious-claude-code-branded-cursor-extension-persistent-ssh-backdoor/)**
  _Why now: The week's most widely covered developer-supply-chain incident (Wired, Ars, BleepingComputer, The Register, DoublePulsar), and Microsoft's write-up gives concrete artifacts to hunt and the fact that uninstalling the extension does not… · widely-reported · newsworthy · timely · high-relevance_
- **[Canonical LXD and MicroCloud accepted forged client certificate chains](https://thehackernews.com/2026/11/critical-lxd-and-microcloud-flaw-cvss.html)**
- **[Ivanti Connect Secure chain to root is exploited, CISA adds two CVEs](https://nvd.nist.gov/vuln/detail/CVE-2026-111357)**
  _Why now: Exploited-in-the-wild Ivanti Connect Secure root escalation with a three-day CISA deadline; the lesson is to patch and then hunt, since a device rooted before patching stays compromised. · cve · active-exploitation · newsworthy · timely_
- **[Trojanized Claude Code extension on Cursor Marketplace plants persistent SSH backdoor](https://phorion.io/blog/offical-claude-code-vsx-compromise/)**
  _Why now: A trojanized official AI coding-assistant extension, covered by six outlets, with concrete hunting steps (key fingerprint, persistence paths, an EDR rule) and the lesson that uninstalling does not remediate. · widely-reported · newsworthy · timely · high-relevance_
- **[Attackers exploit a Cisco ASA and FTD VPN bug to crash firewalls](https://nvd.nist.gov/vuln/detail/CVE-2026-76418)**
  _Why now: An exploited, unauthenticated ASA/FTD SSL VPN crash with a three-day CISA deadline; the actionable check is which tunnel groups use secondary authentication. · cve · active-exploitation · timely_
- **[A compromised DebugBear monitoring script drained Polymarket traders' accounts](https://www.securityweek.com/2-million-drained-from-polymarket-traders-in-new-supply-chain-attack/)**
- **[Blockchain analysts tie record Binance hot-wallet theft to North Korea's TraderTraitor](https://www.securityweek.com/6-billion-binance-hack-bears-hallmarks-of-north-koreas-tradertraitor/)**
- **[Attackers exploit a missing-authorization flaw in Drupal Commerce Core](https://thehackernews.com/2026/10/hackers-actively-exploit-highly.html)**
- **[Alpine Linux rebuilt GitLab after its upgrade missed a Ruby patch](https://alpinelinux.org/posts/GitLab-security-incident-CVE-2026-97229.html)**
  _Why now: First-hand incident on a CVSS 10.0 GitLab bug: the fix lived in a bundled Ruby patch that self-built installs miss, and missing egress logs forced a full rebuild. · newsworthy · cve · active-exploitation · timely · high-relevance_
- **[Exploited Linux kernel flaw lets IPsec decryption overwrite page-cache data](https://nvd.nist.gov/vuln/detail/CVE-2026-46300)**
  _Why now: CISA confirms in-the-wild exploitation of a Linux kernel page-cache bug disclosed in May; patch and reboot kernels, IPsec hosts first. · cve · active-exploitation · timely_
- **[Exploited Adobe Commerce and Magento upload flaw can lead to code execution](https://nvd.nist.gov/vuln/detail/CVE-2026-48356)**
  _Why now: CISA-listed exploited upload flaw spanning every Commerce and Magento Open Source line from 2.4.4 to 2.4.9; storefronts should patch and check upload directories. · cve · active-exploitation · timely_
- **[Wiz lists the fingerprints that mark an intrusion as agent-driven](https://www.wiz.io/blog/the-rise-of-agentic-attacks)**
- **[GitHub previews a package firewall that blocks risky npm installs](https://thehackernews.com/2026/10/github-launches-npm-firewall-to-block.html)**
- **[KeyDrift malware steals Cisco SD-WAN encryption keys from hacked controllers](https://thehackernews.com/2026/10/hackers-exploited-cisco-sd-wan-flaw-to.html)**
- **[Oracle PeopleSoft zero-day used by ShinyHunters was three chained flaws](https://thehackernews.com/2026/10/shinyhunters-exploited-oracle.html)**
  _Why now: ShinyHunters has exploited this PeopleSoft chain since May. It teaches two things that transfer: a default loopback allowlist turns server-side request forgery into unauthenticated RCE, and path-matching WAF rules fall to a single… · active-exploitation · cve · newsworthy · high-relevance_
- **[InfraTrust report says network appliances wait on vendors for PHP2Shell fixes](https://www.bleepingcomputer.com/news/security/infratrust-report-warns-of-exploited-flaws-in-critical-network-infrastructure/)**
  _Why now: PHP2Shell is the theme of the week. This adds a lesson that changes what defenders do: appliances with PHP compiled into their firmware cannot be patched by customers, so pull their management interfaces off the internet now. · trending · active-exploitation · timely_
- **[Skimmers hijacked Convertr's self-hosted analytics script to steal checkout card data](https://www.bleepingcomputer.com/news/security/hackers-hijack-convertr-analytics-script-to-steal-payment-card-data/)**
  _Why now: A live Magecart incident in which one self-hosted analytics script skimmed every merchant's checkout. The lesson is concrete: treat every script loaded on checkout pages, analytics included, as payment-critical and check its integrity. · newsworthy · timely · high-relevance_
- **[Adobe patches eight critical flaws in Campaign Classic](https://thehackernews.com/2026/10/adobe-fixes-8-critical-campaign-classic.html)**
- **[Authlib accepts a JSON web signature with no signatures as verified](https://github.com/advisories/GHSA-6v38-4h7w-rj9h)**
  _Why now: Critical authentication bypass in a widely used Python library; the fail-open empty-loop pattern is a test every verifier should have. · cve · timely · high-relevance_
- **[Wiz: Gheist used stolen GitHub tokens to dump secrets through Actions logs](https://www.darkreading.com/cyberattacks-data-breaches/gheist-stolen-github-tokens-cloud-secrets)**
  _Why now: Active campaign hitting private enterprise repos past GitHub's public-repo safeguard, with concrete hunt indicators and a token-lifetime fix. · active-exploitation · newsworthy · timely · high-relevance_
- **[Check Point: fake ChatGPT and Claude apps sideload malware via signed installers](https://research.checkpoint.com/2026/tricks-from-the-past-deployed-via-signed-chatgpt-and-claude-binaries/)**
  _Why now: Live campaign using fake ChatGPT and Claude desktop apps and signed vendor installers, with endpoint artifacts defenders can hunt. · active-exploitation · trending · timely_
- **[Anthropic's unreleased model built five attack chains against major software](https://www.anthropic.com/research/discovering-vulnerabilities-with-claude)**
- **[EDK2 network boot flaw lets attackers run code before Secure Boot](https://arstechnica.com/security/2026/10/code-execution-flaw-in-uefi-firmware-threatens-most-servers-on-planet-earth/)**
- **[Apple patches 286 flaws and backports exploited CoreGraphics fix to iOS 18](https://www.securityweek.com/ios-macos-27-2-patch-286-bugs-fix-for-exploited-flaw-backported-to-ios-18/)**
- **[Check Point uses OpenAI Daybreak to turn vulnerability research into signatures](https://openai.com/index/check-point-daybreak)**
- **[New unpatched PHP RCE (CVE-2026-115560) is separate from PHP2Shell](https://www.bleepingcomputer.com/news/security/php-shares-mitigation-for-new-and-unpatched-rce-vulnerability/)**
  _Why now: A third, still-unpatched PHP RCE (CVE-2026-115560) during the PHP2Shell week, with a one-line config mitigation every PHP operator can apply today. · newsworthy · cve · timely · high-relevance_
- **[PHP says Chainguard broke the PHP2Shell embargo with patched images](https://www.theregister.com/security/2026/10/22/php-blames-supply-chain-security-biz-chainguard-for-putting-huge-chunks-of-the-web-at-risk/5304611)**
  _Why now: The PHP2Shell embargo dispute shows how disclosure now breaks down (rumors, PoC video, early distributor binaries, AI rediscovery from a hint); a transferable lesson for patch planning. · trending · widely-reported · timely_
- **[Trail of Bits: only Go and vcpkg verified every downloaded package](https://blog.trailofbits.com/2026/10/14/package-managers-have-an-integrity-problem/)**
  _Why now: First cross-ecosystem test of package managers against a malicious registry; tells teams exactly which strict lockfile flags to turn on. · timely · high-relevance_
- **[Unit 42: CL-UNK-1211 hit government Linux servers with LLM-written payloads](https://unit42.paloaltonetworks.com/ai-campaign-targets-linux-infrastructure/)**
  _Why now: Live espionage campaign with LLM-written payloads and concrete Linux hunting leads (auto_prepend_file persistence, sudo-alias stealer). · newsworthy · trending · high-relevance_
- **[CISA KEV: exploited Fortinet CVE-2025-61624 lets read-write admins write or delete files](https://nvd.nist.gov/vuln/detail/CVE-2025-61624)**
  _Why now: Exploited in the wild per CISA KEV with a three-day deadline; Fortinet appliances are widely deployed and need patching now. · cve · active-exploitation · timely_
- **[tensorlake@0.5.144 npm worm spread from a hijacked admin account](https://safedep.io/tensorlake-npm-compromise-mini-shai-hulud)**
  _Why now: Live npm worm (two independent write-ups, SafeDep and StepSecurity) that published through the project's own trusted-publishing workflow and arms a home-directory wiper on token revocation: a concrete lesson that valid provenance doesn't… · newsworthy · widely-reported · active-exploitation · timely · high-relevance_
- **[Citrix NetScaler CVE-2026-88771 is a pre-auth command injection zero-day in default configuration](https://labs.watchtowr.com/oh-look-the-foot-gun-went-off-again-citrix-netscaler-preauth-command-injection-cve-2026-88771/)**
  _Why now: Pre-auth root command injection in NetScaler ADC/Gateway exploited as a zero-day in default configuration; concrete fixed builds, a sibling bug the upgrade alone doesn't fix, and log-hunting guidance. · cve · active-exploitation · timely · high-relevance_
- **[Google PageBreak finds 500+ XSS bugs with near-zero false positives](https://blog.google/security/agentic-hacks-real-proofs-inside-googles-pagebreak-project)**
  _Why now: Google's production-scale numbers for AI web testing gated by non-AI exploit validators (500+ XSS, near-zero false positives, only 2 on its high-assurance frameworks) teach how to make agent-found bugs trustworthy. · trending · newsworthy · timely_
- **[F5 BIG-IP APM pre-auth heap overflow RCE (CVE-2026-94127) is exploited](https://labs.watchtowr.com/is-this-a-joke-in-the-auth-header-f5-big-ip-unauth-heap-overflow-to-rce-cve-2026-94127/)**
  _Why now: Pre-auth RCE in an internet-facing BIG-IP edge appliance, exploited in the wild; teaches emergency patching and minimal exposure for auth-path parsing on edge devices. · cve · active-exploitation · timely · high-relevance_
- **[JFrog Artifactory auth bypass chain exploited in the wild leaves persistent backdoors](https://www.wiz.io/blog/artifactory-under-attack-in-the-wild-exploitation-of-cve-2026-42016-cve-2026-4201)**
  _Why now: In-the-wild exploitation of a JFrog Artifactory auth-bypass chain leaving Groovy plugin backdoors; teaches what to hunt for on a core build-infrastructure system. · cve · active-exploitation · newsworthy_
- **[With ChatGPT, ITRES rebuilt two BruCON techniques whose source was never released](https://labs.itresit.es/2026/10/15/copycats-at-machine-speed-reproducing-frontier-windows-kernel-exploitation-research/)**
  _Why now: tl;dr sec-featured case of an LLM-assisted researcher rebuilding Windows kernel techniques from slides and a binary in about 24 hours; it changes how to weigh partial disclosure. · trending · newsworthy_
- **[OVHcloud CLI GitHub releases carried attacker binaries for 94 minutes, delivering GlassWorm](https://www.stepsecurity.io/blog/ovhcloud-cli-github-release-swap-glassworm)**
  _Why now: Live supply-chain incident: OVHcloud CLI release binaries swapped for 94 minutes to deliver GlassWorm; teaches release-asset verification and how to triage installs. · newsworthy · widely-reported · timely_
- **[Collabora CODE Server for Nextcloud command injection exploited in the wild (CVE-2026-110447)](https://nvd.nist.gov/vuln/detail/CVE-2026-110447)**
  _Why now: CISA KEV with a three-day deadline: exploited command injection in Nextcloud's built-in Collabora CODE server; the fix and the restart-window condition are concrete. · active-exploitation · cve · timely_
- **[Wiz turned PHP memory bugs into unauthenticated RCE on WordPress using AI](https://www.wiz.io/blog/php2shell-php-rce)**
  _Why now: Core PHP RCE chain built with frontier AI; patched October 21 with broad vendor mitigations. · newsworthy · timely · week-of-2026-10-13_
- **[Microsoft says Storm-0940 used the ARTEX pentest framework against 2,250+ tenants](https://www.microsoft.com/en-us/security/blog/2026/10/21/storm-0940-uses-artex-agentic-ai-connectwise-supply-chain-compromise/)**
  _Why now: Microsoft attributes machine-speed ConnectWise supply-chain follow-on attacks to an agentic pentest framework. · newsworthy · timely · week-of-2026-10-13_
- **[Unit 42: ransomware groups try PAN-OS CVE-2026-0257 to bypass GlobalProtect MFA](https://unit42.paloaltonetworks.com/active-exploitation-of-pan-os-cve-2026-0257/)**
  _Why now: Ransomware groups attempting a PAN-OS MFA bypass and pivoting to the hypervisor layer. · newsworthy · timely · week-of-2026-10-13_
- **[SOCRadar: INC and The Gentlemen ransomware affiliates ran intrusions through AI agents](https://socradar.io/blog/inc-gentlemen-ransomware-ai-infrastructure/)**
  _Why now: Exposed ransomware-affiliate servers show AI-agent-run intrusions against edge devices. · newsworthy · timely · week-of-2026-10-13_
- **[CrowdStrike: four newly seen actors ran agentic Claude Code intrusions](https://www.crowdstrike.com/en-us/blog/crowdstrike-uncovers-new-agentic-ai-campaigns/)**
  _Why now: Four exposed agentic Claude Code intrusion harnesses documented by CrowdStrike. · newsworthy · timely · week-of-2026-10-13_
- **[NorForge found exposed Cairn AI-pentest panels used by criminals and red teams](https://norforge.com/blog/inside_cairn)**
  _Why now: Exposed Cairn AI-pentest panels reveal attacker workflow and risk to legitimate red-team clients. · newsworthy · timely · week-of-2026-10-13_
- **[Wiz CIRT describes what an AI-driven cloud intrusion looks like](https://www.wiz.io/blog/anatomy-of-ai-driven-cloud-attacks)**
  _Why now: Field guide to observable traits of AI-driven cloud intrusions from real investigations. · newsworthy · timely · week-of-2026-10-13_
- **[Google: eight eMudhra CA keys had weak entropy and Chrome blocked them](https://blog.google/security/protecting-chrome-and-android-users-from-compromised-emudhra-intermediate-ca-certificates/)**
  _Why now: Weak-entropy CA keys blocked by Chrome within hours; root removal scheduled. · newsworthy · timely · week-of-2026-10-13_
- **[Two KSMBD RCE flaws hit public kernel lists with no patch](https://thehackernews.com/2026/10/two-cvss-90-linux-ksmbd-rce-flaws.html)**
  _Why now: Unpatched AI-found kernel RCEs reached public lists; process change worth knowing. · newsworthy · timely · week-of-2026-10-13_
- **[ANY.RUN ties 1,258 sandbox analyses to fake Claude, ChatGPT and Copilot](https://any.run/cybersecurity-blog/fake-ai-tools-us-companies/)**
  _Why now: Fake Claude and ChatGPT lures targeting developers, with detection angles. · newsworthy · timely · week-of-2026-10-13_
- **[GitLab patches CVE-2026-110264, a CVSS 10.0 unauthenticated RCE in the regex compiler](https://docs.gitlab.com/releases/patches/patch-release-gitlab-19-5-1-released/)**
  _Why now: Maximum-severity unauthenticated GitLab RCE across 12 years of releases; patch released. · newsworthy · timely · week-of-2026-10-13_
- **[Horizon3 shows FortiSIEM CVE-2026-106173 unauthenticated gRPC path traversal leads to RCE](https://horizon3.ai/attack-research/cve-2026-106173-deep-dive-fortisiem-grpc-path-traversal-file-write-rce/)**
  _Why now: Technical write-up of an unauthenticated FortiSIEM file-write RCE. · newsworthy · timely · week-of-2026-10-13_
- **[Arista VeloCloud Orchestrator SQL injection (CVE-2026-114625) is exploited in the wild](https://www.arista.com/en/support/advisories-notices/security-advisory/24838-security-advisory-0199)**
  _Why now: Vendor-confirmed active exploitation of an SD-WAN orchestrator flaw. · newsworthy · timely · week-of-2026-10-13_
- **[Pillow EPS handling lets attacker-controlled filenames inject Ghostscript arguments (GHSA-w889-685w-c8fh)](https://github.com/python-pillow/Pillow/security/advisories/GHSA-w889-685w-c8fh)**
  _Why now: Argument injection in a ubiquitous Python imaging library bypasses -dSAFER. · newsworthy · timely · week-of-2026-10-13_
- **[Imperva shows a Node.js Brotli decoder bug (CVE-2026-111497) runs attacker code](https://www.imperva.com/blog/node2shell-from-brotli-data-to-remote-code-execution/)**
  _Why now: Node2Shell: Brotli decoder RCE in Node.js, validated against official builds and Express body parsing. · newsworthy · timely · week-of-2026-10-13_
- **[Railway says encrypted environment variables may have been accessed](https://blog.railway.com/p/security-disclosure-wednesday-october-21st)**
  _Why now: Hosting platform secrets exposure tied to attacks on AI inference providers; rotate keys. · newsworthy · timely · week-of-2026-10-13_
- **[HPE bulletin HPESBNW05162 lists CVSS 10.0 unauthenticated RCE flaws in ArubaOS](https://support.hpe.com/hpesc/public/docDisplay?docId=hpesbnw05162en_us&docLocale=en_US)**
  _Why now: Batch of CVSS 10.0 unauthenticated flaws in ArubaOS. · newsworthy · timely · week-of-2026-10-13_
- **[BeyondTrust Remote Support flaw lets a remote attacker perform file operations](https://www.beyondtrust.com/trust-center/security-advisories/bt26-05)**
  _Why now: Critical Remote Support advisory; self-hosted customers must patch manually. · newsworthy · timely · week-of-2026-10-13_
- **[Sentry's tunnelRoute skipped middleware for the whole tunnel path, not just rewrites](https://github.com/advisories/GHSA-mchm-gjx6-7h55)**
  _Why now: Critical GHSA in a ubiquitous Next.js SDK with a transferable lesson: middleware exemptions are authz bypasses wherever middleware is the only authorization check. · cve · newsworthy · high-relevance · timely_
- **[CISA KEV: Plex Media Server CVE-2026-96654 is exploited in the wild](https://nvd.nist.gov/vuln/detail/CVE-2026-96654)**
  _Why now: Exploited-in-the-wild Plex chain added to CISA KEV with a due date of today and a public plex2shell write-up; patch now. · active-exploitation · cve · timely_
- **[ESET: UAC-0099 used MythicRatatoskr with C2 inside Yggdrasil before Sandworm struck](https://thehackernews.com/2026/10/russian-linked-hackers-used-new-mesh.html)**
- **[Atlassian October 2026 bulletin lists 75 unique third-party CVEs](https://www.securityweek.com/atlassian-patches-75-third-party-flaws-in-data-center-and-server-products/)**
- **[Pillow DoS: a 5.6 KB MIC file hangs n_frames](https://github.com/advisories/GHSA-22hg-r758-rrw9)**
  _Why now: Fresh HIGH advisory in Pillow, which nearly every Python upload path uses; the fix pattern (formats allowlist, drop olefile, wall-clock timeouts) applies today. · cve · timely · high-relevance_
- **[Claude wrote machine-checked no-crash proofs for 239 OSS-Fuzz entry points](https://www.anthropic.com/research/formal-verification)**
- **[Wired: AWS logged PHP2Shell exploitation attempts days before the patch](https://www.wired.com/story/hackers-exploited-the-php-vulnerabilities-days-before-they-were-patched/)**
- **[Cloudflare pairs Daybreak findings with live traffic to draft WAF rules](https://openai.com/index/cloudflare-cyber)**
- **[Claude found 493 attack-surface issues across 25 open-source projects](https://www.anthropic.com/research/attack-surface-reduction)**
- **[GitHub Security Lab found 24 Android vulnerabilities with its AI agent](https://github.blog/security/how-we-found-24-android-vulnerabilities-using-our-open-source-ai-security-agent/)**
  _Why now: 24 real, disclosed Android vulnerabilities (OsmAnd location tracking, a WebView account-takeover chain) found with an open-source agent you can run today, plus candid lessons on LLM severity misjudgment and false positives. · newsworthy · trending · timely · high-relevance_
- **[OpenAI says Sophos MDR agents cut average case time to ~89 seconds](https://openai.com/index/sophos)**
- **[Imperva publishes a DDoS readiness checklist covering BGP and GRE tunnel health](https://www.imperva.com/blog/ddos-readiness-is-your-ddos-protection-actually-on/)**
- **[Valid SQL crashes SQLGlot and SQLFluff with huge memory amplification](https://www.imperva.com/blog/the-hidden-dos-vector-in-sql-parsers/)**
- **[GitHub Security Lab's Fuzzing Taskflow has an LLM agent write AFL++ harnesses](https://github.blog/security/application-security/ai-powered-fuzzing-with-the-github-security-lab-taskflow-agent/)**
- **[A Lean 4 string-slice mismatch let native_decide 'prove' Fermat's Last Theorem](https://blog.trailofbits.com/2026/09/09/a-proof-of-fermats-last-theorem-that-fits-the-margin/)**
- **[Trail of Bits runs an independent auditor for Signal's Key Transparency system](https://blog.trailofbits.com/2026/08/11/how-trail-of-bits-helps-verify-the-integrity-of-your-signal-chats/)**
- **[Sanitized webmail CSS steals tokens and keylogs Outlook](https://portswigger.net/research/css-the-bomb-inside-your-inbox)**
- **[38.9% of agent-generated PRs carry a security smell](https://arxiv.org/abs/2607.12428)**
  _Why now: Large-scale, widely-discussed finding on coding-agent risk with a concrete gate: automated secret + dependency-integrity scanning on agent PRs, because human review misses 81%. · trending · high-relevance · teachable_

| Domain | Findings |
| --- | --- |
| AI in the SDLC | 2 |
| Application Security | 2 |
| Software Supply Chain | 2 |
| Detection, Response & Threat Intel | 2 |
| Vulnerability Research & Red Teaming | 1 |
| Mobile & Device Security | 1 |

## AI in the SDLC

- **[Study finds no detectable gain from expert personas in AI code review](ai-code/2026-12-study-finds-no-detectable-gain-from-expert-personas-in-ai-co.md)** · composite **61.04** · Dec 19, 2026  
  Score an AI reviewer on whether it names the real flaw, because prompts that raise more alerts raise false alarms too.  
  _[arXiv](https://arxiv.org/abs/2612.31867)_
- **[PatchlessBench tests whether coding agents can spot silent high-severity fixes in commits](ai-code/2026-12-patchlessbench-tests-whether-coding-agents-can-spot-silent-h.md)** · composite **50.82** · Dec 8, 2026  
  Treat the window between a public fix commit and its advisory as exposed, and do not assume current coding agents close it.  
  _[Hugging Face Daily Papers](https://arxiv.org/abs/2612.13924)_

## Application Security

- **[PortSwigger finds Chrome 157 race that bypasses HTTPS-First upgrades and warning](appsec/2026-12-portswigger-finds-chrome-157-race-that-bypasses-https-first.md)** · composite **60.35** · Dec 8, 2026  
  Browser downgrade protections can be raced; defenders should not treat HTTPS-First as a hard guarantee against HTTP-only origins.  
  _[PortSwigger Research](https://portswigger.net/research/racing-past-https-first)_
- **[BLA open-source tool hardens shipped code against AI reverse-engineering agents](appsec/2026-12-bla-open-source-tool-hardens-shipped-code-against-ai-reverse.md)** · composite **56.75** · Dec 10, 2026  
  Hardening against AI reverse-engineering agents raises effort a few times over at best; keep real secrets off the client.  
  _[tl;dr sec (curator link)](https://github.com/qybaihe/bla)_

## Software Supply Chain

- **[Attacker pushed to bex-co/bex main and dumped CI secrets into public logs](supply-chain/2026-12-attacker-pushed-to-bex-co-bex-main-and-dumped-ci-secrets-int.md)** · composite **59.2** · Dec 15, 2026 · 🔗 +2 sources  
  Treat public CI logs as an egress channel: the log filter, the workflow scripts and the push path all need the same review as the secrets themselves.  
  _[StepSecurity](https://www.stepsecurity.io/blog/bex-co-bex-compromise)_
- **[A PyPI wallet-stealer operator rewrote fake MCP servers using scanner data](supply-chain/2026-12-a-pypi-wallet-stealer-operator-rewrote-fake-mcp-servers-usin.md)** · composite **52.4** · Dec 31, 2026  
  Assume malware authors watch what your scanners send back; detonate with a clock advanced past delays, and make decoys look like real files.  
  _[SafeDep](https://safedep.io/blog/pypi-wallet-mcp-stealer-four-waves)_

## Detection, Response & Threat Intel

- **[Microsoft details ClickFix campaign that turns OpenCode agent into data stealer](detection-response/2026-12-microsoft-details-clickfix-campaign-that-turns-opencode-agen.md)** · composite **54.26** · Dec 8, 2026 · 🔗 +3 sources  
  Treat any coding agent that appears outside your approved install path as potential attacker tooling, and hunt for it like other remote-execution software.  
  _[Microsoft Security Blog](https://www.microsoft.com/en-us/security/blog/2026/12/08/clickfix-campaign-targets-crypto-users-with-ai-coding-agent/)_
- **[CrowdStrike links three Apereo CAS intrusions to one LLM-guided operator](detection-response/undated-crowdstrike-links-three-apereo-cas-intrusions-to-one-llm-gui.md)** · composite **51.0** · Dec 7, 2026 · 🔗 +1 sources  
  Treat internet-facing SSO servers as top-tier targets and rely on behavior detection, since an agent writing bespoke tooling per host defeats signature and IOC matching.  
  _[Hacking Incidents (AI-used attacks ledger)](https://www.crowdstrike.com/en-us/blog/crowdstrike-observed-llm-assisted-campaign-against-apereo-cas/)_

## Vulnerability Research & Red Teaming

- **[Anthropic finds plain agentic code review beats fuzzing at logic bugs](offensive/2026-12-anthropic-finds-plain-agentic-code-review-beats-fuzzing-at-l.md)** · composite **56.42** · Dec 2, 2026  
  Before buying specialized tooling, point a coding agent at your own code and ask it to hunt logic bugs.  
  _[Anthropic Research](https://www.anthropic.com/research/finding-logic-bugs)_

## Mobile & Device Security

- **[Researcher publishes unpatched iOS sandbox escape after months without an Apple fix](mobile/undated-researcher-publishes-unpatched-ios-sandbox-escape-after-mont.md)** · composite **49.5** · Dec 15, 2026 · 🔗 +1 sources  
  Treat the iOS sandbox as bypassable until Apple ships a fix, and audit your own service methods so every exported entry point applies the same access check.  
  _[@edent via Hacker News](https://github.com/lostfnm/hotd0g)_

---

[← Home](../README.md) · [Standing claims](../claims/product-security.md) · [Newsletter](../NEWSLETTER.md) · [Trends](../TRENDS.md) · [Review queue](../REVIEW.md)
