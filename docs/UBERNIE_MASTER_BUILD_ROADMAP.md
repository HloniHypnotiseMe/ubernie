# Ubernie Master Build Roadmap

**Programme owner:** Ubernie  
**Canonical repository:** HloniHypnotiseMe/ubernie  
**Baseline inspected:** 76e19ef3099ea1a83e59db77447fea3adc1ff18b on main (2026-12-07)  
**Working branch:** build/ubernie-master-programme-20261209  
**Status:** Planning baseline created; implementation audit in progress. This document is not a production-readiness claim.

## Outcome

Deliver an independently owned and operable South African discovery, directory and commerce platform. The website must first deliver what it promises. Platform, transactions and operations follow the real customer journeys. Growth follows proven commercial outcomes. EV/owner-driver delivery is a later expansion phase, enabled architecturally but not prematurely activated.

## Product structure

Nine top-level branded experiences:

1. **Ubernie Idla Nathi** — food, restaurants, takeaways and dining.
2. **Sgidla Va** — accommodation, hotels, lodges, guesthouses and stays.
3. **Sgela** — education, schools, colleges, training and learning.
4. **Car-La-Hurry** — automotive, dealerships, mechanics, parts and services.
5. **Sdwadlo** — fashion, clothing, boutiques and designers.
6. **Ubuhle** — beauty, salons, spas, cosmetics and beauty services.
7. **DrinkingWell** — a separate branded destination for drinking places and its own lawful venue services.

The existing detailed category taxonomy remains intact underneath those experiences. Them'all and RemoteMall are the same experience. Mall Run is a later fulfilment layer within it. SmartDrinker remains separate from DrinkingWell: SmartDrinker is a chauffeur/take-me-home service using the customer's own vehicle.

## Execution phases

### Phase 0 — Protect and establish truth

- Inspect source, branches, open PRs, CI, deployments, live configuration and backups.
- Reconcile GitHub with the owner's local Windows working copy before editing overlapping files.
- Preserve modified/untracked files and backups; never reset, clean, overwrite, stage-all or discard.
- Establish deployed commit and production state from direct evidence, not assumptions.
- Record routes, APIs, schemas, integrations, security findings and test baseline.

### Phase 1 — Website first

- Audit every public page, navigation path, search/filter, listing/profile, merchant registration, business claim, form, deal and mall journey.
- Preserve the existing 30+ detailed service categories.
- Make mobile, accessibility, metadata, loading, error/empty states and content quality coherent.
- Remove or clearly label demo-only behaviour; do not present sample data as live.
- Ensure every public promise maps to a working workflow or an honest not-yet-open state.

### Phase 2 — Platform completion

- Resolve competing sources of truth, especially Web Department versus Laravel waitlist/zone models and their different activation thresholds.
- Establish canonical merchant, tenant, catalogue, listing, deal, order, payment, voucher and fulfilment records.
- Complete merchant onboarding, verification, claims/moderation, generated sites, content management, admin tools, notifications, audit and support.
- Harden generated HTML, tenant paths, cart isolation and site preview/publish/version/rollback.
- Keep C6 optional and RemotePay server-to-server.
- Repair CI and review existing payment PRs before duplicating their work.

### Phase 3 — Commercial readiness

- Prove order/payment/webhook/refund/reconciliation paths and server-authoritative price, currency, merchant identity and state transitions.
- Implement voucher eligibility, claim, redemption, merchant confirmation, expiry, reversal/refund and settlement with idempotency.
- Prove booking, fulfilment, reporting, support and financial operations where offered.
- Keep simulated or unverified integrations visibly non-live.

### Phase 4 — Growth

- Activate merchant/customer acquisition, mall partnerships, regional/category expansion and retention only after the core journeys are proven.
- Measure verified active merchants, qualified enquiries, paid conversion, completed fulfilment, repeat use, support outcomes, revenue and unit economics.

### Phase 5 — EV and owner-driver delivery (later)

- Prepare only the enabling data contracts now: opt-in, KYC/consent states, merchant locations, zones, demand evidence and auditable transaction events.
- Later verify vehicle/manufacturer specifications, branding, ownership/funding, insurance, maintenance, charging, safety, driver protections, dispatch, proof of delivery, payouts and support.
- No earnings or repayment guarantees without evidence and affordability review.
- Mall management/hub agreements are distinct from tenant opt-in.
- DrinkingWell alcohol delivery requires a separate legal/compliance gate, licensed merchants, age verification and safe handover.

## Current evidence and known blockers

| Area | Evidence at baseline | Status / next action |
|---|---|---|
| GitHub source | main at 76e19ef3099ea1a83e59db77447fea3adc1ff18b | EXISTS; production deployed commit not established |
| CI | Run 47783829000 failed during test collection | BLOCKED: missing bs4 dependency in test environment and Pydantic SourceRequest undefined annotation |
| Payment state | Open draft PR #11 contains monotonic/idempotent payment transition work | REVIEW REQUIRED; PR says RemotePay outbound signed webhook is not yet implemented |
| Web Department | API, generator, renderer, merchant/rider static areas and tests exist | EXISTS only; route-by-route and runtime verification required |
| Directory taxonomy | Root pages include 30+ category pages and listings.json | EXISTS; preserve and test routes/data |
| Deals | deals.html exists | UI existence is not proof of authoritative voucher redemption |
| RemoteMall | remote-mall.html exists with mall/shop sample content | UI existence is not proof of tenant opt-in or live mall operations |
| DrinkingWell | drinkingwell.html currently redirects to category.html?cat=liquor | MISSING dedicated venue onboarding and compliance journey |
| Local Windows work | Prior inspection recorded modified and untracked local files | BLOCKER for overlapping edits until a fresh local snapshot is reconciled |
| Production | No current production commit, transaction, backup/restore or end-to-end evidence captured in this pass | UNKNOWN; must verify before any live claim |

## Critical engineering decisions to resolve

1. **Canonical waitlist/zone model:** Web Department uses one waitlist_entries table and thresholds previously observed as 15 shops/3 riders; Laravel migrations use separate shop/driver tables and thresholds 10/10. Reconcile semantics and source-of-truth before activating zones.
2. **Dispatch eligibility:** Previously inspected active_riders_in_area() selected riders with WAITING status. Waiting-list status must never imply KYC verification, activation, availability or dispatch eligibility.
3. **Payment state:** Review PR #11 against current main and the RemotePay sender contract. Keep amount/currency/merchant/brand/source identity checks, signature verification, replay handling, idempotency and monotonic state transitions coherent and atomic.
4. **Generated site security:** Context-safe HTML escaping, tenant path isolation, canonical storage root, per-shop cart namespace and safe preview/publish/rollback are release blockers.
5. **Production reconciliation:** Verify domain routing, deployed commit, runtime, database, secrets location, persistent storage, backup/restore and rollback before asserting LIVE.
6. **Data provenance:** Directory listings and scraped business data need source, timestamp, permissions/terms, review state and safe update/deletion workflows. Third-party Places data must respect provider terms.

## Working rules

- Small, scoped, reviewable changes on this branch; no unrelated rewrites.
- Read before write; tests before merge; no deployment, migration or production restart without a specific release plan and direct confirmation.
- Never overwrite or stage-all local work.
- Do not duplicate an existing service or PR without first reviewing it.
- Record every material result with evidence and status: EXISTS / WORKS / VERIFIED / LIVE.
- At each checkpoint report BUILT, PROVEN, MISSING, OVERLOOKED, BLOCKED and NEXT WIN.

## Immediate next work

1. Reconcile local Windows worktree changes and backups with this GitHub baseline.
2. Fix the current CI collection failures on a dedicated implementation branch/commit after reviewing local changes that touch the same files.
3. Complete the customer-facing route and journey inventory.
4. Resolve canonical waitlist/zone, dispatch eligibility and payment state contracts.
5. Implement and verify the highest-risk website journey gaps in focused slices.


## PremiumPress-style multi-directory and advertising business model

This is a distinct, agreed product architecture; it is **not implemented merely because the current code contains category pages or a banner prototype**.

### Standalone branded directories

The initial named portfolio is:

1. **Ubernie Idla Nathi** — food, restaurants, takeaways and dining.
2. **Sgidla Va** — accommodation, hotels, lodges, guesthouses and stays.
3. **Sgela** — education, schools, colleges, training and learning.
4. **Car-La-Hurry** — automotive, dealerships, mechanics, parts and services.
5. **Sdwadlo** — fashion, clothing, boutiques and designers.
6. **Ubuhle** — beauty, salons, spas, cosmetics and beauty services.
7. **DrinkingWell** — a separate branded destination for drinking places and its own lawful venue services.

Reconcile legacy destinations such as property, health, grave/funeral, associations and Them'all/RemoteMall against the owner's final brand register before adding or removing brands. Them'all is RemoteMall. SmartDrinker remains separate.

Each directory requires independent brand configuration, public landing/homepage, taxonomy/navigation, listings, search experience, SEO metadata, sitemap/canonical URL policy, editorial content, design system and analytics. It must be a genuine standalone destination powered by shared services, not merely a heading swap on category.html.

### Advertising products and inventory

Each brand has separately owned inventory and its own availability, rate card, campaign reporting and revenue attribution. Shared slot definitions may be reused, but inventory must be scoped by brand + page/context + placement + format + device + date window + capacity. Initial products to validate: homepage hero/leaderboard, category banner, search-result sponsored placement, featured business/native card, sidebar/display and newsletter sponsorship. A network-wide campaign is a parent booking with explicit child allocations across brands; no cross-brand inventory leakage.

### Advertiser portal and lifecycle

Advertiser identity/business verification → choose brand(s) → choose package and placements → check availability and price → reserve with expiry → submit creative and destination → moderation/approval → RemotePay checkout → provider-confirmed payment → campaign scheduling/delivery → reporting → renewal/closeout. Advertisers see only their own data. Staff approval and overrides are role-scoped and audited.

### Campaign delivery and reporting

Implement secure creative storage/validation, link safety, clear sponsored labels, server-side targeting/scheduling, campaign pacing, delivery state, event collection, bot filtering, deduplication, privacy/consent controls and reporting. Separate raw events, deduplicated analytics and billable metrics. Report delivery by brand, placement, campaign and advertiser. Do not sell guaranteed reach or billable CPM/CPC until measurement is proven.

### Revenue command centre

Report booked, paid, delivered, remaining, refunded and recognised amounts separately. Include brand/placement/advertiser/campaign revenue, occupancy/fill rate, pacing, impressions, clicks, CTR, valid conversions where measurable, receivables, refunds and attribution. Payment received is not automatically recognised revenue or a payout.

### Shared platform architecture

Share merchant identity, directory assignments, listing records, taxonomy, search, advertiser identity, ad inventory, campaign/order records, RemotePay payment boundary, subscriptions where relevant, analytics, moderation, notifications and audit. Keep brand identity, content, inventory, rate cards, permissions and revenue reporting partitioned. One shared engine, not six separate applications and not six payment systems.

### What currently exists (source inspection of main)

| Component | Evidence | Actual status |
|---|---|---|
| Directory branding | category.html has a category-to-brand heading map | Category theming only; standalone directory system not verified |
| Advertising rate card | advertise.html has static placement names/prices | Static sales page; not dynamic inventory or booking |
| Ad serving | backend/ads.js reads SQLite banners by placement/category/mall | Basic banner-serving prototype; no brand-aware campaigns |
| Banner data | backend/server.js creates banners at startup | Basic table only; no campaign, advertiser ownership, inventory reservation, invoice or payment lifecycle |
| Tracking | banner.js increments impressions/clicks | Raw counters only; no deduplication, bot controls or billable measurement |
| Advertiser onboarding | Rate-card link goes to claim.html?source=advertise | No dedicated advertiser portal or booking workflow found |
| Revenue reporting | No brand/campaign reporting model found in inspected tree | Missing / not verified |

Specific hardening findings: the fallback house ad uses ID 0, so counter updates do not represent a real campaign; the ad response is interpolated into innerHTML; admin endpoints rely on a shared ADMIN_KEY; and click/impression endpoints accept repeated calls without deduplication or fraud controls.

### Dependencies and decisions

1. Confirm domain strategy for standalone directories (separate domains, subdomains or paths) and SEO canonical policy.
2. Confirm the authoritative brand registry, including legacy destinations.
3. Lock initial placements and pricing models. Flat duration/sponsorship is a safer first paid model; CPM/CPC depends on validated measurement and fraud controls.
4. Define advertiser verification, creative rules, moderation SLA, booking expiry, cancellations, refunds and campaign guarantees.
5. Define brand-level revenue ownership, cross-network allocation, commissions, VAT/invoicing and accounting treatment.
6. Define privacy/consent, event retention, bot filtering, unique reach methodology and analytics access.

### Implementation order

1. Brand registry + domain/route resolution + independent directory configuration.
2. Shared merchant/listing identity and brand-category assignments.
3. Brand-specific public directory templates, SEO and route tests.
4. Ad inventory and placement catalogue with capacity and rate cards.
5. Advertiser accounts, campaign builder, booking/reservation and moderation.
6. RemotePay payment confirmation and refund lifecycle for ad bookings.
7. Secure ad delivery, scheduling, pacing and measurement.
8. Brand and network revenue command centre.
9. End-to-end tests, security review, mobile/SEO QA and verified launch.

No application-code implementation of this PremiumPress-style model has been started in this documentation PR.
