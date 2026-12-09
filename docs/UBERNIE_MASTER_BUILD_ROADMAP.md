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

1. Black Business Locator
2. DrinkingWell
3. Idla Nathi
4. Medical Pages
5. Hlabi Properties
6. Car-la-Hurry
7. Grave Locator
8. Associations Directories
9. Them'all — RemoteMall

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
