# Database Client TLS Security and Performance: RQ1 and RQ3 Findings

**Project:** Encrypted but Unverified? A Measurement Study of TLS Defaults in Database Client Drivers and ORMs

**Evidence review date:** 1 December 2026

## 1. Research question and scope

RQ1 investigates whether selected database client drivers establish encrypted connections by default, validate the server certificate chain, and reject connections when the server hostname does not match the certificate.

The experiment distinguishes three properties:

- **Transport encryption:** whether the connection uses TLS.
- **Certificate-chain validation:** whether the server certificate chains to a trusted certificate authority.
- **Hostname verification:** whether the certificate identifies the hostname requested by the client.

These properties are related but not interchangeable. A connection that negotiates TLS is not necessarily a connection that authenticates the database server.

The expanded evidence covers 15 tested components across Python, Java, JavaScript and Go. These comprise 13 independent driver implementations and two ORM integrations. The ORM integrations use underlying database drivers and must not be counted as independent TLS implementations.

## 2. Tested components and versions

### Python

| Component | Version | Evidence coverage |
|---|---:|---|
| Psycopg 3 | 3.3.9 | M0-M3; five trials per configuration and scenario in the main matrix |
| MySQL Connector/Python | 26.10.0 | M0-M3; five trials per configuration and scenario in the main matrix |
| psycopg2 | 2.9.13 | M0: five default and five verified attempts; M1-M3: one attempt per configuration and scenario |
| pg8000 | 1.31.6 | M0: five default and five verified attempts; M1-M3: one attempt per configuration and scenario |
| PyMySQL | 1.2.4 | M1-M3 tested; M0 not measured because of an authentication blocker |

PyMySQL's release version is reported as 1.2.4 using installed distribution metadata and VERSION_STRING. Its __version__ attribute reports 2.2.8 for compatibility purposes.

### Java

| Component | Version | Evidence coverage |
|---|---:|---|
| PostgreSQL JDBC (pgJDBC) | 42.7.14 | Positive TLS matrix and M1/M3 negative tests |
| MariaDB Connector/J | 3.5.11 | Five trials per positive TLS mode; separate M1/M3 negative tests |
| MySQL Connector/J | 26.10.0 | Positive TLS matrix and M1/M3 negative tests |
| Hibernate ORM integration | 7.4.17.Final | Five trials per positive TLS mode and five negative attempts per M1/M3 scenario, using pgJDBC 42.7.14 |

The Hibernate integration uses PostgreSQL JDBC as its underlying driver. Its observations are ORM-level integration results, not evidence of an independent Hibernate TLS stack.

### JavaScript

| Component | Version | Evidence coverage |
|---|---:|---|
| node-postgres (`pg`) | 8.23.1 | Five trials per positive TLS mode; separate M1/M3 negative tests |
| mysql2 | 3.24.6 | Five trials per positive TLS mode; separate M1/M3 negative tests, with an M3 configuration discrepancy |
| Prisma ORM integration | 7.10.1 | Five trials per positive TLS mode and five negative attempts per M1/M3 scenario, using PrismaPg and node-postgres 8.23.1 |

Prisma is evaluated through PrismaPg and the underlying node-postgres driver. It is not counted as a separate TLS implementation.

### Go

| Component | Version | Evidence coverage |
|---|---:|---|
| pgx | 5.13.0 | Five trials per positive mode; five M1 and five M3 negative attempts |
| lib/pq | 1.12.3 | Five trials per positive mode; five M1 and five M3 negative attempts |
| go-sql-driver/mysql | 1.10.2 | Five trials per positive mode; corrected test with five M1 and five M3 negative attempts |

Trial counts and scenario coverage are not uniform across the 15 components. The results must therefore be interpreted as a heterogeneous measurement matrix, not as a balanced experiment with equal replication for every component.

## 3. Experimental scenarios and configurations

| Scenario | Description | Expected behavior when verification is required |
|---|---|---|
| M0 | TLS unavailable at the server | Reject the connection |
| M1 | Untrusted self-signed certificate with the expected hostname | Reject the connection |
| M2 | Trusted test CA and matching hostname | Accept the connection |
| M3 | Trusted certificate with an incorrect requested hostname | Reject the connection |

The experiment distinguishes default connection behavior from explicitly configured encrypted and verified connections.

For the primary Python matrix, the verified PostgreSQL configuration used `sslmode=verify-full` and the test CA. The verified MySQL configuration used a CA file with certificate and identity verification enabled.

The benchmark and language-specific positive matrices also included encrypted-only configurations. Encrypted-only configurations should not be interpreted as equivalent to full certificate and hostname verification.

M0 was measured for Psycopg 3, MySQL Connector/Python, psycopg2 and pg8000. PyMySQL M0 was not measured because the test account could not authenticate in the tested setup. This authentication failure is not a TLS measurement.

## 4. Default TLS observations

### 4.1 Cross-language default behavior

| Component | Observed default behavior in the tested environment |
|---|---|
| Psycopg 3 3.3.9 | TLS negotiated in M1-M3; TLS 1.3 observed |
| MySQL Connector/Python 26.10.0 | TLS negotiated in M1-M3; TLS 1.3 observed |
| psycopg2 2.9.13 | TLS negotiated in M1-M3; TLS 1.3 observed |
| pg8000 1.31.6 | TLS negotiated in M1-M3; TLS 1.3 observed |
| PyMySQL 1.2.4 | TLS negotiated in M1-M3; TLS 1.3 observed |
| PostgreSQL JDBC 42.7.14 | TLS 1.3 negotiated in the positive default matrix |
| MySQL Connector/J 26.10.0 | TLS 1.3 negotiated in the positive default matrix |
| MariaDB Connector/J 3.5.11 | No TLS in the default positive matrix |
| Hibernate ORM 7.4.17.Final via pgJDBC | TLS 1.3 negotiated in the default positive matrix |
| node-postgres (`pg`) 8.23.1 | No TLS in the default positive matrix |
| mysql2 3.24.6 | No TLS in the default positive matrix |
| Prisma ORM 7.10.1 via PrismaPg/node-postgres | No TLS in the default positive matrix |
| pgx 5.13.0 | TLS 1.3 negotiated in the default positive matrix |
| lib/pq 1.12.3 | TLS 1.3 negotiated in the default positive matrix |
| go-sql-driver/mysql 1.10.2 | No TLS in the default positive matrix |

The table reports observed negotiation behavior in the tested versions, environments and configurations. TLS negotiation alone does not demonstrate certificate-chain validation or hostname verification.

### 4.2 M0 plaintext observations

The primary Python matrix showed that Psycopg 3 and MySQL Connector/Python accepted plaintext connections in all five default M0 trials each.

Supplementary M0 testing extended this observation:

- psycopg2 2.9.13: five of five default attempts connected without TLS.
- pg8000 1.31.6: five of five default attempts connected without TLS.
- PyMySQL 1.2.4: M0 not measured because of the authentication blocker.

Across the four Python clients with measured M0 results, default configurations accepted plaintext connections in the tested environment.

When explicitly configured for verification, Psycopg 3, MySQL Connector/Python and psycopg2 rejected all five M0 attempts each. pg8000 also rejected all five verified M0 attempts. Its exception text stated `Server refuses SSL`; the CSV Boolean classifier did not mark these rows as expected TLS failures, so this interpretation is based on the recorded exception text rather than that classifier field.

The MySQL Connector/Python M0 retry used a `mysql_native_password` compatibility account because the original authentication mechanism could not be used over the plaintext test connection. This is a test-environment qualification, not evidence about TLS verification itself.

## 5. Explicit TLS and verification observations

The positive matrices recorded successful connections under their configured encrypted and verified modes:

- The two primary Python clients completed the four-mode matrix with five trials per scenario and configuration, subject to the additional M2 observations recorded in the results.
- psycopg2 and pg8000 had five default and five verified M0 attempts, but only one attempt per configuration for M1-M3.
- PyMySQL had M1-M3 observations but no M0 result.
- The Java JDBC positive matrix recorded two runs per mode for pgJDBC and MySQL Connector/J.
- MariaDB Connector/J recorded five successful trials per positive mode.
- Hibernate ORM recorded five successful trials per positive mode through pgJDBC.
- node-postgres and mysql2 recorded five successful trials per positive mode.
- Prisma ORM recorded five successful trials per positive mode through PrismaPg.
- The three Go drivers recorded five successful trials per positive mode.

For components with recorded verified M2 observations, the positive tests accepted the trusted certificate and matching hostname. This result applies only to the configurations and components for which M2 was measured; scenario coverage was not uniform across all 15 components. The negative M1 and M3 evidence is summarized separately below.

These successful positive-mode observations establish that the tested configurations could connect under the tested conditions. They do not establish that every default configuration performs equivalent verification.

## 6. Negative certificate and hostname tests

The negative tests examined whether explicitly verified connections rejected an untrusted certificate (M1) and a hostname mismatch (M3).

### 6.1 Confirmed negative-test observations

| Component | M1 untrusted certificate | M3 hostname mismatch |
|---|---:|---:|
| Psycopg 3 | Rejected in verified tests | Rejected in verified tests |
| MySQL Connector/Python | Rejected in verified tests | Rejected in verified tests |
| psycopg2 | Rejected in the recorded verified test | Rejected in the recorded verified test |
| pg8000 | Rejected in the recorded verified test | Rejected in the recorded verified test |
| PyMySQL | Rejected in the recorded verified test | Rejected in the recorded verified test |
| PostgreSQL JDBC | 5/5 rejected | 5/5 rejected |
| MariaDB Connector/J | 5/5 rejected | 5/5 rejected |
| MySQL Connector/J | 5/5 rejected | 5/5 rejected |
| Hibernate ORM via pgJDBC | 5/5 rejected | 5/5 rejected |
| node-postgres (`pg`) | 5/5 rejected | 5/5 rejected |
| mysql2 | 5/5 rejected in the untrusted-certificate test | Configuration-dependent; see qualification below |
| Prisma ORM via PrismaPg | 5/5 rejected | 5/5 rejected |
| pgx | 5/5 rejected | 5/5 rejected |
| lib/pq | 5/5 rejected | 5/5 rejected |
| go-sql-driver/mysql, corrected test | 5/5 rejected | 5/5 rejected |

The Python supplementary drivers' M1/M3 verified observations were single attempts per scenario. The two primary Python clients had repeated verified tests. The table deliberately does not imply equal replication across all rows.

### 6.2 Error-message evidence

The inspected negative-test records provide concrete evidence of the rejection reasons:

- PostgreSQL JDBC rejected untrusted certificates and incorrect hostnames in the five-attempt M1 and M3 tests.
- MariaDB Connector/J reported certificate rejection in M1 and an explicit hostname-verification failure in M3.
- MySQL Connector/J reported an untrusted certificate path in M1 and a server-identity/SAN mismatch in M3.
- node-postgres reported a self-signed certificate error in M1 and `ERR_TLS_CERT_ALTNAME_INVALID` in M3.
- The corrected Go MySQL test reported `certificate signed by unknown authority` in M1 and that the certificate was valid for `localhost`, not `mismatch.invalid`, in M3.
- Prisma reported a self-signed certificate in M1 and an IP SAN mismatch between `127.0.0.2` and `127.0.0.1` in M3.
- Hibernate's negative-test CSV classified all ten M1/M3 attempts as TLS-specific expected rejections.

### 6.3 mysql2 hostname-test qualification

The mysql2 3.24.6 experiments produced different outcomes across three M3 test configurations:

- **IP-literal hostname, baseline test:** The client connected to `127.0.0.2` using a trusted CA and `rejectUnauthorized: true`. All five attempts connected, despite the certificate identifying `127.0.0.1`.
- **IP-literal hostname with `verifyIdentity: true`:** All five attempts also connected. This option therefore did not produce hostname-mismatch rejection in this test configuration.
- **Custom-stream hostname test:** The client used `mismatch.invalid` as the logical hostname while the custom TCP stream connected to `127.0.0.1`. The configuration supplied the trusted CA, `rejectUnauthorized: true` and `verifyIdentity: true`. All five attempts were rejected with an explicit certificate alternative-name mismatch error.

The custom-stream result provides evidence of hostname-mismatch rejection in that connection path. However, the two IP-literal tests demonstrate that hostname verification was not consistently observed across the tested configurations. The experiments do not establish the definitive cause of this difference.

Accordingly, mysql2 should be classified as demonstrating certificate-chain rejection in M1 and hostname-mismatch rejection in the custom-stream M3 test, with configuration-dependent and inconsistent M3 outcomes. It should not be described as uniformly verifying hostnames across all tested connection configurations.

### 6.4 Go negative-test verification

The Go negative tests provide repeated evidence of certificate-chain and hostname verification for all three tested drivers: pgx 5.13.0, lib/pq 1.12.3 and go-sql-driver/mysql 1.10.2.

Each driver rejected all five M1 attempts involving an untrusted certificate and all five M3 attempts involving a hostname mismatch. The recorded errors identify the verification failures:

- **pgx:** M1 reported `x509: certificate signed by unknown authority`; M3 reported that the certificate was valid for `localhost`, not `mismatch.invalid`.
- **lib/pq:** The dedicated repeated test reported the same certificate-authority error in M1 and hostname-mismatch error in M3. All ten attempts were classified as `tls_rejected` using Go's `tls.CertificateVerificationError` type.
- **go-sql-driver/mysql:** M1 reported `x509: certificate signed by unknown authority`; M3 reported that the certificate was valid for `localhost`, not `mismatch.invalid`.

For each driver, the results were therefore 5/5 TLS rejections in M1 and 5/5 in M3, with the rejection evidence tied to certificate-verification errors rather than ordinary connection failures.

The December 2 CSV files are the authoritative repeated-test evidence. An earlier lib/pq run through the shared test harness returned `invalid connection` and could not establish a TLS rejection; those rows are not counted as verification evidence. A Windows-path parsing problem also affected the earlier lib/pq test configuration. The dedicated test used a forward-slash certificate path and produced the confirmed repeated results reported here.

The initial Go MySQL negative-test CSV recorded successful connections in M1 and M3 because of a test-setup problem. It was superseded by the corrected test using `mysql.NewConnector(cfg)` and `sql.OpenDB(connector)`. The initial results are retained as test history and are not combined with the corrected outcomes.

## 7. Source-code and integration interpretation

Earlier source inspection of the installed Python clients found:

- pg8000's default SSL context set `check_hostname=False` and `verify_mode=CERT_NONE`.
- PyMySQL passed the supplied host as `server_hostname` when wrapping the socket, while identity verification was controlled by `ssl_verify_identity` and was not enabled in the tested default configuration.
- psycopg2's M3 test separated the TCP destination from the hostname used by the client; the default connection was accepted, while explicit verification rejected the mismatch.

These source observations support interpretation of the installed Python versions. They should not be generalized to every release.

The ORM integrations require separate interpretation:

- Hibernate ORM 7.4.17.Final used PostgreSQL JDBC 42.7.14 for TLS.
- Prisma ORM 7.10.1 used PrismaPg and node-postgres 8.23.1 for TLS.

The ORM tests demonstrate behavior through those integrations. They do not establish independent TLS stacks in Hibernate or Prisma.

## 8. Main findings and hypothesis assessment

The expanded measurements support several findings.

1. **Default encryption is inconsistent across the tested components.** Some components negotiated TLS by default, while others connected without TLS in their default positive matrices. MariaDB Connector/J, node-postgres, mysql2, Prisma through PrismaPg and go-sql-driver/mysql showed no TLS in their respective default positive tests.

2. **TLS negotiation does not by itself establish server authentication.** The Python default tests accepted untrusted certificates and incorrect hostnames even though the successful sessions negotiated TLS. The distinction between encryption and verification is therefore central to interpreting the results.

3. **Plaintext fallback was observed in the Python M0 tests.** Psycopg 3, MySQL Connector/Python, psycopg2 and pg8000 accepted plaintext connections under the tested default settings. PyMySQL M0 remains unmeasured.

4. **Explicit verification generally rejected the tested negative cases.** The cross-language and ORM negative-test records show rejection of untrusted certificates and hostname mismatches in the tested verified configurations, subject to the mysql2 qualification and the differing trial counts.

H1 proposed that at least one tested client would permit a successful connection without both certificate-chain and hostname verification.

**The observations support H1.** In the Python default tests, Psycopg 3 and MySQL Connector/Python each accepted M1 (an untrusted certificate) and M3 (a hostname mismatch) in all five trials for each scenario. These results demonstrate that the clients accepted connections without successfully enforcing certificate-chain trust and hostname identity checks, respectively. The supplementary observations for psycopg2, pg8000 and PyMySQL also recorded acceptance of M1 and M3, but each was based on a single attempt per scenario. In other language matrices, some drivers negotiated TLS by default, but TLS negotiation must not be interpreted as proof of certificate-chain or hostname verification. The separate negative tests provide evidence about behavior when verification is explicitly configured.

The conclusion is limited to the tested versions, configurations, environments and scenarios. It is not a claim that every release of a named driver has the same behavior.

## 9. Limitations and threats to validity

- The 15 components do not have uniform four-mode coverage.
- Trial counts vary substantially. The two primary Python clients have repeated trials across their main matrix; some supplementary Python M1-M3 tests and the early Java JDBC positive matrix have fewer repetitions.
- PyMySQL M0 was not measured because of an authentication blocker. It must not be classified as either a successful or failed TLS test.
- The initial Go MySQL negative-test CSV was superseded by a corrected test. Only the corrected CSV supports the final M1/M3 interpretation.
- mysql2's M3 outcome differed between the IP-literal and custom-stream hostname tests. This discrepancy must remain visible in the report.
- Hibernate and Prisma are ORM integrations through underlying drivers, not independent driver implementations.
- The results concern specific installed versions, local test environments and certificate configurations. They should not be generalized to every platform, server configuration or release.
- Successful TLS negotiation does not prove certificate-chain or hostname verification.
- Source-code inspection supports interpretation but does not replace runtime testing.
- The negative-test matrices do not provide uniform coverage of all modes for every component.
- The experiment evaluates connection establishment and TLS behavior; it does not establish the security of every aspect of database communication.

The mysql2 experiments used different hostname representations and connection paths. Although the custom-stream test produced hostname-mismatch rejection, the IP-literal tests did not. This limits the strength of any general claim about mysql2 hostname verification and warrants further investigation.

## 10. Thesis-ready interpretation

The expanded cross-language measurements show that default TLS behavior differs across the tested database client components. Several drivers negotiated TLS by default, while others established connections without TLS in their default positive tests. The Python measurements additionally showed that Psycopg 3, MySQL Connector/Python, psycopg2 and pg8000 accepted plaintext connections when TLS was unavailable under the tested default settings. PyMySQL's M0 behavior remains unmeasured because of an authentication blocker.

The results also demonstrate why transport encryption and server authentication must be treated as separate properties. A TLS session does not, by itself, establish that the server certificate chains to a trusted authority or that the certificate identifies the requested hostname. The Python default tests accepted untrusted certificates and hostname mismatches despite negotiating TLS. Across the broader set of tested components, explicit verification configurations generally rejected the M1 and M3 negative cases. The Go negative tests provide particularly consistent repeated evidence: pgx 5.13.0, lib/pq 1.12.3 and go-sql-driver/mysql 1.10.2 each rejected all five untrusted-certificate attempts and all five hostname-mismatch attempts under explicit verification configurations. These results demonstrate verified behavior when configured, not necessarily secure defaults. The mysql2 hostname tests are an important qualification: an earlier IP-literal configuration connected, whereas a later custom-stream test using a deliberately mismatched hostname rejected the connection.

The study covers 15 components, comprising 13 independent driver implementations and two ORM integrations. Hibernate used pgJDBC, and Prisma used PrismaPg with node-postgres. The ORM results therefore describe integration behavior rather than independent TLS implementations. Trial counts and scenario coverage also differ across candidates. The findings should consequently be interpreted as version-specific observations from a heterogeneous measurement matrix, not as a uniformly replicated ranking of all database drivers.

Overall, the evidence supports the conclusion that default encryption and authenticated server identity are distinct configuration and measurement questions. Users and developers should verify the actual certificate-chain and hostname-verification settings of the specific driver version and connection configuration they deploy.

## 11. Supporting evidence files

The following files contain the principal result matrices, summaries and raw observations. Paths are relative to the project directory unless otherwise stated.

### Main summaries and matrices

- `Results/master_results_matrix_corrected_20261122.md`
- `Results/additional_drivers_tls_findings.md`
- `Results/java_tls_matrix_summary_final_20261122.md`
- `Results/mariadb_connector_j_tls_summary_20261122.md`
- `Results/hibernate_postgres_tls_matrix_summary_20261122.md`
- `Results/javascript_tls_matrix_summary_20261122.md`
- `Results/prisma_postgres_tls_matrix_summary_20261122.md`
- `Results/go_tls_matrix_summary_20261122.md`

### Negative-test CSVs

- `Results/java_postgres_negative_tls_20261122_184334.csv`
- `Results/mariadb_untrusted_certificate_20261122_190127.csv`
- `Results/mariadb_wrong_hostname_20261122_185850.csv`
- `Results/mysql_connector_j_negative_tls_20261122_191911.csv`
- `Results/javascript_pg_negative_tls_20261122T183054Z.csv`
- `Bonus_Driver_Matrix/JavaScript/Results/javascript_mysql2_negative_tls_20261122T191424Z.csv`
- `Bonus_Driver_Matrix/JavaScript/Results/javascript_mysql2_m3_verify_identity_20261122T191705Z.csv`
- `Bonus_Driver_Matrix/JavaScript/Results/javascript_mysql2_m3_hostname_mismatch_20261122T192051Z.csv`
- `Results/go_negative_tls_20261202T124951Z.csv` (pgx repeated negative tests; lib/pq rows from this shared-harness run are inconclusive)
- `Results/go_libpq_negative_tls_20261202T131528Z.csv` (authoritative lib/pq repeated negative tests)
- `Results/go_mysql_negative_tls_20261202T124244Z.csv` (authoritative corrected Go MySQL repeated negative tests)
- `Results/go_negative_tls_20261122T201509Z.csv` (historical Go negative-test run; do not use its lib/pq rows as confirmed TLS rejections)
- `Results/go_mysql_negative_tls_20261122T202416Z.csv` (earlier corrected Go MySQL test; superseded by the December 2 run)
- `Results/hibernate_postgres_negative_tls_20261122_214803.csv`
- `Results/prisma_postgres_negative_tls_20261122T193710Z.csv`

### Earlier Python findings and supplementary evidence

- `Results/rq1_final_findings.md` (preserved earlier Python-only snapshot)
- `Results/additional_drivers_tls_findings.md`
- `Results/master_results_matrix_corrected_20261122.md`

The master matrix is a navigation and synthesis document. Raw CSV observations and the corresponding test scripts remain the primary experimental evidence.

---

## 12. RQ3: Performance Impact of TLS in Database Client Drivers

### 12.1 Research question and experimental scope

RQ3 investigates how verified TLS affects fresh-connection establishment and query latency compared with plaintext and encrypted-only connections.

The performance experiment evaluated two client/database pairs:

- Psycopg 3.3.9 with PostgreSQL 15.
- MySQL Connector/Python 26.10.0 with MySQL 8.0.

Each pair was evaluated under three connection modes: plaintext, encrypted-only TLS, and verified TLS. The databases ran locally in Docker and used a synthetic dataset containing 10,000 customers and 50,000 orders.

Five independent runs were conducted for each driver and connection mode. Each run included 100 warmup operations and 1,000 measured operations per benchmark condition. The query benchmark covered `SELECT 1`, an indexed customer lookup, and a customer-orders join.

This produced 30,000 measured fresh-connection attempts and 90,000 measured query executions, excluding warmup operations.

### 12.2 Measurement methodology

Fresh-connection latency measured the time taken by the client connection operation to return. Connection setup was measured separately from query execution.

Query latency measured query execution and result fetching on an already established connection. It therefore excludes fresh-connection establishment.

For PostgreSQL, the three modes used `sslmode=disable`, `sslmode=require`, and `sslmode=verify-full` with the test CA certificate, respectively.

For MySQL, plaintext disabled TLS, encrypted-only enabled TLS without certificate or identity verification, and verified TLS enabled both certificate and identity verification.

TLS metadata was checked in the benchmark results: plaintext observations did not negotiate TLS, while encrypted-only and verified-TLS observations negotiated TLS 1.3.

### 12.3 Fresh-connection latency results

The median of the five run-level medians was:

| Client/database pair | Plaintext | Encrypted-only TLS | Verified TLS |
|---|---:|---:|---:|
| Psycopg 3 / PostgreSQL | 25.47 ms | 76.54 ms | 79.50 ms |
| MySQL Connector/Python / MySQL | 14.98 ms | 26.70 ms | 26.45 ms |

Relative to plaintext, the paired run-level median connection-latency overheads were:

| Client/database pair | Encrypted-only TLS | Verified TLS |
|---|---:|---:|
| Psycopg 3 / PostgreSQL | +200.28% | +212.08% |
| MySQL Connector/Python / MySQL | +78.13% | +76.64% |

The corresponding 95% bootstrap confidence intervals for the connection overhead estimates were:

| Client/database pair | Encrypted-only TLS | Verified TLS |
|---|---:|---:|
| Psycopg 3 / PostgreSQL | +198.53% to +201.78% | +209.73% to +213.22% |
| MySQL Connector/Python / MySQL | +75.42% to +80.58% | +74.92% to +78.97% |

Both tested clients exhibited substantially higher fresh-connection latency under TLS than under plaintext. The difference between encrypted-only and verified TLS was comparatively small relative to the overall difference between plaintext and TLS. These observations do not isolate the precise computational cost of certificate verification.

### 12.4 Established-connection query latency

The median percentage differences relative to plaintext, calculated from paired run-level medians, were:

| Client/database pair | Query type | Encrypted-only TLS | Verified TLS |
|---|---|---:|---:|
| MySQL Connector/Python / MySQL | Indexed lookup | +11.51% | +7.42% |
| MySQL Connector/Python / MySQL | Join lookup | +10.32% | +4.03% |
| MySQL Connector/Python / MySQL | Simple query | +11.26% | +9.07% |
| Psycopg 3 / PostgreSQL | Indexed lookup | +15.15% | +12.74% |
| Psycopg 3 / PostgreSQL | Join lookup | +39.22% | +13.58% |
| Psycopg 3 / PostgreSQL | Simple query | +16.03% | +33.21% |

These results are less consistent than the fresh-connection results. The estimated overhead varied by database, query type, and TLS mode. In particular, the PostgreSQL join and simple-query measurements showed considerable variation across runs.

Of the twelve query comparisons, six had 95% bootstrap confidence intervals that included zero, while six had intervals entirely above zero. Several PostgreSQL intervals were particularly wide, indicating substantial uncertainty in those run-level estimates.

The query measurements concern established connections only. They do not include the cost of opening a new connection for each query.

### 12.5 Hypothesis assessment

The observed results support H3 for the two tested client/database pairs: verified TLS had higher median fresh-connection latency than plaintext in both cases.

The query measurements do not establish a consistent additional query-latency penalty caused specifically by certificate verification. The observed query effects were smaller and less consistent than the fresh-connection effects.

These findings should not be generalized to all database drivers or deployment environments.

### 12.6 Limitations

The performance experiment has several limitations:

1. Only two client/database pairs were evaluated.
2. Five independent runs provide a limited basis for estimating between-run variability. The bootstrap confidence intervals are exploratory.
3. Both databases ran locally in Docker on the same host; production network and infrastructure conditions may differ.
4. The dataset and query workload were synthetic and represent only a limited set of database operations.
5. Query timing excluded connection establishment and therefore does not represent workloads that open a new connection for every query.
6. The results are specific to the tested client, database, configuration, and environment versions.

### 12.7 Supporting evidence

The following files contain the performance experiment's data, analysis, and findings:

- `Results/RQ3_performance_findings.txt` - performance findings and interpretation.
- `Results/benchmark_connection_results.csv` — measured fresh-connection observations.
- `Results/benchmark_query_results.csv` — measured query observations.
- `Results/connection_run_summaries.csv` — run-level connection summaries.
- `Results/query_run_summaries.csv` — run-level query summaries.
- `Results/tls_overhead_summary.csv` — paired overhead estimates and bootstrap confidence intervals.
- `Tests/benchmark_tls.py` — benchmark implementation.
- `Tests/analyze_benchmarks.py` — analysis implementation.

The RQ3 results complement the cross-language RQ1 findings: TLS negotiation and verification behavior describe security properties, while the performance experiment measures the latency associated with different connection modes in two selected client/database pairs.
