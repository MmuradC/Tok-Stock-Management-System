# Troubleshooting

## `DB_PASSWORD must be set in .env`

Copy the example environment file and set every secret:

```bash
cp .env.example .env
# edit .env
docker compose up --build
```

Compose refuses to start with missing required variables instead of falling
back to a checked-in password.

## The dashboard shows `Database connection failed`

Check the MariaDB container logs:

```bash
docker compose logs mariadb
```

Confirm `DB_HOST=mariadb`, `DB_NAME`, `DB_USER` and `DB_PASSWORD` in `.env`
match the credentials passed to the `mariadb` and `php-fpm` services. Remove old
volumes if the database was initialized with different credentials:

```bash
docker compose down -v
docker compose up --build
```

`down -v` deletes stored data.

## First visit redirects to setup repeatedly

The setup wizard is available only while the `users` table is empty. If an
account already exists, open `login.php`. Check that the browser accepts the
session cookie and that the database is reachable.

## `400 Invalid request token`

The CSRF token expired or the session cookie was lost. Refresh the page, sign in
again if needed, and retry the action. Do not submit stale forms from another
tab.

## Changes return `403 Forbidden`

Your role does not have permission for that action. Staff accounts can create
and view orders; product, category, company, user and import actions require a
Company Admin or System Admin. Verify the account role in `users.php`.

## CSV import skips rows

Rows are skipped when the SKU or name is missing, a stock/price value is
negative, or the file is not a CSV. Keep the expected header:
`SKU, Name, Category, Stock, Min Stock, Purchase Price, Sale Price, Supplier`.
Uploads are limited to 2 MB.

## Orders refuse to complete with insufficient stock

The order handler locks product rows and checks stock inside the transaction.
Reduce the quantity, restock through a product update, and retry.

## Companion hostnames do not load

Add `firma.lan` hostnames to your hosts file or local DNS, and use port 8080
because the local NGINX configuration listens on HTTP port 80 inside the
container and publishes it as `8080` on the host.
