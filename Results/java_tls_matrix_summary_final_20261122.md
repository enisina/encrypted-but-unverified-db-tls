# Java TLS Matrix — 22 November 2026

## Environment
- Java: 21 (Eclipse Temurin)
- Maven: 3.10.1
- PostgreSQL JDBC: 42.7.14
- MySQL Connector/J: 26.10.0
- MariaDB Connector/J: 3.5.11 (dependency resolved; not tested)
- Hibernate ORM: 7.4.17.Final (dependency resolved; not tested)

## Test scope
Two backends were tested:
- PostgreSQL at localhost:5432
- MySQL at localhost:3307

Modes:
- default
- encrypted_only
- verified_tls

Two runs were completed, each containing six connection attempts.

## Results
All 12 connection attempts succeeded.

| Database | Mode | Run 1 | Run 2 |
|---|---|---|---|
| PostgreSQL | default | TLS 1.3 | TLS 1.3 |
| MySQL | default | TLS 1.3 | TLS 1.3 |
| PostgreSQL | encrypted_only | TLS 1.3 | TLS 1.3 |
| MySQL | encrypted_only | TLS 1.3 | TLS 1.3 |
| PostgreSQL | verified_tls | TLS 1.3 | TLS 1.3 |
| MySQL | verified_tls | TLS 1.3 | TLS 1.3 |

All 12 observations reported cipher suite TLS_AES_256_GCM_SHA384.

## Interpretation
Both tested JDBC drivers negotiated TLS 1.3 in all three modes against the local test servers.

The verified_tls successes show that the configured certificate trust and server-identity checks accepted the test connections. Default-mode TLS negotiation does not, by itself, establish that certificate-chain and hostname verification are enabled by default.

These findings apply only to the tested versions, local database servers, configuration, and environment.

## Execution and cleanup
The first run completed successfully but Maven reported that the MySQL Connector/J abandoned-connection cleanup thread remained alive after shutdown.

The source was updated to call Connector/J's public checkedShutdown() cleanup method in a finally block. The source compiled successfully.

The second run completed with BUILD SUCCESS and no cleanup-thread warning. All six outcomes matched the first run.

## Raw data
- java_tls_matrix_20261122_142306.csv
- java_tls_matrix_20261122_142931.csv

## Limitations
MariaDB Connector/J and Hibernate ORM were resolved as dependencies but were not tested. They must not be counted as independently tested drivers or ORMs based on these results.

The test covers two JDBC drivers and two database backends. It is not a full assessment of every Java database driver or ORM.