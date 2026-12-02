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
