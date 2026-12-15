# Database Design

MariaDB hosts multiple schemas for the dashboard and companion applications.

## Shared schemas

- `tok_stock_db`: custom dashboard and stock data.
- `zencart_db`: e-commerce data.
- `osticket_db`: support system data.
- `owncloud_db`: cloud storage metadata.

## Core tables (`tok_stock_db`)

### `companies`

Stores company names. Each company owns categories, products, stock logs,
orders and company-scoped users.

### `users`

| Column | Type | Notes |
| --- | --- | --- |
| `id` | INT (PK, AI) | User id |
| `company_id` | INT (FK) | Null for `system_admin` |
| `name` | VARCHAR(255) | Display name |
| `email` | VARCHAR(255) | Unique login email |
| `password_hash` | VARCHAR(255) | Bcrypt hash from `password_hash()` |
| `role` | ENUM | `system_admin`, `company_admin`, `staff` |
| `is_active` | TINYINT(1) | Disabled accounts cannot sign in |

### `categories`

Company-scoped categories with a unique `(company_id, name)` pair.

### `products`

| Column | Type | Notes |
| --- | --- | --- |
| `id` | INT (PK, AI) | Product id |
| `company_id` | INT (FK) | Owning company |
| `sku` | VARCHAR(50) | Globally unique stock code |
| `name` | VARCHAR(255) | Product name |
| `category_id` | INT (FK) | Nullable, company-scoped in the service layer |
| `stock_quantity` | INT | Must be non-negative |
| `min_stock_level` | INT | Low-stock warning threshold |
| `price_purchase` | DECIMAL(10,2) | Purchase price |
| `price_sale` | DECIMAL(10,2) | Sale price |
| `supplier` | VARCHAR(255) | Optional supplier |

### `stock_logs`

Records `IN`, `OUT` and `ADJUSTMENT` movements with the acting user and notes.
Order creation writes an `OUT` entry for each item.

### `orders` and `order_items`

Orders store customer metadata, status and total amount. Order items record
quantity and sale price at the time of sale. Order processing locks product rows,
checks available stock and refuses to create negative stock.

## Synchronization note

The dashboard currently records stock changes made inside its own order and
product flows. Synchronization with Zen Cart or Excel is a future integration and
is not implemented by a scheduled job in this repository.
