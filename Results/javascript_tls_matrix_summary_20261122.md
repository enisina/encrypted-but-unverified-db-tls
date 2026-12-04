# JavaScript TLS Matrix - 22 November 2026

## Environment
- Node.js: 26.13.1
- npm: 11.20.0
- node-postgres (pg): 8.23.1
- mysql2: 3.24.6
- PostgreSQL: local Docker server, port 5432
- MySQL: local Docker server, port 3307

## Test scope
Two JavaScript database drivers were tested:
- node-postgres (pg)
- mysql2

Three modes were tested:
- default
- encrypted_only
- verified_tls

Five executions of the six-case matrix were completed, producing 30 connection observations.

## Results

| Driver | Mode | Successful connections | TLS observations |
|---|---|---:|---|
| pg 8.23.1 | default | 5/5 | No TLS |
| pg 8.23.1 | encrypted_only | 5/5 | TLS 1.3 |
| pg 8.23.1 | verified_tls | 5/5 | TLS 1.3 |
| mysql2 3.24.6 | default | 5/5 | No TLS |
| mysql2 3.24.6 | encrypted_only | 5/5 | TLS 1.3 |
| mysql2 3.24.6 | verified_tls | 5/5 | TLS 1.3 |

All four encrypted configurations (20 observations) reported cipher suite TLS_AES_256_GCM_SHA384. All 30 connection attempts succeeded.

## TLS configuration
- Default mode used each driver's default connection configuration.
- Encrypted-only mode explicitly requested TLS while disabling certificate rejection.
- Verified mode supplied the project CA certificate and enabled certificate verification.
- Connections used localhost, matching the server certificate's localhost subject alternative name.

## Interpretation
Both tested JavaScript drivers established plaintext connections in the tested default configuration.

When TLS was explicitly requested, both drivers negotiated TLS 1.3. Both also connected successfully with the configured CA trust and certificate verification enabled.

TLS negotiation alone does not establish certificate verification. The encrypted-only and verified modes were deliberately configured separately to distinguish encryption from authenticated TLS.

These findings apply to the tested driver versions, Node.js version, local database servers, certificate, and configuration.

## Raw data
- javascript_tls_matrix_20261122T134329Z.csv
- javascript_tls_matrix_20261122T134426Z.csv
- javascript_tls_matrix_20261122T134451Z.csv
- javascript_tls_matrix_20261122T134510Z.csv
- javascript_tls_matrix_20261122T135451Z.csv

## Limitations
- Only two JavaScript database drivers were tested.
- The tests used local Docker database servers and a locally generated certificate.
- Five executions were performed per driver and mode; these are repeated connection observations in the same environment, not independent deployments.
- Prisma ORM has not yet been installed or tested. It must not be counted as tested based on this matrix.
- The results do not establish behavior for all driver versions, platforms, or deployment configurations.