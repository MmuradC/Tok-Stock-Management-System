# Security and Production Guide

Use this checklist before exposing Tok-Stock outside a local Docker host.

## 1. Firewall

Allow only required inbound ports. Keep MariaDB on the internal Docker network.

```bash
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw allow from 192.168.1.0/24 to any port 2222 proto tcp
sudo ufw enable
sudo ufw status verbose
```

## 2. TLS and reverse proxy

The local Compose file listens on HTTP. In production, terminate TLS at NGINX
with a real domain and a managed certificate such as Let's Encrypt:

```bash
sudo certbot --nginx \
  -d dashboard.example.com \
  -d shop.example.com \
  -d support.example.com \
  -d cloud.example.com
```

Certbot does not work with `.lan` names; use real DNS records for public
certificates. Automate renewal with the systemd timer and verify it is active.

Add security headers at the proxy: `Strict-Transport-Security`,
`X-Content-Type-Options`, `X-Frame-Options` and a restrictive
`Content-Security-Policy`. Replace the Tailwind CDN script with a local build
before a production deployment if a strict CSP blocks CDNs.

## 3. Secrets

- Copy `.env.example` to `.env`, set strong unique passwords and never commit
  `.env`.
- The dashboard requires `DB_PASSWORD`; there is no fallback password.
- The MariaDB initialization script creates companion-application users from
  environment variables.
- Rotate database and installer secrets before any public deployment.

## 4. Application hardening

- Sessions use `HttpOnly`, `SameSite=Lax` cookies and `secure` when HTTPS is
  detected.
- All state-changing POST requests and destructive GET actions require a CSRF
  token.
- Product, category, company, user and CSV import actions enforce role checks
  and company isolation.
- Order creation locks product rows, verifies stock and refuses negative stock.
- PHP database errors are logged server-side without exposing credentials.

## 5. Backup and monitoring

Schedule encrypted database and volume backups, test a restore, and monitor
NGINX/MariaDB logs. Do not expose phpMyAdmin or MariaDB publicly.
