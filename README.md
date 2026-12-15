# Tok-Stock - Multi-Company Stock Management System

Tok-Stock is a web-based stock management platform for multiple companies. It
provides isolated product catalogs, categories, stock movements, orders and
role-based users from a single PHP dashboard. A System Admin account oversees
all companies, while each Company Admin manages only their own company.

## Architecture

The local Docker Compose stack exposes services through an NGINX reverse proxy:

| Service | Description | Local address |
| --- | --- | --- |
| Custom Dashboard | PHP 8.2 FPM application | `http://localhost:8080` |
| MariaDB 10.11 | Shared relational database | internal only |
| NGINX | Reverse proxy and PHP front controller | port 8080 |
| OwnCloud | Private cloud storage | `cloud.firma.lan` |
| osTicket | Customer support tickets | `support.firma.lan` |
| Zen Cart | E-commerce shop | `shop.firma.lan` |

MariaDB is attached only to the private `backend_network`; it is not published
to the host.

## Requirements

- Docker Desktop or Docker Engine with the Compose plugin
- Git (only for cloning the repository)

## Getting started

```bash
git clone https://github.com/MmuradC/Tok-Stock-Management-System.git
cd Tok-Stock-Management-System
cp .env.example .env
```

Change every password in `.env` before starting. Then launch the stack:

```bash
docker compose up --build
```

Open <http://localhost:8080>. On the first visit with an empty database the
application redirects to `setup.php`, where you create the initial System Admin
account.

Useful commands:

```bash
docker compose up --build -d     # run in the background
docker compose logs -f           # follow logs
docker compose down              # stop services
docker compose down -v           # stop and delete all data (destructive)
```

## Roles

| Role | Permissions |
| --- | --- |
| **System Admin** | All companies, users, products, categories, stock and orders |
| **Company Admin** | Own company's users, products, categories, stock and orders |
| **Staff** | Creates and views own company orders |

All state-changing requests require a CSRF token. Product, category, company,
user and import operations are restricted by role and company scope.

## Features

- Multi-company product catalog with SKU, categories, stock levels and prices
- Order creation with stock locking and insufficient-stock protection
- Stock movement log (`IN`, `OUT`, `ADJUSTMENT`)
- Role-based authentication with secure session cookies and CSRF protection
- CSV import and export with 2 MB upload limit and validation
- Integrated OwnCloud, osTicket and Zen Cart services through NGINX
- MariaDB schema constraints preventing negative stock and invalid quantities

## Configuration

Copy `.env.example` to `.env` and set values for the Docker Compose services:

| Variable | Purpose |
| --- | --- |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD` | Dashboard database credentials |
| `DB_ROOT_PASSWORD` | MariaDB root password |
| `OWNCLOUD_DB_USER`, `OWNCLOUD_DB_PASSWORD` | OwnCloud database user |
| `OSTICKET_DB_USER`, `OSTICKET_DB_PASSWORD` | osTicket database user |
| `OSTICKET_INSTALL_SECRET` | osTicket installer secret |
| `ZENCART_DB_USER`, `ZENCART_DB_PASSWORD` | Zen Cart database user |

The database passwords are required by Compose and by the PHP database layer;
there is no checked-in fallback password.

## Development and tests

PHP files can be syntax-checked without Docker:

```bash
find dashboard -name '*.php' -print0 | xargs -0 -n1 php -l
python3 -m unittest discover -s tests -v
python3 verify.py
```

The offline test suite validates PHP syntax, CSRF/session helpers, database
configuration, SQL constraints, Compose configuration references and release
archive determinism. Docker Compose validation is also run by CI after copying
`.env.example` to `.env`.

## Project structure

```text
dashboard/             PHP public entry points, services and layout
  public/              Pages and POST/GET action handlers
  src/                 AuthService, Database, ProductService, UserService
docker/                NGINX virtual hosts and PHP Dockerfiles
sql/
  init.sql             Schema, seed company and constraints
  init-users.sh        Environment-driven database users for companion apps
zencart/               Minimal Zen Cart placeholder for the compose service
docs/                  Architecture, database, infrastructure and security guides
tests/                 Offline tests and release tests
docker-compose.yml
.env.example
```

## Documentation

- [Architecture](docs/architecture/SYSTEM_ARCHITECTURE.md)
- [Database design](docs/database/DATABASE_DESIGN.md)
- [Infrastructure guide](docs/infrastructure/INFRASTRUCTURE_DETAIL.md)
- [Security and production guide](docs/infrastructure/SECURITY_GUIDE.md)
- [Installation](docs/install.md)
- [Testing](docs/testing.md)
- [Troubleshooting](docs/troubleshooting.md)

## License

MIT. See [LICENSE](LICENSE).
