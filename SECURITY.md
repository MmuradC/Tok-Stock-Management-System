# Security

Tok-Stock is a multi-company dashboard intended for local classroom and
development deployment. Harden the host and reverse proxy before exposing it
outside a trusted network.

## Implemented controls

- Passwords are hashed with `password_hash()` and verified with `password_verify()`.
- Sessions use `HttpOnly`, `SameSite=Lax` cookies and `secure` when HTTPS is
  detected; session ids regenerate on login.
- Every state-changing POST form includes a CSRF token and all action handlers
  verify it, including destructive GET links.
- Role checks restrict product, category, company, user and import actions.
- Company admins are scoped to their own company; the System Admin has explicit
  cross-company access.
- SQL statements use prepared parameters for user input.
- Order creation uses row locks and refuses insufficient stock or negative
  stock.
- Database credentials are read from environment variables; `DB_PASSWORD` has
  no fallback.
- Database errors are logged server-side and generic messages are shown to users.

## Deployment notes

- Use strong unique `.env` secrets and never commit `.env`.
- Terminate TLS at NGINX with valid certificates and add security headers.
- Keep MariaDB on the private Docker network and do not publish port 3306.
- Replace the Tailwind CDN script with a local build if a strict CSP is used.
- Restrict management ports to an admin network or VPN and back up encrypted
  volumes regularly.
- There is no built-in rate limiting or multi-factor authentication yet; add
  those at the proxy or identity layer for public deployments.

## Reporting

Report security issues privately through GitHub vulnerability reporting:
<https://github.com/MmuradC/Tok-Stock-Management-System/security/advisories/new>.
