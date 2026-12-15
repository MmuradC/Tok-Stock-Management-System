# Tests

## Offline test suite

```bash
python3 -m unittest discover -s tests -v
```

The suite checks:

- PHP syntax for every dashboard file;
- CSRF token generation and secure session cookie settings;
- absence of a fallback database password;
- SQL schema constraints and environment-driven companion users;
- Docker Compose environment references and service definitions;
- release metadata and deterministic archive packaging.

## PHP syntax check directly

```bash
find dashboard -name '*.php' -print0 | xargs -0 -n1 php -l
```

## Docker Compose validation

```bash
cp .env.example .env
docker compose config -q
```

This is optional locally when Docker is not installed and is run in CI.

## Full verification

```bash
python3 verify.py
```

## Release archive tests

```bash
python3 -m unittest discover -s tests -p "test_release.py" -v
```

The archive test builds the package twice and verifies identical bytes and
SHA-256 checksum.
