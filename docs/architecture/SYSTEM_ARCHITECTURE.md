# System Architecture

Tok-Stock uses a containerized reverse-proxy architecture. The local
`docker-compose.yml` runs six services on two bridge networks.

## Traffic flow

- **NGINX (gateway):** listens on port 8080 and routes requests by hostname.
- **Custom dashboard:** `dashboard.firma.lan` and `localhost` are served by the
  PHP-FPM dashboard under `/var/www/html/dashboard/public`.
- **OwnCloud:** `cloud.firma.lan` is proxied to `owncloud:8080`.
- **osTicket:** `support.firma.lan` is proxied to `osticket:80`.
- **Zen Cart:** `shop.firma.lan` is proxied to `zencart:80`.

## Service segmentation

| Layer | Services | Access |
| --- | --- | --- |
| Public | NGINX on port 8080 | Host / LAN |
| Internal | MariaDB | `backend_network` only |

The PHP dashboard and MariaDB share `backend_network`. Remote applications are
reachable through NGINX on `frontend_network`; MariaDB is never published to the
host or the frontend network.

## Data flow

```text
Browser -> NGINX -> PHP-FPM dashboard -> MariaDB
                 -> OwnCloud / osTicket / Zen Cart
```

All PHP entry points share `AuthService`, `ProductService` and `UserService`.
Company-scoped queries filter by the authenticated user's `company_id`; the
System Admin has cross-company access. State-changing requests require a CSRF
token and role checks.

## Container strategy

Each service has its own container and named volumes preserve MariaDB and
OwnCloud data. The database initialization is split into:

1. `sql/init.sql`: schemas, tables, constraints and the default company.
2. `sql/init-users.sh`: environment-driven database users and grants for the
   companion applications.
