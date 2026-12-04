# MariaDB Connector/J TLS Matrix — 22 November 2026

## Objective
Measure connection success and negotiated TLS behavior for MariaDB Connector/J against the dedicated MariaDB 11.4 test server.

## Environment
- Driver: MariaDB Connector/J 3.5.11
- Database server: MariaDB 11.4.13
- Java: 21
- Platform: Windows 11
- Database: `t4b_bonus`
- Connection endpoint: `localhost:33311`
- Certificate: project test CA and server certificate
- Trials: 5 per mode, 15 total

## Results

| Mode | Successful connections | TLS negotiated | Protocol | Cipher |
|---|---:|---|---|---|
| default | 5/5 | No | — | — |
| encrypted_only | 5/5 | Yes, 5/5 | TLS 1.3 | TLS_AES_256_GCM_SHA384 |
| verified_tls | 5/5 | Yes, 5/5 | TLS 1.3 | TLS_AES_256_GCM_SHA384 |

Total observations: 15  
Successful connections: 15  
Failed connections: 0

## Interpretation
In this tested configuration, MariaDB Connector/J 3.5.11 established connections without TLS when no TLS mode was explicitly configured. Both the `trust` mode (encrypted-only) and `verify-full` mode (certificate and hostname verification configured using the project CA) negotiated TLS 1.3 successfully in all five trials.

The results demonstrate different default and explicitly configured TLS behavior. Successful `verify-full` connections are consistent with the configured certificate and hostname being accepted.

## Limitations
- Five trials per mode provide a small, environment-specific measurement.
- The experiment used one MariaDB server version, one Connector/J version, and one local certificate configuration.
- No negative tests with an untrusted CA or mismatched hostname were included in this matrix. Therefore, this experiment alone does not establish rejection behavior for invalid certificates or hostnames.
- The `trust` mode is an encryption-only condition; it must not be interpreted as certificate verification.
- Results should not be generalized to all MariaDB Connector/J versions or deployments.

## Raw data
`mariadb_connector_j_tls_20261122_163916.csv`

