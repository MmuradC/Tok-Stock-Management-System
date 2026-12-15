# Changelog

## 1.1.0 - first packaged public release

- English README and documentation.
- CSRF protection for all forms and destructive actions.
- Secure session cookie settings and login session regeneration.
- Role and company-scope checks for product, category, user, company and import
  actions.
- Order creation now locks product rows, validates items and prevents negative
  stock.
- Removed fallback database password; `DB_PASSWORD` is now required.
- Environment-driven database users for OwnCloud, osTicket and Zen Cart.
- Added `.env.example`, schema constraints, PHP syntax tests, PHP security
  helper tests, verification tooling and deterministic release packaging.
- Added CI and GitHub release workflows.
