# START HERE — UBERNIE PRODUCT & OPERATING CHARTER

**Status:** Initial operating charter; implementation and production claims must be verified.
**Product owner:** Ubernie
**Primary market:** South Africa, with expansion only through deliberate product decisions.
**Canonical repository:** `HloniHypnotiseMe/ubernie`

This file is the starting point for every Ubernie audit, design, implementation, deployment and release. Read it before changing code, infrastructure, data, integrations or commercial behaviour.

---

## 1. Mission and product boundary

Ubernie is an independent South African business discovery, directory, marketplace and business-commerce platform. Its purpose is to help customers find and transact with businesses, and help businesses become discoverable, acquire customers and operate digitally.

Ubernie is its own product and business. It owns its product direction, repository, brand, customer relationships, commercial model, data, deployment decisions and operational accountability.

### Independence is non-negotiable

- Ubernie must remain deployable and operable without C6 Group being online.
- Ubernie owns and controls its production runtime, database, backups, domain configuration, credentials, customer records and operational logs.
- C6 Group is a capability source and optional supplier—not Ubernie's parent runtime, mandatory control plane or hidden dependency.
- Every external or C6-sourced capability must have a documented interface, owner, data contract, permission boundary, cost model, failure behaviour and replacement path.
- Ubernie must be able to disable or replace a C6 integration without losing its core directory, customer data or ability to serve customers.
- Do not transfer Ubernie secrets, customer data or production access into another repository or service by default.
- Shared code must have clear provenance and licence compatibility. Copy only the smallest useful capability; do not import an entire platform merely because it exists.
- No cross-repository filesystem paths, shared databases, implicit credentials or undocumented runtime calls.

**Independence does not prohibit reuse.** Reuse is allowed when it reduces cost or delivery time without surrendering ownership, security, portability or operational control.

## 2. Relationship with C6 Group

C6 Group repositories may supply reusable code, agents, skills, workflows, APIs, infrastructure patterns or specialist services. Each candidate must be assessed and classified:

- **REUSE** — can be adopted as-is with verified compatibility and acceptable licence/security.
- **ADAPT** — useful capability requiring a bounded change or adapter.
- **NEW** — no suitable existing capability; create the smallest sufficient implementation.
- **DUPLICATE** — capability already exists in Ubernie or another authoritative component.
- **OUT-OF-SCOPE** — not required for the current product outcome.
- **RESEARCH** — promising but not sufficiently verified.

For every adopted capability record its source repository and path, version/commit, licence, dependencies, data exchanged, permissions, operational owner, replacement plan and verification evidence.

C6 services must be optional integrations unless the product owner explicitly approves a business-critical external dependency with documented continuity and exit arrangements. RemotePay may be used as a payment provider through a documented integration; payment truth must never be inferred from a browser redirect or client-side claim.

## 3. Product operating model

Build Ubernie as a business that uses software and automation—not as a collection of decorative AI agents.

For each product capability define:

`CUSTOMER OUTCOME -> BUSINESS FUNCTION -> CAPABILITY -> WORKFLOW / SERVICE -> PROVIDER -> EVIDENCE -> MEASURABLE WIN`

Every agent or automated worker must have a real job, trigger, inputs, outputs, permitted actions, approval boundary, handoff, failure path and measurable success criteria. Do not create an agent where a deterministic function, existing service or documented procedure is sufficient.

Map the full customer journey, including discovery, registration, business verification, listing publication, search, enquiries/leads, marketplace transactions, payments, fulfilment, support, refunds/disputes and retention where those journeys are in scope.

## 4. Execution protocol — mandatory sequence

### Phase 0 — Protect and establish truth

1. Read this file and the relevant product/security/deployment documentation.
2. Identify the actual production source, deployed commit, runtime, database, domain routing, secrets location and backup/restore path.
3. Reconcile repository state with the live system. Do not assume the default branch is what production runs.
4. Capture a read-only baseline: health checks, key customer journeys, service status, database integrity, logs, tests and current known incidents.
5. Record evidence and unknowns. Never convert UNKNOWN, SKIPPED or HUMAN into PASS.
6. Do not restart, migrate, overwrite, delete, rotate or redeploy production as part of reconnaissance.

### Phase 1 — Inventory before building

1. Map the repository structure, branches, services, packages, workflows, migrations, tests, deployment files and integrations.
2. Search Ubernie's own code first; do not duplicate an existing capability.
3. Sweep relevant C6 repositories and registered resources for reusable capabilities. Inspect actual source code, tests, dependencies and licence—not just registry descriptions or README claims.
4. Benchmark external projects only where an evidenced gap remains.
5. Produce a reuse and gap register with source paths and evidence.
6. Record why an existing capability is not reused when it appears relevant.

### Phase 2 — Define and close product gaps

For every gap record:

`CLAIM -> CAPABILITY -> AUTHORITY -> DEPENDENCIES -> EXECUTION PATH -> EVIDENCE -> FAILURE / RECOVERY -> SECURITY BOUNDARY -> OWNER -> OBSERVABILITY -> LIFECYCLE STATE`

Classify risk as **CRITICAL / HIGH / MEDIUM / LOW / HUMAN / UNKNOWN**. Prioritise customer harm, data exposure, payment integrity, service availability and revenue leakage before convenience features.

Implement the smallest independently deployable change. Keep integrations behind documented adapters and configuration. Preserve existing working customer journeys.

### Phase 3 — Verify

Verification must match the claim:

- **EXISTS:** source, configuration or provider is present.
- **WORKS:** relevant behaviour passes repeatable tests.
- **VERIFIED:** evidence confirms the behaviour in the intended environment.
- **LIVE:** the capability is operating in production with current external evidence.

A README, UI screen, catalogue entry, passing unit test or successful build alone does not prove a live customer transaction.

Test normal, invalid, duplicate, delayed, interrupted, retry, timeout, partial-failure and recovery paths. For payments verify server-side authority, webhook authentication, signature validation, idempotency, persistence, reconciliation and customer-visible outcomes.

### Phase 4 — Release safely

1. Work on a named branch; keep changes scoped and reviewable.
2. Run focused tests, full relevant suites, static/security checks and build checks.
3. Review the diff for secrets, unrelated changes, data loss and hidden dependencies.
4. Verify backups and a practical restore route before risky data or production changes.
5. Deploy only through the documented production path with an explicit rollback procedure.
6. Run post-deployment health and customer-journey checks; capture timestamps, logs and external evidence.
7. Register the release, known limitations and next action.

Never describe a manual step as automated, a test environment as production, or an unverified feature as complete.

## 5. Security and data rules

- Use least privilege for users, services, agents, database accounts and deployment identities.
- Do not run application services as root when a dedicated unprivileged account is viable.
- Bind internal APIs to loopback or private networks unless public exposure is explicitly required and protected.
- Never return OTPs, verification secrets, tokens, passwords, API keys or internal debug data in public responses or logs.
- Store secrets outside source control; redact them from command output, screenshots, logs and reports.
- Apply authentication, authorisation, tenant isolation, rate limits, input validation and audit logging at server-side trust boundaries.
- Protect webhooks with provider verification, replay protection and idempotent processing.
- Keep customer data in Ubernie-controlled storage. Share only the minimum required data with a named provider under a documented purpose and retention rule.
- Maintain tested backups, restore evidence, monitoring and incident recovery procedures.
- POPIA, consumer, tax, payment and other compliance claims require current evidence and appropriate professional review; do not claim certification by assumption.

## 6. Commercial and transaction integrity

A price, plan card, signup button, payment link or entitlement record is not proof of delivery.

For paid services, verify the complete chain:

`OFFER -> ORDER -> AUTHORITATIVE PAYMENT -> ENTITLEMENT -> CAPACITY -> PROVIDER ACTION -> COMPLETION -> CUSTOMER EVIDENCE`

Do not create a parallel payment ledger where an authoritative payment system already exists. Do not mark an order paid from a browser redirect. Do not consume delivery capacity before the authoritative execution is accepted. Failed, duplicated or reversed events must be handled explicitly.

Track measurable product outcomes such as verified active businesses, successful searches, qualified enquiries, merchant activation, paid conversion, fulfilled orders, repeat usage, support resolution, revenue and unit economics. Define each metric and its source before reporting it.

## 7. Evidence and definition of done

Every material task reports:

- **BUILT** — what changed, with repository paths and commit.
- **PROVEN** — tests and checks actually passed, with results.
- **MISSING** — known unimplemented requirements.
- **OVERLOOKED** — newly discovered risks, dependencies or opportunities.
- **BLOCKED** — exact blocker and owner/action.
- **NEXT WIN** — next smallest measurable outcome.

A capability is DONE only when:

`CAPABILITY RESOLVED + IMPLEMENTATION COMPLETE + VERIFICATION PASSED + EVIDENCE CAPTURED + KNOWLEDGE REGISTERED`

Keep evidence such as commit IDs, test output, deployment IDs, timestamps, health responses, audit logs, screenshots where useful, backup hashes and provider confirmations. Never fabricate or infer evidence.

## 8. Operating dashboard and progress updates

Maintain one current execution register with these fields:

| Field | Required content |
|---|---|
| Workstream | Product area or business function |
| Finding | Verified fact, not an assumption |
| Classification | REUSE / ADAPT / NEW / DUPLICATE / OUT-OF-SCOPE / RESEARCH |
| Risk | CRITICAL / HIGH / MEDIUM / LOW / HUMAN / UNKNOWN |
| Evidence | File path, commit, test, endpoint, log or provider proof |
| Decision | What will be done and why |
| Owner | Accountable human or service |
| Status | NOT STARTED / IN PROGRESS / BLOCKED / VERIFIED / LIVE |
| Next action | One executable step |
| Success measure | Observable pass condition |

Update the register at every checkpoint. Report progress in plain language: what we checked, what we found, what changed, what did not change, proof, remaining risk and the next command/action.

## 9. Initial execution roadmap

1. **Production-to-source reconciliation:** prove exactly which code and configuration serve the live Ubernie domain and API.
2. **Safety and security baseline:** resolve exposed debug/OTP data, privileged runtime, network boundaries, backup/restore and duplicate service risks through controlled changes.
3. **Ubernie source inventory:** map all product modules, data models, APIs, workflows, tests and deployment paths.
4. **C6 capability reuse sweep:** inspect relevant repositories and source-level components; produce the reuse/gap matrix.
5. **Customer journey and business operating model:** map each revenue-bearing journey to its responsible function, system, evidence and metric.
6. **Prioritised implementation waves:** close critical/high risks first, then customer activation, discovery, merchant tools, commerce, automation and growth.
7. **Independent release proof:** demonstrate that Ubernie deploys, operates, backs up, restores and serves core journeys without requiring C6 runtime availability.
8. **Knowledge registration:** update this repository's documentation and reusable product registers after each verified wave.

This roadmap is ordered by dependency and risk. Findings may change priorities, but no phase may be silently skipped.

## 10. Rules for AI assistants and contributors

- Read this file before acting.
- Be direct and evidence-led. Clearly separate facts, assumptions and recommendations.
- Ask only when an irreversible, risky or commercially material decision lacks authority or necessary information.
- Prefer read-only inspection before mutation.
- Do not modify production or destructive data without a scoped plan, backup/rollback and explicit authorisation.
- Do not expose secrets or personal data in reports.
- Do not rebuild what already exists without proving the existing option is unsuitable.
- Do not make C6 a mandatory runtime dependency.
- Keep changes small, testable, reversible and documented.
- Update this file only when operating policy or roadmap changes; record implementation progress in the execution register and release notes.

**The objective is an independently owned, independently operable Ubernie business whose capabilities are proven by customer outcomes—not by claims in documentation.**


---

## 11. Website Department — reusable merchant website builder

The Website Department is a reusable Ubernie product capability. A merchant website such as the Kota King example is a **template/demo tenant**, not the product's fixed identity or a one-customer build. The builder must generate independent merchant sites from merchant-specific data and reusable industry templates.

### Current source findings (local working-copy inspection; re-verify against the target commit before implementation)

The recent local inspection of `web-department/builder/site_generator.py` and `site_renderer.py` found:

- Declared generator templates: restaurant, retail, pharmacy, salon, services and daycare. Unknown industries fall back to retail.
- Generator declarations include specialist pages/features such as booking, prescription, quote, programmes, fees and tours.
- The renderer currently writes a narrower fixed page set (index, menu, about, contact, checkout, thank-you and assets); several declared specialist pages are not rendered as dedicated pages.
- Integration declarations for RemotePay, delivery, TaxAI and WhatsApp are not proof that each integration is connected or operational.
- The inspected renderer interpolates merchant-controlled content into HTML and has potential escaping/XSS exposure. Cart rendering also needs context-safe escaping.
- The browser cart uses a generic local-storage key, which risks cross-shop cart contamination on a shared origin. Cart clearing/payment lifecycle behaviour needs failure-path verification.
- The API generation path writes under the configured generated-sites directory and serves through `/sites`; a separate onboarding path writes under `/var/www/c6-sites` and advertises a different preview host. These paths need reconciliation into one canonical, tenant-safe generation and publishing lifecycle.
- Production payment contract: server-side catalogue/pricing and merchant identity are authoritative; a verified provider webhook is payment truth. Browser redirects are not proof of payment. Live provider configuration and end-to-end payment operation still require direct evidence.

These are source-inspection findings, not a claim that the current production deployment has been retested.

### Reuse-first capability sourcing

The following repositories were **not found as local clones** in the inspected C6 Group Code Base directory at the time of the inventory. Their use is a candidate, not an integration claim:

| Candidate | Proposed bounded role | Current evidence/status |
|---|---|---|
| `HloniHypnotiseMe/html-anything` | Design studio, rapid HTML/CSS/JS prototypes, reusable layout/interaction patterns and design/QA skills | Repository known from prior inventory; not locally cloned in the inspected directory; exact commit, licence and source components not re-audited in this pass |
| `HloniHypnotiseMe/dashy` | Internal C6/Ubernie service and deployment visibility only | Not locally cloned; not a public merchant storefront or website runtime |
| `HloniHypnotiseMe/builder` | Evaluate visual page authoring/CMS capability as an optional bounded service | Not locally cloned; inspect Frappe dependencies, deployment cost, licence and API before adoption; do not replace the existing commerce/payment backend by assumption |
| `HloniHypnotiseMe/skills` and any `awesome-skills` source | Reusable specialist workflows for design, HTML/CSS/JS, browser automation, UI testing, SEO, performance, security and conversion | Not locally cloned under those names; exact repository identity, skill files and licences remain unverified |
| `HloniHypnotiseMe/GENesis-AGI` | Potential later orchestration/cognition source | Not locally cloned; not a prerequisite for the website builder |
| `HloniHypnotiseMe/reverse-skill` | Evidence-led capability discovery/audit patterns where relevant | Not locally cloned; inspect scope and licence before reuse |

The local inventory did find two skill directories: `agent-os/skills` and `agent-os ARENA AGENT BUILD/skills`. Their exact skill contents, provenance and licences were not yet inspected. Inspect these before importing external skill collections.

### Target architecture and ownership boundaries

```
Merchant onboarding + tenant/business identity
                 |
                 v
       Ubernie Website Department
                 |
      +----------+-----------+
      |          |           |
  Template    Page/design   Skill & QA
  registry    authoring     workflows
      |          |           |
      +----------+-----------+
                 |
        Canonical site generator
                 |
       Isolated merchant staging
                 |
       Preview + owner approval
                 |
       Safe publish/version/rollback
                 |
     Merchant storefront per tenant
                 |
       Ubernie commerce API
     catalogue / cart / orders
                 |
       RemotePay payment boundary
                 |
       verified provider webhook
```

- Ubernie owns merchant identity, tenant isolation, generated-site lifecycle, catalogue, orders, commerce authority and customer data.
- Design tools supply presentation patterns; they do not own payment truth, merchant identity or production publishing authority.
- Dashy is for internal operations visibility, not a customer-facing storefront builder.
- Optional upstream tools must sit behind documented adapters and remain replaceable. Ubernie must remain independently operable if C6 services are unavailable.

### Required adoption record and gates

Before incorporating any upstream code or skill, record: exact repository/path, pinned commit or release, licence and attribution obligations, dependencies, security review, data permissions, adapter/contract, operational owner, cost, replacement path and tests.

Do not treat a README, skill name, template declaration or UI preview as proof of a working capability. Verify generated output, tenant isolation, escaping, specialist routes, asset handling, mobile/accessibility behaviour, SEO metadata, performance, preview isolation, publishing, rollback and the full order/payment failure paths.

### Next implementation sequence

1. Reconcile this local source inspection with the actual target branch/commit and current dirty working tree; preserve all uncommitted files.
2. Inspect the two local Agent OS skill directories and their licences/provenance.
3. Obtain or clone the approved HTML Anything, Dashy, Builder and skills repositories; inspect source, dependencies, tests and licences before selection.
4. Produce a capability-by-capability REUSE / ADAPT / NEW / REJECT matrix. Do not bulk-copy repositories.
5. Fix the canonical generation/publishing path, tenant-specific output isolation and merchant-controlled HTML escaping.
6. Add renderer tests for every declared template page and specialist feature; test cart isolation and payment failure/retry behaviour.
7. Prove a new independent merchant site can be generated from template plus merchant data without editing template source.
8. Record preview, publish, rollback, commerce and provider evidence separately. Only then promote capability status.

**Success measure:** a clean merchant input produces an isolated, branded, responsive, testable preview and a controlled publishable site; the merchant's catalogue and cart remain tenant-scoped; server-side prices and merchant identity remain authoritative; payment is marked paid only from verified provider evidence.


---

## 12. Approved execution status — GO

**Authorisation:** GO — the product owner has approved the next Website Department capability-reuse workstream.

| Step | Work item | Status | Completion evidence required |
|---|---|---|---|
| 1 | Reconcile the current Ubernie branch, commit and dirty working tree; preserve all local changes | GO | Branch/commit/status captured; no unapproved files changed |
| 2 | Inspect `agent-os/skills` and `agent-os ARENA AGENT BUILD/skills`, including provenance and licences | GO | Skill inventory with source paths, licence/provenance and relevant capability |
| 3 | Inspect/obtain HTML Anything, Dashy, Builder and relevant skills repositories at pinned versions | GO | Exact repository, commit, licence, dependencies and source audit recorded |
| 4 | Map each candidate to a concrete Website Department gap | GO | Evidence-backed REUSE / ADAPT / NEW / REJECT matrix |
| 5 | Select bounded integrations and document ownership, interfaces, permissions and rollback | GO | Approved integration design; no duplicate control plane or hidden runtime dependency |
| 6 | Implement the highest-value selected capabilities in Ubernie | GO | Scoped code changes, tests and reviewable commit |
| 7 | Verify generated merchant sites, tenant isolation, rendering safety, specialist pages and commerce boundaries | GO | Repeatable test output and independent merchant demo evidence |
| 8 | Register verified reusable capabilities and update operating documentation | GO | C6-Os registry entry where applicable, source/version/licence and verification evidence |

**Meaning of GO:** work is authorised to start. GO is not a completion claim. A step becomes VERIFIED only after its stated evidence is captured. Do not mark a capability integrated, live or production-ready merely because its repository has been found or cloned.

**Execution guardrails:** preserve dirty/untracked files; inspect before copying; pin source versions; respect licences; keep Ubernie independently operable; keep payment truth server/provider authoritative; never expose secrets or customer data in audit output.

---

## 12. Master build sequence — website first, delivery network later

This section sets the execution order for the current Ubernie programme. It does not certify any capability as WORKS, VERIFIED or LIVE.

### Phase 0 — Protect the existing product and establish the baseline

- Re-read this charter and inspect the exact target branch, current main commit, open pull requests, CI, deployment configuration and production evidence.
- Reconcile the GitHub source with the owner's Windows working copy before changing overlapping files. Preserve every modified, untracked and backup file; do not reset, clean, overwrite, stage-all or discard work.
- Map the actual public website, API, database, generated-site storage, payment provider, reverse proxy, backups and rollback path.
- Keep the deployed commit and production state UNKNOWN until direct evidence proves them.
- Record a baseline of routes, forms, API contracts, data models, tests, security findings and broken journeys.

### Phase 1 — Make the existing website genuinely work (first delivery priority)

The immediate goal is a coherent customer-facing Ubernie website whose navigation, listings, business profiles, search, registration, claims, deals and marketplace journeys do what the interface promises.

- Audit every existing public route and link, including mobile behaviour, accessibility, page metadata, search/filter behaviour, form validation, error states and empty states.
- Preserve the existing detailed directory taxonomy (including its 30+ service categories). Do not replace it with a smaller set of top-level brands.
- Present the seven approved branded directories as the initial top-level product structure, with detailed categories and services beneath the relevant brand:
  1. **Ubernie Idla Nathi** — food, restaurants, takeaways and dining.
2. **Sgidla Va** — accommodation, hotels, lodges, guesthouses and stays.
3. **Sgela** — education, schools, colleges, training and learning.
4. **Car-La-Hurry** — automotive, dealerships, mechanics, parts and services.
5. **Sdwadlo** — fashion, clothing, boutiques and designers.
6. **Ubuhle** — beauty, salons, spas, cosmetics and beauty services.
7. **DrinkingWell** — a separate branded destination for drinking places and its own lawful venue services.
- Them'all is the RemoteMall destination. Preserve it as a legacy destination to reconcile; it is not an additional one of the seven initial brands. Mall Run is a future fulfilment capability within RemoteMall.
- Keep SmartDrinker distinct from DrinkingWell. SmartDrinker is the chauffeur / take-me-home service for a customer using their own vehicle; DrinkingWell is the venue and lawful alcohol-commerce experience.
- Do not treat sample listings, mock vouchers, static mall cards, client-side alerts, redirects or demo forms as live marketplace operations.
- Every customer-facing promise must map to an implemented workflow, a clear limitation, or a deliberately disabled/not-yet-open state.

### Phase 2 — Complete the platform behind the website

- Reconcile competing implementations before adding more: the Web Department waitlist/zone model and Laravel delivery-waitlist migrations currently appear to have different schemas and activation thresholds.
- Establish one authoritative source of truth for merchant identity, tenant/site identity, listings, catalogue, offers, orders, payments, vouchers, fulfilment and customer state.
- Complete secure merchant onboarding, business verification, listing moderation, claims, generated storefronts, content management, admin operations, notifications, audit trails and support workflows.
- Resolve generated-site path and tenant isolation; apply context-safe output escaping, safe cart isolation and publish/preview/rollback controls.
- Keep C6 services optional and replaceable. RemotePay integration remains server-to-server; provider-confirmed events, not browser redirects, establish payment truth.
- Fix and continuously verify CI before treating code as releasable. Resolve the known Web Department test-collection failures and review the existing open payment-state PR before creating duplicate payment logic.

### Phase 3 — Commercial readiness

- Prove the full server-authoritative order and payment lifecycle, including amount/currency/merchant identity checks, signed webhook verification, idempotency, retries, reconciliation, refunds, disputes and audit evidence.
- Build the real voucher lifecycle: publish, eligibility, claim/reserve, merchant validation, redeem, expire, reverse/refund and settlement. A claim is not a redemption or a paid transaction.
- Prove booking, availability, fulfilment, merchant reporting, customer support and financial reconciliation for each experience that offers them.
- Keep unconfigured, simulated or unverified provider integrations visibly non-live.

### Phase 4 — Growth and expansion

- Once core journeys are proven, activate measurable merchant/customer acquisition, mall partnerships, category expansion, regional rollout and retention.
- Use verified conversion, transaction, fulfilment, repeat-use and unit-economics data; do not market forecasts or waiting-list counts as realised demand.

### Phase 5 — EVs and owner-driver delivery (later phase)

This is a destination, not the initial build priority. Earlier phases should preserve the data and extension points needed for it, but must not activate a delivery network prematurely.

- Prepare opt-in driver and store interest capture, KYC/consent states, merchant locations, delivery zones, demand measurement and auditable transaction events.
- Later prove EV ownership/funding arrangements, vehicle specifications with manufacturers, insurance, maintenance, charging, safety, driver protections, dispatch, proof of delivery, payouts and support.
- Official Ubernie delivery vehicles require approved green/black/white Ubernie branding and a documented operating standard.
- Funding and per-drop repayment proposals require affordability, transparent deductions, asset ownership, default and consumer/driver-protection review. Never promise earnings or repayment capacity without measured evidence.
- Mall Run remains a RemoteMall fulfilment layer. Mall management/hub permissions are separate from each tenant's opt-in.
- DrinkingWell alcohol delivery requires a separately reviewed legal/compliance operating model, licensed merchant eligibility, age verification and safe handover controls. Do not enable it from a generic liquor-category listing.

### Release gate for every phase

No phase is complete because its page or code exists. Require focused tests, full relevant CI, security review, real-environment verification, monitoring, backup/restore and rollback evidence. Report BUILT / PROVEN / MISSING / OVERLOOKED / BLOCKED / NEXT WIN, and label each capability EXISTS / WORKS / VERIFIED / LIVE accurately.

The detailed work register and dependency map live in docs/UBERNIE_MASTER_BUILD_ROADMAP.md.


### 12.1 PremiumPress-style multi-directory and advertising architecture

The commercial directory portfolio is a set of standalone branded niche directories, not one directory with ordinary category pages renamed as brands. The initial named portfolio is:

1. **Ubernie Idla Nathi** — food, restaurants, takeaways and dining.
2. **Sgidla Va** — accommodation, hotels, lodges, guesthouses and stays.
3. **Sgela** — education, schools, colleges, training and learning.
4. **Car-La-Hurry** — automotive, dealerships, mechanics, parts and services.
5. **Sdwadlo** — fashion, clothing, boutiques and designers.
6. **Ubuhle** — beauty, salons, spas, cosmetics and beauty services.
7. **DrinkingWell** — a separate branded destination for drinking places and its own lawful venue services.

Do not silently collapse this portfolio into the broader legacy Ubernie category list. Reconcile additional destinations (including property, health, grave/funeral, associations and RemoteMall) against the product owner's brand register before treating them as part of this advertising portfolio. Keep Them'all = RemoteMall where that product is in scope; it is not an extra directory invented by category count. SmartDrinker remains a distinct chauffeur service, not the DrinkingWell directory.

**Directory engine:** one shared engine, with independently configurable brand identity, domain/subdomain/path, logo, visual theme, homepage, navigation, taxonomy, listing rules, SEO metadata, sitemap/canonical URLs, editorial content, local search and analytics. Each brand operates as its own destination while reusing shared merchant identities and platform services. A merchant can appear in multiple directories through explicit brand/category assignments; do not duplicate merchant identity records.

**Advertising engine:** each brand owns its own inventory namespace. A placement is defined by brand, page/context, slot, format, device, audience/geo rules, date window, pricing model, capacity and approval requirements. Initial saleable products include homepage hero/leaderboard, category banner, search placement, featured listing/native sponsored card, sidebar/display placement and newsletter sponsorship. Network-wide campaigns are a parent buy with explicit child allocations to selected brands/placements. No campaign may silently consume another brand's inventory.

**Advertiser journey:** advertiser account and business verification → select brand(s) → choose placement/package → see live availability and rate → reserve inventory with expiry → upload creative and destination → moderation/approval → checkout through RemotePay server-to-server → confirmed paid booking → scheduled campaign delivery → performance report → renewal/closeout. Advertisers can only access their own accounts, creatives, campaigns, invoices and reports. Staff roles have scoped review and override permissions.

**Campaign delivery and measurement:** server-side campaign eligibility and scheduling; safe creative storage and validation; responsive slot rendering; clear sponsored labels; destination/link validation; impression and click event collection with bot filtering, deduplication and privacy controls; event reconciliation; campaign pacing and delivery status; brand/placement/campaign reporting. Raw events, deduplicated metrics and billable metrics must be distinguishable. Do not promise impressions or unique reach until measurement is implemented and validated.

**Revenue command centre:** role-scoped views for network, brand, placement, advertiser and campaign. Track booked, paid, delivered, remaining, refunded and recognised amounts separately. Report inventory occupancy, fill rate, pacing, impressions, clicks, CTR, effective CPM where appropriate, conversions only where consented and measurable, receivables, refunds and revenue attribution. A campaign's gross payment is not automatically recognised revenue or merchant payout.

**Shared platform services:** canonical merchant identity, directory/listing assignments, taxonomy, search, advertiser identity, inventory, campaign/order records, RemotePay payment boundary, subscriptions where relevant, event analytics, moderation, notifications and audit trail. Brand-specific content, rates, inventory, contracts, reports and permissions remain partitioned by brand. Avoid six separate apps or separate payment integrations.

**Current advertising evidence (main baseline 2026-12-07):**
- advertise.html is a static generic Ubernie rate card and links to claim.html?source=advertise; this is not advertiser booking.
- backend/ads.js serves SQLite banners records by placement/category/mall; it has no brand filter or campaign/advertiser booking model.
- backend/server.js creates a basic banners table at startup; the schema has no brand, campaign, inventory reservation, invoice, payment reference, creative approval, event ledger or advertiser ownership model.
- banner.js records simple impression/click increments and inserts ad data using innerHTML; tracking is neither deduplicated nor billable-grade and creative rendering needs security hardening.
- category.html applies a BRANDS heading map to categories. This is brand-themed category rendering, not independently configurable standalone directories.
- The existing ad prototype is useful to preserve as a reference, but must not be advertised as a completed advertising platform.

**Critical product decisions before code:**
1. Confirm canonical public URL strategy: separate domains, subdomains or brand paths. Support more than one mapping strategy only if it does not fragment SEO or tenant identity.
2. Confirm the exact initial brand register and how legacy destinations (property, health, grave/funeral, associations, RemoteMall) relate to it.
3. Decide initial placement catalogue and whether pricing is flat-duration, CPM, CPC, sponsorship package or a controlled combination. Do not sell CPM/CPC until measurement and fraud controls support it.
4. Define booking/reservation expiry, campaign approval SLA, cancellation/refund rules, creative policy, advertiser verification and tax/invoice requirements.
5. Define brand-level revenue ownership, cross-network allocation, commissions, tax treatment and financial reporting.
6. Define event privacy, consent, retention, bot filtering and reporting methodology.
