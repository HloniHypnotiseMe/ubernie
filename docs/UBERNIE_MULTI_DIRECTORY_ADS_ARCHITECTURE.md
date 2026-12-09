# Ubernie Multi-Directory and Advertising Platform Contract

**Status:** Architecture contract for review; not implemented or production-verified.  
**Parent programme:** `docs/UBERNIE_MASTER_BUILD_ROADMAP.md`  
**Design rule:** one independently operable platform, multiple independently branded directory experiences, one canonical merchant identity, and auditable brand-scoped commercial inventory.

## 1. Purpose and non-goals

This document converts the agreed PremiumPress-style business model into implementation contracts. It is intended to prevent a superficial implementation in which category pages are renamed and a few banner slots are presented as a multi-directory advertising business.

The platform must support:
- multiple standalone, branded directory experiences with their own domains or explicitly configured route prefixes;
- a shared directory and merchant platform without duplicate merchant identities;
- independent brand taxonomies, editorial content, SEO, advertising inventory, rate cards and revenue reporting;
- advertisers buying a placement in one brand, selected brands, or a network campaign with explicit per-brand allocations;
- a verifiable campaign lifecycle from reservation through creative approval, provider-confirmed payment, delivery and reporting;
- an Ubernie-controlled runtime and data store, with RemotePay and other providers behind replaceable interfaces.

This contract does **not** authorize production deployment, schema migration, live advertising sales, or claims that the capabilities already exist. It does not replace the repository's existing payment work or establish a second payment ledger.

## 2. Initial brand register

The initial approved directory experiences for this workstream are:

| Brand key | Public brand | Primary scope |
|---|---|---|
| `ubernie_idla_nathi` | Ubernie Idla Nathi | Food, restaurants, takeaways and dining |
| `sgidla_va` | Sgidla Va | Accommodation, hotels, lodges, guesthouses and stays |
| `sgela` | Sgela | Education, schools, colleges, training and learning |
| `car_la_hurry` | Car-La-Hurry | Automotive, dealerships, mechanics, parts and services |
| `sdwadlo` | Sdwadlo | Fashion, clothing, boutiques and designers |
| `ubuhle` | Ubuhle | Beauty, salons, spas, cosmetics and beauty services |
| `drinkingwell` | DrinkingWell | Drinking places and lawful venue services |

Brand keys are stable machine identifiers; public names, logos, colours, domains, copy and SEO metadata are configuration. Do not use a display name as a database key.

Legacy destinations and experiences must be reconciled against the product owner's final register before they are added, removed, merged or redirected. In particular, Them'all / RemoteMall and SmartDrinker remain distinct product experiences; SmartDrinker is not DrinkingWell. Existing category taxonomy and public routes must not be deleted as a side effect of introducing the registry.

A brand may be independently disabled, redirected or placed into a truthful coming-soon state without disabling the shared platform or another brand.

## 3. System boundaries and sources of truth

The architecture has four logical planes:

1. **Directory plane** — canonical merchant, location, listing, category assignment, claims, moderation, search and public profiles.
2. **Commercial plane** — advertiser account, campaign, inventory allocation, booking, creative approval and campaign entitlement.
3. **Transaction boundary** — RemotePay or another configured provider is authoritative for payment confirmation. Ubernie stores its own order/campaign references and provider event evidence, but must not create a competing payment authority.
4. **Operations plane** — staff permissions, audit history, moderation queues, revenue/occupancy reporting, alerts and reconciliation.

The Laravel application and FastAPI Web Department must not independently own competing merchant identities, user identities, order/payment truth or campaign delivery state. Before implementation, map current tables, repositories, API routes and runtime responsibilities. Select one canonical owner for each entity and expose documented adapters/contracts to the other application. Do not infer that the same concept in two schemas is already synchronized.

### Ownership rules

- **Merchant identity:** one canonical Ubernie merchant/business record. A merchant may own multiple locations and listings.
- **Brand assignment:** many-to-many relationship between canonical listings/locations and brands, with brand-specific category assignment and publication state.
- **Advertiser identity:** one advertiser account may be linked to a verified merchant, agency or organisation; it is not a second merchant record.
- **Campaign ownership:** campaign belongs to one advertiser account; network campaigns allocate to one or more brands through child allocations.
- **Inventory:** each sellable slot belongs to exactly one brand, page/context and placement definition. A network campaign does not own a vague global slot; it reserves explicit child inventory.
- **Payment:** provider confirmation remains authoritative. Campaign/order records refer to provider payment identifiers and immutable event evidence; they do not invent payment success.
- **Delivery:** campaign delivery service owns schedule, creative version, serving eligibility and delivery events. Payment provider does not decide creative approval or delivery completion.

## 4. Brand and domain resolution

A brand registry must hold at least:
- stable brand key and public name;
- active/suspended/coming-soon state;
- canonical host/domain and approved aliases;
- route prefix where path tenancy is used;
- logo, visual tokens and theme configuration;
- primary and secondary taxonomy references;
- SEO title/description defaults, canonical URL policy and sitemap inclusion;
- public contact/support and legal disclosure configuration;
- analytics partition key and responsible commercial owner.

Resolve the incoming host (or explicitly configured path prefix) to a brand configuration on the server. Unknown hosts must fail safely; they must not silently fall back to another brand. Host aliases should redirect to one canonical host where configured.

Do not implement a brand as a CSS theme switch alone. Each public brand needs its own home/landing experience, navigation, taxonomy, search/filter context, editorial surfaces, listing/profile presentation, metadata, sitemap and analytics partition. Shared templates/components are encouraged; brand-specific content and configuration remain independently managed.

SEO acceptance:
- unique title, description, canonical URL and social metadata per brand and page;
- no duplicate-indexing of aliases or internal preview URLs;
- brand-specific sitemap and robots policy;
- structured data appropriate to the actual page type and factual content;
- no cross-brand canonical URLs unless a deliberate migration decision records the reason.

## 5. Merchant and listing model

Conceptual entities (names are illustrative; map them to existing schema before creating migrations):

- `merchant`: canonical legal/business identity and verification state.
- `merchant_user`: scoped user membership and role.
- `business_location`: physical/service location, contact channels and service area.
- `listing`: canonical public listing identity and owner.
- `listing_brand_assignment`: listing + brand + brand category + publication/moderation state.
- `category` / `brand_category`: taxonomy nodes, hierarchy and brand visibility.
- `listing_claim`: claim request, evidence, reviewer, decision and timestamps.
- `listing_revision`: auditable content changes and moderation outcome.

A business that belongs in restaurants and accommodation can have appropriate assignments in both directories while retaining one merchant identity, one ownership/claim process and one canonical source of factual business data. Brand-specific descriptions, promotions, imagery and category placement may vary under moderation rules. Do not duplicate the business merely to make it appear in another directory.

Enforce tenant and brand authorization server-side. A merchant may edit only listings/locations it owns or is explicitly authorised to manage. A brand editor may moderate only assigned brands. A network administrator's cross-brand access must be explicit, role-based and audited.

## 6. Advertising inventory contract

Inventory is not a generic banner row. It is a dated, capacity-controlled commercial resource.

Each inventory slot must identify:
- `brand_id`;
- page/context (home, category, search, listing/profile, editorial, newsletter, etc.);
- placement key and human-readable name;
- format and creative requirements (dimensions, aspect ratio, file type, max size, text limits);
- device/responsive rules;
- eligible category, geography and audience targeting constraints;
- sales model and rate-card version;
- price, currency, tax treatment reference and billing unit;
- minimum/maximum booking duration and booking lead time;
- capacity (exclusive or explicitly shared);
- availability calendar and blackout windows;
- approval requirements and permitted destination/content policy;
- delivery priority and frequency/pacing rules;
- measurement definitions and reporting eligibility;
- active/suspended state and change history.

Suggested first inventory catalogue (validate actual layouts and pricing before sale):

| Placement key | Context | Commercial shape |
|---|---|---|
| `home_hero` | Brand homepage | Premium sponsorship / fixed period |
| `home_leaderboard` | Brand homepage | Fixed-period banner |
| `category_banner` | Category landing page | Category-targeted fixed period |
| `search_sponsored` | Search results | Clearly labelled sponsored result |
| `featured_listing` | Category/listing discovery | Paid featured placement with explicit label |
| `sidebar_display` | Supported desktop layouts | Fixed-period display slot |
| `newsletter_sponsor` | Newsletter issue | Issue-specific sponsorship |

These are candidate products, not proof that matching UI positions exist. Do not sell a placement until the responsive slot, creative rendering, labels, availability and reporting are tested.

### Capacity and reservation rules

- Exclusive inventory may have at most one active reservation/booking for an overlapping slot and time interval.
- Shared inventory must declare a finite capacity and a deterministic allocation/pacing policy.
- Availability check is advisory. Reservation must re-check and atomically claim capacity.
- Reservation has an expiry timestamp and releases capacity when it expires or is cancelled.
- Concurrent reservation attempts must not oversell. Enforce this in the database transaction/constraint or an equivalent atomic lock, not only in application-level pre-checks.
- Price and rate-card version are snapshotted into the booking. Later rate-card edits must not silently change an existing reservation.
- A network campaign must reserve child allocations transactionally or report partial failure and release all successfully reserved children. No silent partial booking.
- Staff overrides require permission, reason and audit record.

## 7. Advertiser and campaign lifecycle

Separate the advertiser account, campaign, booking/allocation, creative and provider payment evidence. Do not collapse these into one mutable status field.

Recommended lifecycle:

1. Advertiser account created; email/phone and business/agency verification handled according to risk and policy.
2. Advertiser selects brand(s), objective, audience/context and dates.
3. Platform presents eligible inventory, creative specifications, current price and availability.
4. Advertiser creates a quote/booking request; platform rechecks and reserves inventory with expiry.
5. Advertiser submits creative assets, destination URL, disclosure text and campaign metadata.
6. Creative moderation approves, rejects or requests changes. Payment does not bypass this step.
7. Approved booking proceeds to checkout through the configured RemotePay adapter.
8. Server receives and verifies provider event using the established payment contract; browser redirect is never proof.
9. On authoritative payment confirmation, the campaign becomes eligible for scheduling only if all required approvals and allocations remain valid.
10. Delivery service schedules and serves approved creative only within booked dates, targeting and capacity.
11. Reporting aggregates eligible events; advertiser can review delivery and request support.
12. Campaign closes, is renewed, or enters a documented refund/dispute/reconciliation workflow.

Keep orthogonal state dimensions rather than one overloaded status:
- booking: draft / quoted / reserved / expired / cancelled / confirmed;
- creative: missing / submitted / in_review / changes_requested / approved / rejected;
- payment: pending / confirmed / failed / expired / refunded / disputed (provider-authoritative mapping);
- delivery: not_scheduled / scheduled / active / paused / completed / delivery_exception.

Define allowed transitions and idempotency keys. Duplicate or out-of-order provider events must not regress terminal payment state or reactivate a cancelled campaign. A paid booking with rejected creative must enter a controlled resolution path (replacement creative, reschedule, credit or refund), never serve unapproved content.

## 8. RemotePay integration boundary

Use the existing Ubernie payment integration and reviewed payment state work where suitable; inspect PR #11 and the actual RemotePay sender contract before extending it. Do not create a parallel gateway, payment table with competing truth, or frontend secret.

The adapter contract should accept a campaign booking reference and immutable amount/currency snapshot, create or retrieve a provider checkout session, and return a safe checkout URL/reference. Webhook handling must verify provider signature/authenticity, replay/idempotency, event identity, amount, currency, merchant/brand/source references and persisted payment linkage before applying state.

Required outcomes:
- checkout creation failure leaves booking unpaid and capacity governed by explicit reservation expiry;
- browser return never marks paid;
- duplicate identical provider event is idempotent;
- conflicting or out-of-order terminal event is rejected/recorded without state regression;
- payment confirmation and campaign entitlement update are transactionally consistent or recoverable through an idempotent reconciliation job;
- refund/dispute updates are recorded without deleting original payment evidence;
- provider outage has a visible pending/retry state and operational alert.

Record provider event identifiers and redacted evidence sufficient for audit. Never log credentials, signatures, full payment instruments or unnecessary personal data.

## 9. Creative storage and safe delivery

Creative upload and serving must:
- validate MIME type by content, extension, dimensions and size;
- reject executable and unsupported formats;
- store objects outside executable web roots with randomised object keys;
- scan or quarantine uploads where scanning is available;
- sanitize destination URLs and reject unsafe schemes, open redirects and disallowed destinations;
- escape text in the correct output context;
- render a visible sponsored/advertisement label;
- isolate preview URLs from public indexing and campaign delivery;
- version creative so an approved version cannot be silently replaced;
- record reviewer, decision, reason, timestamps and version hash;
- apply content policy and category/legal restrictions before scheduling.

Alcohol-related advertising and DrinkingWell campaigns require a separate legal/compliance review, licensed advertiser/venue checks where applicable, age/audience restrictions and approval. Do not assume that a generic ad approval makes regulated content lawful.

## 10. Delivery and measurement

Delivery eligibility is the intersection of:
- campaign payment and booking state;
- creative approval state;
- schedule window and timezone;
- brand and placement allocation;
- targeting eligibility;
- pacing/frequency cap;
- campaign pause/suspension state;
- inventory capacity and exclusivity.

Every delivered creative must belong to an active allocation for the current brand and placement. No cross-brand leakage. House ads and fallback content must not be recorded as paid campaign impressions.

Track separate event classes:
- eligible render/impression;
- click-through;
- optional measurable conversion/enquiry;
- invalid/bot/suspected-fraud event;
- delivery error.

Event records should include campaign/allocation/creative/brand/placement identifiers, timestamp, event ID, privacy-safe session or deduplication key, coarse context needed for reporting, and validation outcome. Apply deduplication, bot filtering, rate limiting, replay protection and retention controls. Do not collect more personal data than needed.

Initially sell fixed-period sponsorship/placement rather than guaranteed CPM/CPC. CPM/CPC and unique-reach promises are out of scope until measurement, bot controls, billing rules and auditability are proven. Report raw events separately from validated/deduplicated metrics. Never call raw counts "people reached".

## 11. Commercial accounting and Command Centre

The Command Centre must distinguish:
- quoted value;
- reserved value;
- booked/contracted value;
- provider-confirmed cash received;
- refunds and disputes;
- delivered value / delivery progress;
- remaining campaign obligation;
- recognised revenue (only under an approved accounting policy);
- outstanding receivables where invoicing is supported.

Do not equate cash received, booked value, delivered media value and recognised revenue.

Required dimensions:
- brand;
- advertiser;
- campaign;
- inventory slot and placement;
- date period;
- sales channel / salesperson where recorded.

Useful operating measures:
- inventory capacity and occupancy by slot/date;
- sell-through and unsold inventory;
- reservation expiry and cancellation rates;
- campaign approval turnaround;
- paid-to-scheduled and paid-to-delivered conversion;
- delivery pacing and exceptions;
- validated impressions, clicks and CTR;
- measurable qualified enquiries/conversions where attribution is defensible;
- repeat advertiser rate;
- revenue and receivables by brand/placement/advertiser;
- refund/dispute rate and unresolved reconciliation items.

Every metric needs a definition, source query/event, timezone, deduplication rule, refresh interval and owner. The dashboard must label unavailable or unverified measures as such rather than rendering invented zeroes.

## 12. Security, privacy and governance

- Apply role-based access at every API and data boundary: advertiser, merchant, brand editor/moderator, sales operator, finance operator, network administrator and system service.
- Advertisers can read only their own accounts, bookings, creatives and reports.
- Brand staff can act only within assigned brand scope unless explicitly granted network scope.
- Prevent insecure direct object references by checking ownership and brand assignment server-side.
- Audit inventory/rate-card changes, reservation overrides, creative decisions, campaign state changes, payment reconciliation and report exports.
- Apply POPIA-aligned purpose limitation, minimisation, retention, access/deletion processes and provider disclosure review. Compliance requires legal review; this document is not a compliance certification.
- Use explicit consent and retention policy for analytics identifiers. Avoid fingerprinting.
- Protect admin and advertiser routes with authentication, CSRF protections where applicable, rate limits, validation and secure session handling.
- Use signed or otherwise access-controlled creative URLs where appropriate; never expose private advertiser assets by predictable paths.

## 13. API surface (proposed contract, not existing endpoints)

Exact route names and framework placement must follow the repository's established API conventions after the source-of-truth audit.

| Capability | Representative operation |
|---|---|
| Brand resolution | Resolve request host to active brand configuration |
| Public directory | List/search brand listings and retrieve listing detail |
| Merchant assignment | Add/remove listing-brand assignment with authorization |
| Inventory catalogue | List placements, formats, rate cards and targeting constraints |
| Availability | Check candidate inventory for a date range |
| Reservation | Atomically reserve inventory with expiry and price snapshot |
| Advertiser | Create/read advertiser profile and membership |
| Campaign | Create campaign and child brand allocations |
| Creative | Upload, version, submit, review, approve/reject |
| Checkout | Create provider checkout for a confirmed booking |
| Webhook | Verify provider event and idempotently update payment evidence |
| Delivery | Resolve eligible creative for a brand/placement/context |
| Events | Record validated impression/click/conversion events |
| Reporting | Return advertiser-scoped and staff-scoped aggregate reports |
| Operations | Pause, resume, cancel, reconcile and audit with role checks |

Public read endpoints must never expose private advertiser details, internal approval notes, payment secrets or unredacted provider payloads.

## 14. Implementation waves and acceptance gates

### Wave A — Reconcile before schema work
- Map Laravel and FastAPI ownership for merchant, user, listing, category, order, payment, generated-site and ad prototype data.
- Inspect the existing SQLite banner prototype, `backend/ads.js`, `backend/server.js`, `banner.js`, `advertise.html`, `category.html` and any production/deployment references.
- Inspect PR #11 and RemotePay sender status.
- Identify current production database/runtime and deployed commit before proposing data migrations.
- Deliver an entity ownership map and REUSE / ADAPT / NEW / DUPLICATE decision register.

**Gate:** no competing canonical merchant/payment/order authority; legacy banner prototype classified and its data preservation/migration path recorded.

### Wave B — Brand registry and directory routing
- Implement brand configuration and host/path resolution.
- Add brand-scoped home, taxonomy, search, listing/profile, SEO and sitemap behavior using shared components.
- Preserve legacy routes and data through explicit mappings/redirects.
- Add host/brand isolation and route tests.

**Gate:** at least two independently configured brands serve distinct branded experiences from the same shared engine, with no duplicated merchant identity and no cross-brand data leakage.

### Wave C — Merchant and listing assignment
- Establish canonical merchant/listing ownership.
- Support one listing across multiple brand assignments with brand-specific category and publication state.
- Complete claims, moderation and role boundaries.

**Gate:** same canonical business can appear in two directories; ownership edit in one place is reflected correctly; brand-specific content/state remains isolated.

### Wave D — Inventory and rate cards
- Implement brand/page/placement inventory definitions, creative specs, capacity, rate-card versioning, calendar and atomic reservation.
- Build internal inventory management and advertiser-facing catalogue.

**Gate:** concurrent booking tests cannot oversell exclusive or finite shared capacity; expired reservations release capacity; historical quotes retain price snapshot.

### Wave E — Advertiser and campaign workflow
- Implement advertiser accounts, campaign builder, child allocations, creative storage/moderation and booking expiry.
- Add advertiser isolation and staff approval audit.

**Gate:** advertiser cannot access another advertiser's data; payment cannot bypass creative approval; network booking allocates each brand explicitly.

### Wave F — Payment and delivery
- Integrate existing RemotePay contract through server-side adapter.
- Implement verified payment state, scheduling, serving, sponsored labels and campaign pause/cancel.
- Add deduplicated event collection and delivery exception handling.

**Gate:** redirect alone cannot activate campaign; invalid/duplicate/out-of-order webhooks cannot mark unpaid or regress paid state; only approved, paid, scheduled creative serves in the correct brand slot.

### Wave G — Reporting and commercial operations
- Build brand/network Command Centre and advertiser reports.
- Reconcile booked, received, refunded, delivered and recognised measures separately.
- Add alerts for oversell risk, expired reservations, under-delivery and provider reconciliation.

**Gate:** reports reconcile to booking and provider evidence; each metric has a definition and no fabricated reach/revenue claims.

### Wave H — Controlled commercial launch
- Complete legal/privacy/creative policy review, rate card approval, support process, refunds/disputes, sales terms and incident runbook.
- Pilot one brand and a small number of fixed-period placements.
- Expand only after delivery and reporting evidence is reviewed.

**Gate:** a real paid campaign completes the full provider-confirmed lifecycle in a controlled pilot; evidence, customer support and rollback/stop controls are captured. No public network-wide launch based only on a successful unit test.

## 15. Definition of done

The multi-directory advertising platform is not complete until:
- brand experiences are independently configurable and routable;
- merchant identity is canonical and cross-brand assignments are correct;
- inventory is capacity-safe, brand-scoped and price-versioned;
- advertiser data and permissions are isolated;
- creative is moderated and safely served with sponsored disclosure;
- payment state is provider-authoritative and idempotent;
- delivery is scheduled, measurable and does not leak across brands;
- reports distinguish commercial and accounting states;
- tests cover concurrency, duplicate events, authorization, invalid creative, cross-brand access, provider failure, cancellation, refunds and recovery;
- deployment, backup/restore and operational ownership are verified for Ubernie independently of C6 availability.

**Current status:** architecture specified; implementation, runtime verification, live campaign and production readiness remain unproven.
