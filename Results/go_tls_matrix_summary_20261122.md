# Go TLS Driver Matrix - Results Summary

**Date:** 22 November 2026  
**Environment:** Windows 11, Go 1.27.4, local Docker database services  
**Scope:** Three Go database drivers, two database systems, three TLS modes, five trials per combination.

## Drivers and versions

| Driver | Module | Version | Database |
|---|---|---:|---|
| pgx | github.com/jackc/pgx/v5 | 5.13.0 | PostgreSQL |
| lib/pq | github.com/lib/pq | 1.12.3 | PostgreSQL |
| go-sql-driver/mysql | github.com/go-sql-driver/mysql | 1.10.2 | MySQL |

## Experimental design

Each driver was tested in three modes:

- **default:** Driver defaults, without explicitly setting the TLS mode in the test configuration.
- **encrypted_only:** Explicit encryption configuration without requesting full certificate and hostname verification.
- **verified_tls:** TLS configured with the project's CA certificate and hostname verification.

The PostgreSQL tests used the `sslmode` connection options. The MySQL tests used the driver's TLS configuration, including a `skip-verify` configuration for encrypted-only mode and a custom CA-backed TLS configuration for verified mode.

The program connected to the database and queried session TLS metadata. It did not modify database records.

Five separate executions were performed for each driver/mode combination.

## Results

| Driver | Mode | Successful trials | TLS observed | Protocol |
|---|---|---:|---|---|
| pgx | default | 5/5 | Yes | TLS 1.3 |
| pgx | encrypted_only | 5/5 | Yes | TLS 1.3 |
| pgx | verified_tls | 5/5 | Yes | TLS 1.3 |
| lib/pq | default | 5/5 | Yes | TLS 1.3 |
| lib/pq | encrypted_only | 5/5 | Yes | TLS 1.3 |
| lib/pq | verified_tls | 5/5 | Yes | TLS 1.3 |
| go-sql-driver/mysql | default | 5/5 | No | Not applicable |
| go-sql-driver/mysql | encrypted_only | 5/5 | Yes | TLS 1.3 |
| go-sql-driver/mysql | verified_tls | 5/5 | Yes | TLS 1.3 |

## Consolidated counts

- Driver/mode combinations: 9
- Independent program executions: 5
- Total connection observations: 45
- Successful connections: 45
- Failed connections: 0
- Rows with recorded errors: 0

All observed TLS sessions used TLS 1.3.

The PostgreSQL cipher observed in the first run was `TLS_AES_256_GCM_SHA384`. The MySQL cipher observed in the first run was `TLS_AES_128_GCM_SHA256`.

## Interpretation

In this environment, pgx and lib/pq negotiated TLS in their default configurations, while go-sql-driver/mysql connected without TLS by default.

All three drivers successfully connected in the explicitly configured encrypted-only and verified-TLS modes across five trials.

These observations demonstrate that default TLS behavior differs between the tested drivers. They should not be generalized to all versions, configurations, server deployments, or operating systems.

## Limitations

- The experiment used one local PostgreSQL server and one local MySQL server.
- Five repeated connection observations per combination do not establish behavior across all possible environments.
- The matrix tests successful connection behavior; it is not a comprehensive negative-testing study of invalid certificates, untrusted certificate authorities, or hostname mismatches.
- The default-mode result describes the observed negotiated session, not a universal guarantee about driver defaults.
- The test measures connection and TLS negotiation outcomes, not query performance.
- ORM-level behavior is outside the scope of these three Go driver tests.

## Raw result files

All five CSV files are retained separately:

- `go_tls_matrix_20261122T150602.677745400Z.csv`
- `go_tls_matrix_20261122T150728.220325700Z.csv`
- `go_tls_matrix_20261122T150754.355219700Z.csv`
- `go_tls_matrix_20261122T150815.674913000Z.csv`
- `go_tls_matrix_20261122T150841.408934300Z.csv`
