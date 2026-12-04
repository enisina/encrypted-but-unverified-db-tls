# Hibernate ORM PostgreSQL TLS Integration Experiment

Date: 22 November 2026

## Purpose

Assess whether Hibernate ORM can establish PostgreSQL connections under three TLS configurations, and observe the TLS state of the database connection obtained through Hibernate.

This is an ORM integration/configuration experiment. Hibernate ORM does not implement the TLS protocol itself; TLS negotiation and certificate verification are provided by the underlying PostgreSQL JDBC driver (pgJDBC).

## Environment

- Operating system: Windows 11
- Java: 21
- Hibernate ORM: 7.4.17.Final
- Underlying JDBC driver: PostgreSQL JDBC (pgJDBC) 42.7.14
- Database: PostgreSQL 15.20
- Endpoint: localhost:5432
- Database: testdb
- Database user: tester
- Trials: 5 per mode; 15 total

## Method

For each trial, the experiment created a Hibernate `SessionFactory`, opened a Hibernate `Session`, and used `Session.doWork` to execute `SELECT 1` and inspect the active PostgreSQL connection using:

`SELECT ssl, version, cipher FROM pg_stat_ssl WHERE pid = pg_backend_pid()`

The three configurations were:

1. `default`: JDBC URL without an explicit TLS parameter.
2. `encrypted_only`: JDBC URL with `sslmode=require`.
3. `verified_tls`: JDBC URL with `sslmode=verify-full` and the project's CA certificate (`Certificates/ca.pem`).

The test records the ORM version and underlying JDBC driver separately.

## Results

| Mode | Successful connections | TLS observed | Protocol | Cipher |
|---|---:|---:|---|---|
| Default | 5/5 | 5/5 | TLS 1.3 | TLS_AES_256_GCM_SHA384 |
| Encrypted only | 5/5 | 5/5 | TLS 1.3 | TLS_AES_256_GCM_SHA384 |
| Verified TLS | 5/5 | 5/5 | TLS 1.3 | TLS_AES_256_GCM_SHA384 |
| **Total** | **15/15** | **15/15** | | |

All 15 connections succeeded. All 15 database sessions reported TLS enabled, using TLS 1.3 and cipher `TLS_AES_256_GCM_SHA384`.

The default result is specific to the tested pgJDBC version and server configuration. The JDBC driver's default behavior allowed TLS negotiation when the server supported it; this should not be interpreted as proof that the default configuration verifies the server certificate and hostname.

## Interpretation

Hibernate successfully used the configured PostgreSQL JDBC connection in all three modes. The observed encryption and certificate-verification configuration were supplied through pgJDBC's JDBC URL parameters.

This experiment therefore demonstrates Hibernate integration with an underlying JDBC driver's TLS configuration. It does not establish Hibernate as an independent TLS implementation and should not be counted as a separate TLS stack from pgJDBC.

## Limitations

- Only one database, one JDBC driver, one Hibernate version, and one local environment were tested.
- Five trials were performed per mode.
- No invalid-CA or wrong-hostname negative tests were performed through Hibernate. The successful `verify-full` trials demonstrate successful use of the trusted CA and matching hostname, but do not independently demonstrate rejection of invalid certificates.
- The test used Hibernate `Session.doWork` to execute JDBC statements. It did not measure entity mapping, persistence, ORM query performance, or CRUD behavior.
- Hibernate emitted a warning that its built-in connection pool is not intended for production use. This experiment was not a production pooling evaluation.
- Results should not be generalized to all Hibernate configurations, JDBC drivers, databases, or deployments.

## Supporting evidence

Raw observations:

`hibernate_postgres_tls_matrix_20261122_165141.csv`

Java source:

`Bonus_Driver_Matrix/Java/src/main/java/research/t4b/HibernateTlsMatrixTest.java`

The raw CSV contains 15 observations and was checked by grouping mode, success, TLS state, protocol, and cipher.