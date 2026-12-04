# Expanded Database Driver and ORM Inventory
**Project:** Encrypted but Unverified? A Measurement Study of TLS Defaults in Database Client Drivers and ORMs  
**Updated:** 22 November 2026  
**Target:** At least 15 drivers/ORMs across at least four programming languages

## 1. Purpose and counting rules

This inventory tracks the expanded driver/ORM measurement work. It distinguishes completed experiments from dependency resolution and planned candidates.

A driver or ORM is not considered experimentally tested merely because it was installed, its dependencies were resolved, or its source code compiled.

ORMs and adapters that delegate TLS to an underlying database driver are identified as such. They should not be described as independent TLS implementations.

## 2. Python

| Candidate | Version | Status | Evidence / notes |
|---|---:|---|---|
| Psycopg 3 | 3.3.9 | Tested | Default and explicit TLS verification; M0–M3 coverage, including five-trial M0 retry |
| MySQL Connector/Python | 26.10.0 | Tested | Default and explicit TLS verification; M0–M3 coverage, including five-trial M0 retry |
| psycopg2 | 2.9.13 | Tested | Additional-driver default and verification observations; M0 not tested |
| pg8000 | 1.31.6 | Tested, with limitation | Default observations completed; explicit verification encountered CA Key Usage extension validation failure |
| PyMySQL | 1.2.4 | Tested | Additional-driver default and explicit verification observations; M0 not tested |

## 3. Java

| Candidate | Version | Status | Evidence / notes |
|---|---:|---|---|
| PostgreSQL JDBC (pgJDBC) | 42.7.14 | Tested | Two six-attempt matrix runs; default, encrypted-only and verified TLS |
| MySQL Connector/J | 26.10.0 | Tested | Two six-attempt matrix runs; default, encrypted-only and verified TLS |
| MariaDB Connector/J | 3.5.11 | Tested | 15/15 successful connections; 5 trials each in default, encrypted-only and verified TLS modes; TLS 1.3 in both TLS modes |
| Hibernate ORM | 7.4.17.Final | ORM integration tested (not an independent TLS implementation) | 15/15 successful Hibernate-to-PostgreSQL connections; 5 trials per mode; TLS 1.3 observed in default, encrypted-only and verified TLS; underlying pgJDBC 42.7.14 performs TLS |

## 4. JavaScript / TypeScript

| Candidate | Version | Status | Evidence / notes |
|---|---:|---|---|
| node-postgres (`pg`) | 8.23.1 | Tested | Five runs; PostgreSQL and MySQL connection modes in the original JS matrix |
| mysql2 | 3.24.6 | Tested | Five runs; PostgreSQL and MySQL connection modes in the original JS matrix |
| Prisma ORM | 7.10.1 | Tested as ORM/adapter | Five PostgreSQL runs through `PrismaPg`; TLS is handled by the adapter and underlying `pg` driver |

Prisma PostgreSQL experiment: 15 observations across default, encrypted-only and verified-TLS modes. The five raw CSV files and the separate experiment summary are preserved in `Results/`.

Prisma's PostgreSQL result is an ORM/adapter observation over node-postgres, not an independent TLS stack. Prisma's MySQL adapter has not been tested.

## 5. Go

| Candidate | Version | Status | Evidence / notes |
|---|---:|---|---|
| pgx | 5.13.0 | Tested | Five runs; default, encrypted-only and verified TLS; 15 connection observations |
| lib/pq | 1.12.3 | Tested | Five runs; default, encrypted-only and verified TLS; 15 connection observations |
| go-sql-driver/mysql | 1.10.2 | Tested | Five runs; default, encrypted-only and verified TLS; 15 connection observations |

## 6. Current progress

- Four programming languages are represented in the candidate inventory: Python, Java, JavaScript/TypeScript and Go.
- The candidate list contains 15 entries.
- Python, Java, JavaScript/TypeScript and Go have experimental observations.
- All three Go candidates completed five trials in each of three TLS modes (45 successful connection observations). See `go_tls_matrix_summary_20261122.md` and the five raw CSV files.
- MariaDB Connector/J completed its direct MariaDB TLS matrix (15/15 successful connections). Hibernate ORM completed an ORM-level PostgreSQL integration matrix (15/15 successful); TLS behavior was provided by pgJDBC 42.7.14, so Hibernate is not counted as an independent TLS implementation.
- Prisma has completed a PostgreSQL adapter experiment; its underlying TLS implementation is node-postgres.
- Candidate count is not the same as completed-test count. The project should not claim that all 15 candidates have been tested until their required experiments and documentation checks are complete.

## 7. Important limitations and interpretation

1. Results apply to the exact versions, configurations, database servers and local test environment recorded in the experiment summaries.
2. Repeated trials in one environment are not equivalent to independent deployments.
3. Successful TLS negotiation alone does not prove certificate-chain or hostname verification.
4. The pg8000 verification failure must be reported as observed, with the CA Key Usage extension issue documented; it should not be presented as proof that pg8000 cannot perform certificate verification in all configurations.
5. The M0 MySQL retry used a dedicated compatibility account with `mysql_native_password`. This authentication detail must accompany interpretation of those results.
6. MariaDB Connector/J has now been tested directly against MariaDB 11.4; its raw observations and limitations are documented in the supporting records.
7. ORM and adapter experiments are integration results, not independent TLS implementations; identify the underlying driver and do not count the ORM or adapter as a separate TLS stack.

## 8. Supporting experiment records

Relevant records currently include:

- `Results/tls_matrix_results.csv`
- `Results/m0_isolated_tls_matrix_retry_results_20261121.csv`
- `Results/rq1_m0_plaintext_results_retry_20261121.csv`
- `Results/additional_drivers_default_matrix.csv`
- `Results/additional_drivers_verification_summary.csv`
- `Results/additional_drivers_tls_findings.md`
- `Results/java_tls_matrix_summary_final_20261122.md`
- `Results/mariadb_connector_j_tls_summary_20261122.md`
- `Results/mariadb_connector_j_tls_20261122_163916.csv`
- `Results/hibernate_postgres_tls_matrix_summary_20261122.md`
- `Results/hibernate_postgres_tls_matrix_20261122_165141.csv`
- `Results/javascript_tls_matrix_summary_20261122.md`
- `Results/prisma_postgres_tls_matrix_summary_20261122.md`
- `Results/expanded_driver_inventory_20261122.md`

The individual timestamped CSV files remain the raw experimental records. This inventory is a navigation and progress document, not a replacement for those records.