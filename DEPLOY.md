# Ubernie production deployment — runbook status

**STOP — this document is not an executable deployment guide.**

**Last reconciliation snapshot:** 2026-12-18  
**Status:** Production deployment procedure is not yet fully verified. Do not deploy by following this file.

## Why the previous guide was withdrawn

The former contents described a Laravel / PHP / MySQL / Nginx installation and recommended commands such as `git pull`, `php artisan migrate`, and PHP-FPM reloads. Those instructions do not match the production runtime observed during the 2026-12-18 Ubernie VPS audit. Leaving them presented a material risk of operating on the wrong stack or disturbing the live working tree.

## Production topology observed during the audit

The following is a point-in-time observation, not a complete deployment procedure:

- Website repository/runtime root: `/var/www/ubernie`.
- Static website: served by Caddy from the repository's website files.
- API hostname: `api.ubernie.co.za`.
- API reverse proxy: Caddy forwards to `127.0.0.1:3000`.
- Backend service: systemd unit `ubernie.service`.
- Backend working directory: `/var/www/ubernie/backend`.
- Backend process command: `node server.js`.
- At the time of the audit, the service was active and the public website and API health endpoint returned successful responses.

These observations must be rechecked immediately before any release. They do not prove that the current GitHub `main` commit is deployed.

## Production safety rules

Until a verified release runbook is published:

1. Do not run `git pull`, `git reset`, `git clean`, `git checkout`, `git merge`, or `git rebase` in the production checkout.
2. Do not run Laravel, PHP-FPM, Nginx, or MySQL deployment commands based on the retired guide.
3. Do not run database migrations, restart services, overwrite files, or rotate secrets as part of reconnaissance.
4. Preserve all modified and untracked production files. Capture a verified checkpoint before any later release operation.
5. Build and test in an isolated worktree. Review the exact diff and identify migrations, configuration changes, service impacts, and rollback steps before release.
6. A deployment is complete only after the deployed commit, service state, public health checks, and affected customer journeys have been independently verified.

## Required evidence before this becomes a real runbook

- Production checkout branch, commit, dirty-file inventory, and exact difference from the intended release.
- Caddy configuration and active site/API routing.
- systemd unit definition, service user, environment-file location (without exposing secret values), restart policy, and logs.
- Backend database engine, path/connection, backup schedule, retention, and a tested restore.
- Static asset build/copy procedure and ownership/permissions.
- Migration inventory and a tested forward/rollback procedure, if migrations are required.
- Domain/DNS/CDN behaviour and cache invalidation procedure.
- A release procedure that preserves existing uncommitted/untracked work and a tested rollback.
- Post-release health checks and proof of the core customer journeys.

## Release authority

A successful CI run, merged pull request, Cloudflare preview, or healthy existing service is not a production deployment. Production changes remain a separate, explicitly identified release action with a checkpoint, rollback plan, and post-release evidence.
