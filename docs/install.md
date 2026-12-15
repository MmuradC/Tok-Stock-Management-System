# Installation

## Requirements

- Docker Desktop or Docker Engine with Docker Compose
- Git

## Local Docker setup

```bash
git clone https://github.com/MmuradC/Tok-Stock-Management-System.git
cd Tok-Stock-Management-System
cp .env.example .env
# edit .env and replace every password
docker compose up --build
```

Open <http://localhost:8080>. The first visit with an empty database redirects
to the setup wizard to create the initial System Admin user.

Stop containers with `docker compose down`. Use `docker compose down -v` only
when you intentionally want to delete the database and OwnCloud volumes.

## Hosts file for companion vhosts

The NGINX configuration also serves `cloud.firma.lan`, `support.firma.lan` and
`shop.firma.lan` on port 8080. Add local hosts entries if you want to reach
those virtual hosts from your machine:

```text
127.0.0.1 dashboard.firma.lan
127.0.0.1 cloud.firma.lan
127.0.0.1 support.firma.lan
127.0.0.1 shop.firma.lan
```

## Verification

```bash
python3 verify.py
```

If Docker Compose is available and `.env` exists, verification also validates
the Compose configuration.
