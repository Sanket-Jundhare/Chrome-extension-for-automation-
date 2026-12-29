# Security notes

This repository is a local development prototype.

Before any public deployment:
- Add authentication, authorization and tenant isolation.
- Add CSRF protection where cookie-based auth is used.
- Add strict CORS origins; do not use wildcard origins.
- Add rate limits and request size limits.
- Add SSRF defenses and DNS/IP validation at execution time.
- Run browser workers in isolated containers with restricted egress.
- Add secret manager integration; never store raw credentials in workflow JSON.
- Add audit trails, retention/deletion controls and redaction.
- Treat page content as untrusted prompt-injection input.
- Require approval for non-read-only or non-idempotent actions.
- Add signed local-agent identity and outbound-only communication.
- Restrict extension permissions to the minimum needed.
