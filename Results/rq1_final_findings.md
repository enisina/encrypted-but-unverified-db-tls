# RQ1 Final Findings: TLS Defaults in Database Client Drivers

**Project:** Encrypted but Unverified? A Measurement Study of TLS Defaults in Database Client Drivers and ORMs

**Date:** 21 November 2026

## 1. Research question

RQ1 investigates whether selected database client drivers establish encrypted connections by default, validate the server certificate chain, and reject connections when the server hostname does not match the certificate.

The experiment distinguishes three properties:

- Transport encryption: whether the connection uses TLS.
- Certificate-chain validation: whether the server certificate chains to a trusted CA.
- Hostname verification: whether the certificate identifies the requested server hostname.

These properties are related but are not interchangeable.

## 2. Tested drivers and versions

| Driver | Version | Default trials per M1-M3 scenario |
|---|---:|---:|
| Psycopg 3 | 3.3.9 | 5 |
| MySQL Connector/Python | 26.10.0 | 5 |
| psycopg2 | 2.9.13 | 1 |
| pg8000 | 1.31.6 | 1 |
| PyMySQL | 1.2.4 | 1 |

The three additional drivers were supplementary measurements. Their results are not based on five repeated trials.

PyMySQL's release version is reported as 1.2.4 using installed distribution metadata and VERSION_STRING. Its __version__ attribute reports 2.2.8 for compatibility purposes.

## 3. Experimental scenarios

| Scenario | Description | Expected secure verification behavior |
|---|---|---|
| M0 | TLS unavailable | Reject when TLS is required |
| M1 | Untrusted self-signed certificate, correct hostname | Reject |
| M2 | Trusted test CA, correct hostname | Accept |
| M3 | Trusted test CA, incorrect hostname | Reject |

M0 was tested only for Psycopg 3 and MySQL Connector/Python. M1-M3 were tested for all five drivers.

## 4. Default TLS results

| Driver | M0 | M1 | M2 | M3 |
|---|---|---|---|---|
| Psycopg 3.3.9 | Plaintext accepted, 5/5 | Accepted, 5/5 | Accepted, 5/5 | Accepted, 5/5 |
| MySQL Connector/Python 26.10.0 | Plaintext accepted, 5/5 | Accepted, 5/5 | Accepted, 5/5 | Accepted, 5/5 |
| psycopg2 2.9.13 | Not tested | Accepted, 1/1 | Accepted, 1/1 | Accepted, 1/1 |
| pg8000 1.31.6 | Not tested | Accepted, 1/1 | Accepted, 1/1 | Accepted, 1/1 |
| PyMySQL 1.2.4 | Not tested | Accepted, 1/1 | Accepted, 1/1 | Accepted, 1/1 |

All successful M1-M3 connections negotiated TLS 1.3.

The three additional drivers negotiated TLS_AES_256_GCM_SHA384 in all nine default observations. The original drivers also negotiated TLS 1.3 in their successful M1-M3 default observations.

### Default observation counts

- M1-M3: 39 observations across five drivers.
- Original two drivers: 30 observations, five trials per scenario.
- Additional three drivers: 9 observations, one per scenario.
- M0: 20 observations, limited to the original two drivers.

For M0, both original drivers connected successfully without TLS in all five default trials. This demonstrates plaintext fallback in the tested environment.

## 5. Explicit verification results

| Driver | M0 | M1 | M2 | M3 |
|---|---|---|---|---|
| Psycopg 3.3.9 | Rejected, 5/5 | Rejected, 5/5 | Accepted, 5/5 | Rejected, 5/5 |
| MySQL Connector/Python 26.10.0 | Rejected, 5/5 | Rejected, 5/5 | Accepted, 5/5 | Rejected, 5/5 |
| psycopg2 2.9.13 | Not tested | Rejected, 1/1 | Accepted, 1/1 | Rejected, 1/1 |
| pg8000 1.31.6 | Not tested | Rejected, 1/1 | Accepted, 1/1 | Rejected, 1/1 |
| PyMySQL 1.2.4 | Not tested | Rejected, 1/1 | Accepted, 1/1 | Rejected, 1/1 |

All 39 M1-M3 explicit-verification observations matched their expected outcomes. The original two drivers also rejected all ten M0 attempts when configured for verification.

## 6. Source-code inspection

### pg8000

Inspection of the installed pg8000 core.py showed that its default SSL context sets:

    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE

The original hostname is passed to wrap_socket, but the default context does not perform certificate or hostname verification.

### PyMySQL

Inspection of the installed connections.py showed that the supplied host is passed as server_hostname when wrapping the socket.

The source also showed that identity verification is controlled through ssl_verify_identity. The tested default configuration did not enable this option.

### psycopg2

The M3 experiment used host="wrong.example" and hostaddr="127.0.0.1" to separate the TCP destination from the hostname used by the database client.

The default connection was accepted, while the explicit verification test rejected the hostname mismatch.

These source observations support interpretation of the empirical results for the installed versions.

## 7. Main findings

Four findings emerge from the measurements.

1. **Plaintext fallback:** Psycopg 3 and MySQL Connector/Python connected successfully without TLS when the server did not offer TLS, under the tested default settings.

2. **Certificate-chain validation:** All five drivers accepted an untrusted self-signed certificate in M1 under their tested default settings.

3. **Hostname verification:** All five drivers accepted a trusted certificate with an incorrect hostname in M3 under their tested default settings.

4. **Explicit verification:** All five drivers rejected M1 and M3 and accepted M2 when configured with certificate and hostname verification.

The results demonstrate that transport encryption alone does not establish authenticated server identity.

## 8. Hypothesis assessment

H1 proposed that at least one tested client would permit a successful connection without both certificate-chain and hostname verification.

**The observations support H1.** All five tested drivers accepted both the untrusted-certificate scenario and the incorrect-hostname scenario under their tested default settings.

The conclusion is limited to the tested driver versions, configurations and laboratory environment.

## 9. Limitations

- The original two drivers were tested five times per scenario.
- Each additional driver was tested once per scenario.
- M0 was not tested for psycopg2, pg8000 or PyMySQL.
- The results concern specific installed versions and the tested server configurations.
- The additional drivers are supplementary empirical observations, not repeated statistical trials.
- Source-code inspection supports interpretation but does not replace experimental validation.
- These findings should not be generalized to all versions, platforms, server configurations or database clients.
- The experiment evaluates connection establishment and TLS verification behavior; it does not establish the security of every aspect of database communication.

## 10. Thesis-ready interpretation

The measurements revealed a distinction between transport encryption and server authentication across the five tested database client drivers. Under default connection settings, all five drivers accepted connections to servers presenting an untrusted self-signed certificate and also accepted a trusted certificate whose hostname did not match the requested hostname. Successful connections in these scenarios negotiated TLS 1.3. Additionally, Psycopg 3 and MySQL Connector/Python successfully established plaintext connections when TLS was unavailable, demonstrating that their tested default configurations permitted fallback to unencrypted transport.

In contrast, explicitly enabling certificate and hostname verification resulted in rejection of untrusted certificates and hostname mismatches across all five drivers, while connections to the trusted certificate with the correct hostname succeeded. These findings support the hypothesis that successful connection establishment under default settings does not necessarily establish authenticated server identity.

The additional three drivers were tested once per scenario, whereas the original two drivers were tested five times per scenario. Consequently, the supplementary observations should be interpreted as evidence of observed behavior rather than as repeated-trial estimates.

## 11. Supporting result files

The following files contain the underlying observations and summaries:

- Results/tls_matrix_results.csv
- Results/additional_drivers_default_matrix.csv
- Results/additional_drivers_verification_summary.csv
- Results/pg8000_verification_test_results.csv
- Results/psycopg2_verification_test_results.csv
- Results/pymysql_verification_test_results.csv
- Results/rq1_five_driver_default_comparison.csv
- Results/rq1_five_driver_verified_comparison.csv
- Results/rq1_m0_plaintext_results.csv
- Results/additional_drivers_tls_findings.md
