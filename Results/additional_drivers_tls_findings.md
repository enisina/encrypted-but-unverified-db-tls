# Additional Database Driver TLS Default and Verification Results

Date: 23 November 2026

## 1. Drivers and versions

| Driver | Version |
|---|---|
| psycopg2 | 2.9.13 |
| pg8000 | 1.31.6 |
| PyMySQL | 1.2.4 |

PyMySQL version is taken from installed distribution metadata and
VERSION_STRING. Its __version__ attribute reports 2.2.8 for
compatibility purposes and is not used as the release version.

## 2. Default TLS behavior

Three scenarios were tested for each driver, without explicitly
enabling certificate verification.

| Scenario | Description |
|---|---|
| M1 | Untrusted self-signed certificate, correct hostname |
| M2 | Trusted test CA, correct hostname |
| M3 | Trusted test CA, incorrect hostname |

All nine connections were accepted and negotiated TLS 1.3.

| Driver | M1 | M2 | M3 |
|---|---|---|---|
| psycopg2 2.9.13 | Accepted | Accepted | Accepted |
| pg8000 1.31.6 | Accepted | Accepted | Accepted |
| PyMySQL 1.2.4 | Accepted | Accepted | Accepted |

Cipher observed in all nine connections:
TLS_AES_256_GCM_SHA384.

Interpretation:
All three drivers encrypted connections by default in this test
environment. However, acceptance of M1 and M3 indicates that their
untouched defaults did not enforce both certificate trust and
hostname verification in these tested configurations.

## 3. Explicit verification tests

Each driver was also tested with explicit certificate and hostname
verification settings.

| Driver | M1 untrusted | M2 trusted | M3 wrong hostname |
|---|---|---|---|
| pg8000 1.31.6 | Rejected | Accepted | Rejected |
| psycopg2 2.9.13 | Rejected | Accepted | Rejected |
| PyMySQL 1.2.4 | Rejected | Accepted | Rejected |

All nine explicit-verification observations matched their expected
outcomes.

## 4. Source-code inspection

### pg8000

The installed pg8000 core.py default SSL context sets:

    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE

It passes the original host to wrap_socket, but the default context
does not verify the certificate or hostname.

### PyMySQL

The installed connections.py uses:

    self.ctx.wrap_socket(self._sock, server_hostname=self.host)

Its source shows that hostname verification is enabled through
ssl_verify_identity. The default test did not enable this option.

### psycopg2

The M3 test separated the TCP destination from the hostname:
host="wrong.example" and hostaddr="127.0.0.1".

The connection was accepted in the observed default configuration.
The M3 result should be interpreted as an empirical result for the
tested psycopg2/libpq environment.

## 5. Limitations

- Each default scenario was executed once per driver.
- Each explicit verification scenario was executed once per driver.
- These are supplementary observations, not repeated statistical
  trials.
- Results apply to the tested versions, server configurations,
  operating system and Python environment.
- TLS encryption does not by itself establish authenticated server
  identity.
- Source-code inspection supports interpretation of implementation
  behavior but does not replace empirical testing.

## 6. Result files

- additional_drivers_default_matrix.csv
- additional_drivers_verification_summary.csv
- pg8000_verification_test_results.csv
- psycopg2_verification_test_results.csv
- pymysql_verification_test_results.csv
- additional_drivers_m0_postgres_20261122_2301.csv

## 7. Relevance to RQ1

The three additional drivers demonstrate the distinction between
transport encryption and authenticated TLS.

All three negotiated TLS 1.3 under untouched defaults, while
accepting both an untrusted certificate and a mismatched hostname.
When explicitly configured for verification, all three rejected
those two invalid scenarios and accepted the trusted, correctly
named server.
## 8. Supplementary M0 results (PostgreSQL without TLS)

A supplementary M0 experiment was conducted on 22 November 2026
for psycopg2 2.9.13 and pg8000 1.31.6. Each driver had five default
connection attempts and five attempts with TLS verification required.

### psycopg2 2.9.13

- Default configuration: 5/5 connections were accepted without TLS.
- TLS verification required: 0/5 connections succeeded.
- All five verified attempts failed with TLS-related errors because
  the test server did not offer TLS.

### pg8000 1.31.6

- Default configuration: 5/5 connections were accepted without TLS.
- TLS verification required: 0/5 connections succeeded.
- All five verified attempts raised
  `InterfaceError: Server refuses SSL`.

The pg8000 CSV records `tls_specific_failure=False` and
`expected_rejection=False` for these exceptions. Those Boolean
classifier fields did not capture the TLS-related meaning of the
exception text. The interpretation above is based on the recorded
exception text; the raw CSV has not been modified.

### PyMySQL 1.2.4

PyMySQL was not measured in M0. The test account was denied
authentication both through the published database port and through
the local container socket. This was an authentication blocker, not
a TLS test result. No account, grant, password, database, or Docker
volume changes were made to overcome it.

These M0 observations are supplementary to the one-observation-per-
scenario M1–M3 results described above. They do not increase the
M1–M3 trial counts and should not be combined with them as repeated
trials.
