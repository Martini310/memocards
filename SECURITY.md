# Security Guidelines for Memocards 🔐

This document summarizes security best-practices, mandatory pre-deployment checks, and recommended operational controls for the Memocards backend.

---

## Purpose
Provide a clear, pragmatic checklist and guidance for configuring, deploying, and operating the backend securely.

---

## 🚨 Pre-deployment checklist (must pass before production)
- **JWT_SECRET is set** (non-empty) and stored in a secrets manager (Vault, AWS Secrets Manager, Doppler, etc.).
- **ENVIRONMENT != 'development'** implies no developer defaults (checks enforced at startup).
- **Database URL uses TLS/SSL** and DB user has least-privilege access.
- **No wildcard CORS** entries for production (avoid `*`), whitelist explicit origins.
- **Migrations applied**: run Alembic migrations as part of CI/CD or pre-deploy step.
- **Backups & monitoring** configured for the production DB.
- **Rate limiting & brute force protections** in place for auth endpoints (see recommendations below).
- **Vulnerability scanning** of dependencies in CI (pip-audit / Safety / Dependabot).

---

## Secrets & configuration management 🔑
- Do NOT hardcode secrets in code or commit them to VCS.
- Use environment variables for local development and a **secrets manager** (HashiCorp Vault, AWS Secrets Manager, Azure KeyVault, Doppler) in production.
- Rotate secrets regularly and after any suspected compromise.
- For CI pipelines, inject secrets at runtime using secure variables or a secrets manager integration.
- Example env variables: `DATABASE_URL`, `JWT_SECRET`, `OPENAI_API_KEY`.

---

## Authentication & tokens (JWT) 🛂
- Use a strong `JWT_SECRET` and keep it private. Enforce presence in non-dev environments.
- Use reasonable token lifetimes (e.g., access tokens short-lived; refresh tokens longer and revocable).
- Implemented refresh tokens with server-side storage and hashing: see `app/models/refresh_token.py` and `app/api/v1/routers/auth.py` — refresh tokens are rotated on use and can be revoked (unit tests added to validate flows).
- Do not return sensitive fields (password hashes) in API responses — enforce via response schemas.
- Password storage must use a secure algorithm (bcrypt is used; ensure proper work factor and update periodically).
- Implement token revocation for critical flows (password change, account compromise). Consider refresh token blacklists or short access tokens + refresh cycle.

---

## Database & persistence 🗄️
- Use TLS/SSL for DB connections in production (include `sslmode=require` or provider equivalent).
- Use a least-privilege DB user for the application (no superuser unless necessary).
- Run Alembic migrations from CI/CD or during a controlled deployment step — do not auto-migrate in uncontrolled environments.
- Regularly schedule DB backups and test restores.
- Ensure SQL queries use parameterized queries via SQLAlchemy and avoid string-concatenation queries.

---

## Networking, CORS & headers 🌐
- Restrict CORS to trusted origins in production (explicit list). Avoid `*,` in production.
- Serve the API over HTTPS only (TLS termination at proxy/load-balancer).
- Add security headers (HSTS, X-Frame-Options, X-Content-Type-Options, Referrer-Policy, Content-Security-Policy) at the proxy or application layer.

---

## Input validation & file uploads 🧹
- Use pydantic validation for request bodies; validate lengths and types.
- Enforce file size and content-type limits for uploads (already present in `app/core/config.py`).
- Sanitize filenames and store uploads with non-guessable identifiers (UUIDs); consider object storage (S3) with signed access URLs.
- Scan user uploads for viruses/malware if you accept community uploaded content in production.

---

## Rate limiting & brute-force protection 🧯
- Protect auth endpoints with rate limiting (e.g., `slowapi`/Redis or API Gateway rate limiting).
- Limit login attempts per IP and per account; add exponential backoff and account lockouts for repeated failures.
- Use the `app/core/rate_limiter.py` placeholder to integrate a robust limiter in a follow-up PR.

---

## Logging, monitoring & incident response 📈
- Do not log secrets or full tokens. Mask/omit PII in logs.
- Centralize error logs and metrics (Sentry for errors, Prometheus/Grafana for metrics) and configure alerts for anomalous conditions.
- Have an incident playbook: revoke credentials, rotate secrets, and notify relevant parties.
- Keep audit logs for security-sensitive events (login failures, password resets, permission changes).

---

## Dependency management & CI 🧪
- Run dependency vulnerability checks in CI (pip-audit, Safety, dependabot or equivalent tooling).
- Use a lock file / pinned dependencies or reproducible builds for deployments.
- Run static analysis (ruff, mypy) and run tests in CI before merge.

---

## Runtime & deployment best practices 🚀
- Run behind a trusted reverse proxy/load-balancer (Nginx, AWS ALB) with TLS. Terminate TLS at the proxy, not in the app.
- Use health/readiness probes (e.g., `/health`) for orchestrators (Kubernetes) and to gate traffic.
- Ensure worker processes are restarted after secret rotation; document rotation procedure and automation where possible.
- Use environment-specific configuration: stricter defaults in `production`, permissive in `development`.

---

## Incident & recovery steps (short)
1. Revoke exposed tokens (invalidate refresh token storage or increment token version stored on user).  
2. Rotate compromised secrets (JWT_SECRET, DB credentials).  
3. Re-deploy with new secrets and restart workers.  
4. Analyze logs & audit trails to scope the impact.  
5. Restore from backups if data integrity is affected.

---

## Contacts & escalation
- Repo maintainers and owners should be listed in project documentation (GitHub CODEOWNERS or internal contact list). Ensure at least two people have privileges to rotate secrets and deploy emergency fixes.

---

If you'd like, I can:
- Add a `SECURITY.md` section into the `README` or repository root (done), or
- Open a follow-up PR to integrate `slowapi` rate limiting and add Sentry configuration placeholders. Which should I do next?
