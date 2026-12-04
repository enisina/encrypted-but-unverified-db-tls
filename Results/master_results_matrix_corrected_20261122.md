# Corrected Master Results Matrix
**Project:** Encrypted but Unverified? A Measurement Study of TLS Defaults in Database Client Drivers and ORMs
**Consolidated:** 22 November 2026
**Correction note:** This version corrects the pg8000 verification interpretation, clarifies the 39 Python M1-M3 verification observations, and incorporates the supplementary psycopg2 and pg8000 M0 experiment. The original master matrix is retained unchanged.

## 1. Scope and counting

The candidate inventory contains 15 entries across four programming-language groups:
- 13 independent database-driver candidates
- 2 ORM/adapter integration candidates

Hibernate ORM uses PostgreSQL JDBC (pgJDBC) for TLS.
Prisma uses the Prisma PostgreSQL adapter and node-postgres (`pg`) for TLS.
Neither ORM is counted as an independent TLS implementation.

A tested candidate means an experiment produced connection observations. Dependency resolution or compilation alone is insufficient.

## 2. Candidate-level results

| Language | Candidate | Version | Database | Status | Trial coverage |
|---|---|---:|---|---|---|
| Python | Psycopg 3 | 3.3.9 | PostgreSQL | Tested | M0: 5 default + 5 verified retry; M1-M3: 5 default and 5 verified each |
| Python | MySQL Connector/Python | 26.10.0 | MySQL | Tested | M0: 5 default + 5 verified retry; M1-M3: 5 default and 5 verified each |
| Python | psycopg2 | 2.9.13 | PostgreSQL | Tested | M0: 5 default + 5 verified; M1-M3: 1 default and 1 verified each |
| Python | pg8000 | 1.31.6 | PostgreSQL | Tested | M0: 5 default + 5 verified; M1-M3: 1 default and 1 verified attempt each; all three final verification observations matched expected outcomes |
| Python | PyMySQL | 1.2.4 | MySQL | Tested | M1-M3: 1 default and 1 verified each; M0 not measured because of an authentication blocker |
| Java | PostgreSQL JDBC (pgJDBC) | 42.7.14 | PostgreSQL | Tested | Two runs per mode; default, encrypted-only and verified TLS |
| Java | MySQL Connector/J | 26.10.0 | MySQL | Tested | Two runs per mode; default, encrypted-only and verified TLS |
| Java | MariaDB Connector/J | 3.5.11 | MariaDB | Tested | 5 trials per mode; default, encrypted-only and verified TLS |
| Java | Hibernate ORM | 7.4.17.Final | PostgreSQL via pgJDBC | ORM integration tested | 5 trials per mode; not an independent TLS implementation |
| JavaScript / TypeScript | node-postgres (`pg`) | 8.23.1 | PostgreSQL | Tested | 5 trials per mode; default, encrypted-only and verified TLS |
| JavaScript / TypeScript | mysql2 | 3.24.6 | MySQL | Tested | 5 trials per mode; default, encrypted-only and verified TLS |
| JavaScript / TypeScript | Prisma ORM | 7.10.1 | PostgreSQL via PrismaPg / node-postgres | ORM/adapter integration tested | 5 trials per mode; not an independent TLS implementation |
| Go | pgx | 5.13.0 | PostgreSQL | Tested | 5 trials per mode; default, encrypted-only and verified TLS |
| Go | lib/pq | 1.12.3 | PostgreSQL | Tested | 5 trials per mode; default, encrypted-only and verified TLS |
| Go | go-sql-driver/mysql | 1.10.2 | MySQL | Tested | 5 trials per mode; default, encrypted-only and verified TLS |

## 3. Observed default TLS behavior

This table records the negotiated transport observed in the specific experiments. It does not imply that a TLS connection automatically verifies the server identity.

| Candidate | Default observation | Interpretation |
|---|---|---|
| Psycopg 3 3.3.9 | M0 plaintext accepted; M1-M3 TLS 1.3 accepted | Default permits plaintext when TLS is unavailable and accepted invalid/unmatched certificate scenarios in the tested setup |
| MySQL Connector/Python 26.10.0 | M0 plaintext accepted; M1-M3 TLS 1.3 accepted | Same distinction observed in tested setup |
| psycopg2 2.9.13 | M1-M3 TLS 1.3 accepted | Accepted untrusted certificate and hostname mismatch in one trial per scenario |
| pg8000 1.31.6 | M1-M3 TLS 1.3 accepted | Accepted untrusted certificate and hostname mismatch in one trial per scenario |
| PyMySQL 1.2.4 | M1-M3 TLS 1.3 accepted | Accepted untrusted certificate and hostname mismatch in one trial per scenario |
| pgJDBC 42.7.14 | TLS 1.3 observed | TLS negotiated by default in tested PostgreSQL server configuration; default verification is not established by this observation |
| MySQL Connector/J 26.10.0 | TLS 1.3 observed | TLS negotiated by default in tested MySQL server configuration; default verification is not established by this observation |
| MariaDB Connector/J 3.5.11 | No TLS | Default connection was plaintext in tested MariaDB configuration |
| Hibernate ORM 7.4.17.Final | TLS 1.3 observed through pgJDBC | ORM integration result; not independent from pgJDBC |
| node-postgres (`pg`) 8.23.1 | No TLS | Default connection was plaintext in tested PostgreSQL configuration |
| mysql2 3.24.6 | No TLS | Default connection was plaintext in tested MySQL configuration |
| Prisma ORM 7.10.1 | No TLS | Default connection was plaintext through PrismaPg/node-postgres |
| pgx 5.13.0 | TLS 1.3 observed | TLS negotiated by default in tested PostgreSQL configuration |
| lib/pq 1.12.3 | TLS 1.3 observed | TLS negotiated by default in tested PostgreSQL configuration |
| go-sql-driver/mysql 1.10.2 | No TLS | Default connection was plaintext in tested MySQL configuration |

## 4. Explicit TLS configuration results

Across the Java, JavaScript/TypeScript, Go and ORM integration matrices, the encrypted-only and verified-TLS configurations completed successfully in all recorded trials.

- Java pgJDBC and MySQL Connector/J: both runs succeeded in all three modes.
- MariaDB Connector/J: 5/5 successful in encrypted-only and verified TLS modes.
- Hibernate ORM through pgJDBC: 5/5 successful in each mode.
- node-postgres and mysql2: 5/5 successful in encrypted-only and verified TLS modes.
- Prisma through PrismaPg/node-postgres: 5/5 successful in encrypted-only and verified TLS modes.
- pgx, lib/pq and go-sql-driver/mysql: 5/5 successful in encrypted-only and verified TLS modes.

The final Python M1-M3 explicit-verification records contain 39 observations, and all 39 matched the expected outcomes:
- 30 observations from Psycopg 3 and MySQL Connector/Python: five trials per scenario for each driver.
- 9 supplementary observations from psycopg2, pg8000 and PyMySQL: one trial per scenario for each driver.
- M1 untrusted certificate: rejected.
- M2 trusted CA and correct hostname: accepted.
- M3 trusted CA and wrong hostname: rejected.

The supplementary CSV records specifically confirm all three pg8000 outcomes: M1 rejected, M2 accepted and M3 rejected. A separate earlier pg8000 verification attempt reported a CA Key Usage extension error; that error is not present in the final scenario records listed in this matrix and should not replace their recorded outcomes. The supplementary M1-M3 results remain limited to one trial per scenario.

A separate supplementary M0 PostgreSQL experiment recorded five default and five verified attempts each for psycopg2 2.9.13 and pg8000 1.31.6. Both drivers accepted 5/5 default connections in plaintext and rejected 0/5 verified attempts when the server did not offer TLS. For pg8000, the verified attempts returned `InterfaceError: Server refuses SSL`; the CSV's Boolean TLS-failure classifier did not flag these rows, so the TLS-related interpretation is based on the recorded exception text. PyMySQL M0 was not measured: authentication failed through both the published port and the local container socket. No account, grant, password, database or volume changes were made.

## 5. RQ1 evidence: defaults versus authenticated TLS

The Python experiments provide the most direct negative-test evidence for the distinction between encryption and server authentication.

For M1-M3, all five tested Python drivers accepted the default connections, and successful sessions negotiated TLS 1.3. In the final explicit-verification records, all 39 observations matched the expected outcomes: M1 and M3 were rejected, while M2 was accepted. This total comprises 30 repeated observations from Psycopg 3 and MySQL Connector/Python and 9 supplementary single-trial observations from psycopg2, pg8000 and PyMySQL.

For M0, four Python drivers were measured: Psycopg 3, MySQL Connector/Python, psycopg2 and pg8000. The validated retry for the first two drivers showed:
- Default: 5/5 plaintext connections for each driver.
- Explicit verification: 0/5 successful connections for each driver when TLS was unavailable.

The separate supplementary PostgreSQL experiment showed the same counts for psycopg2 and pg8000: 5/5 default plaintext connections and 0/5 successful verified attempts. The pg8000 verified attempts returned `InterfaceError: Server refuses SSL`; this TLS-related interpretation is based on the exception text, notwithstanding the CSV classifier flag. PyMySQL M0 was not measured because authentication failed through both the published port and local container socket. It must not be classified as either a TLS success or a TLS rejection.

The M0 MySQL retry for MySQL Connector/Python used a dedicated compatibility account configured with `mysql_native_password`. This authentication detail must accompany interpretation.

The evidence supports the conclusion that successful TLS negotiation does not necessarily establish certificate-chain and hostname verification. The findings apply to the tested versions and configurations, not all releases or deployments.

## 6. ORM and adapter interpretation

Hibernate ORM 7.4.17.Final was tested through pgJDBC 42.7.14. Its 15 successful observations demonstrate Hibernate integration with the configured JDBC TLS settings. They do not demonstrate an independent Hibernate TLS implementation.

Prisma ORM 7.10.1 was tested through `PrismaPg` and node-postgres 8.23.1. Its 15 observations demonstrate Prisma PostgreSQL adapter integration, not an independent TLS implementation.

Do not add Hibernate or Prisma to the count of independent TLS stacks. They remain useful integration cases for the project's ORM scope.

## 7. RQ2 documentation audit

The current documentation audit covers the primary introductory connection examples for:
- Psycopg 3
- MySQL Connector/Python

The preliminary audit found that neither primary example explicitly demonstrated all three assessed properties:
1. Transport encryption.
2. CA trust configuration.
3. Hostname verification.

This finding concerns the selected primary examples, not whether the drivers support secure TLS configuration elsewhere in their documentation.

The second assessment file is a delayed repeat assessment by the same researcher. Do not describe it as independently verified inter-rater agreement unless the independent reviewer's evidence and provenance can be established.

## 8. RQ3 performance evidence

The existing benchmark dataset covers:
- Psycopg and MySQL Connector/Python.
- Plaintext, encrypted-only and verified TLS.
- Fresh connection establishment and established-connection query workloads.
- Five independent runs.
- 1,000 measured queries per query type and condition per run.
- 1,000 measured connection attempts per condition per run.

The benchmark measures connection establishment separately from query execution on an established connection. It excludes connection setup from the established-connection query timing.

The reported fresh-connection medians show higher latency in encrypted configurations in the tested local environment. Query timing differences are smaller and more variable, with several exploratory confidence intervals including zero.

The benchmark should not be generalized beyond the two tested drivers, local Docker environment and synthetic workload. Five independent runs provide limited inferential strength.

## 9. Important limitations

1. Results are specific to the exact versions, configurations, servers and local environment.
2. Repeated connections within one environment are not equivalent to independent deployments.
3. Trial counts differ substantially across candidates.
4. The three supplementary Python drivers have only one trial per M1-M3 scenario.
5. M0 was measured for Psycopg 3, MySQL Connector/Python, psycopg2 and pg8000; PyMySQL M0 was not measured because of an authentication blocker.
6. The Java JDBC summary is superseded for MariaDB Connector/J and Hibernate by their later dedicated experiment summaries.
7. The JavaScript summary is superseded for Prisma by its later dedicated experiment summary.
8. Successful verified-TLS connections show acceptance of the configured trusted certificate and hostname; negative rejection behavior was not separately tested for every language matrix.
9. ORM and adapter integrations must not be counted as independent TLS implementations.
10. The documentation audit is narrow and should not be described as a comprehensive audit of all official documentation.
11. Performance measurements cover only two Python drivers and one local environment.
12. No conclusions should be generalized to every driver release, operating system, database configuration or production deployment.

## 10. Primary supporting records

### Python / RQ1
- `Results/rq1_final_findings_retry_20261121.md`
- `Results/m0_isolated_tls_matrix_retry_results_20261121.csv`
- `Results/rq1_m0_plaintext_results_retry_20261121.csv`
- `Results/additional_drivers_tls_findings.md`
- `Results/additional_drivers_default_matrix.csv`
- `Results/additional_drivers_m0_postgres_20261122_2301.csv`
- `Results/additional_drivers_verification_summary.csv`

### Java
- `Results/java_tls_matrix_summary_final_20261122.md`
- `Results/mariadb_connector_j_tls_summary_20261122.md`
- `Results/mariadb_connector_j_tls_20261122_163916.csv`
- `Results/hibernate_postgres_tls_matrix_summary_20261122.md`
- `Results/hibernate_postgres_tls_matrix_20261122_165141.csv`

### JavaScript / TypeScript
- `Results/javascript_tls_matrix_summary_20261122.md`
- `Results/prisma_postgres_tls_matrix_summary_20261122.md`

### Go
- `Results/go_tls_matrix_summary_20261122.md`
- Five timestamped `Results/go_tls_matrix_*.csv` files

### RQ2 / RQ3
- `Results/documentation_audit.txt`
- `Results/documentation_audit_review2.txt`
- `Results/RQ3_performance_findings.txt`
- `Results/benchmark_connection_results.csv`
- `Results/benchmark_query_results.csv`
- `Results/connection_run_summaries.csv`
- `Results/query_run_summaries.csv`
- `Results/tls_overhead_summary.csv`
- `Results/analysis_report.txt`

---
This master matrix is a navigation and synthesis document. Original experiment summaries and raw observations remain the primary evidence.
