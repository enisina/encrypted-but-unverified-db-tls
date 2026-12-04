# Prisma PostgreSQL TLS Matrix — 22 November 2026

## Software environment

- Node.js: 24.22.3
- Prisma CLI: 7.10.1
- Prisma Client: 7.10.1
- Prisma PostgreSQL adapter: @prisma/adapter-pg 7.10.1
- Underlying driver: node-postgres (`pg` 8.23.1)
- Database: PostgreSQL 15, local Docker container
- Platform: Windows 11
- Test endpoint: localhost:5432, database `testdb`
- Certificate authority: project CA certificate (`Certificates/ca.pem`)

## Method

Three connection configurations were tested five times each, for 15 total observations.

1. **default** — no explicit TLS configuration supplied to the adapter.
2. **encrypted_only** — TLS enabled with `rejectUnauthorized: false`. This encrypts the connection but does not authenticate the server certificate.
3. **verified_tls** — TLS enabled with the project CA certificate and `rejectUnauthorized: true`. Node.js certificate verification, including hostname verification, remains enabled.

Each attempt created a Prisma Client using `PrismaPg` and ran a read-only query against PostgreSQL `pg_stat_ssl` to inspect the current connection's TLS state, protocol and cipher. No schema changes, migrations or database writes were performed.

## Results

| Mode | Attempts | Successful | TLS sessions |
|---|---:|---:|---:|
| default | 5 | 5 | 0 |
| encrypted_only | 5 | 5 | 5 |
| verified_tls | 5 | 5 | 5 |
| **Total** | **15** | **15** | **10** |

All 10 encrypted sessions negotiated TLS 1.3 with cipher `TLS_AES_256_GCM_SHA384`.

All five verified-TLS attempts succeeded with the configured CA and localhost server identity.

## Interpretation

In this tested configuration, Prisma 7.10.1 through `PrismaPg` and `node-postgres` connected without TLS when no explicit TLS configuration was supplied.

Explicit TLS configuration enabled encryption. The verified-TLS configuration also successfully validated the server certificate using the project's CA and the localhost identity.

The default-mode result is specific to this adapter, driver version, configuration and environment. It must not be generalized to every Prisma provider, database, version or deployment.

## Experimental limitations

- One local Windows 11 environment and one PostgreSQL server were used.
- Five repeated observations per mode are repeated trials in the same environment, not five independent deployments.
- This experiment measures Prisma Client through the PostgreSQL driver adapter; it does not represent an independent TLS implementation separate from `node-postgres`.
- Only PostgreSQL was tested for this Prisma experiment.
- The experiment measures connection behavior, not query performance.
- The server certificate and CA are project test certificates, not a production PKI deployment.

## Raw data

Five timestamped CSV files contain the 15 individual observations:

- `prisma_postgres_tls_matrix_20261122T143610424Z.csv`
- `prisma_postgres_tls_matrix_20261122T143713285Z.csv`
- `prisma_postgres_tls_matrix_20261122T143738003Z.csv`
- `prisma_postgres_tls_matrix_20261122T143802690Z.csv`
- `prisma_postgres_tls_matrix_20261122T143829096Z.csv`

## Reproducibility

Test script: `Bonus_Driver_Matrix/JavaScript/test_prisma_tls_matrix.ts`

The test writes a new timestamped CSV for each execution and uses exclusive file creation to avoid overwriting existing results.