# Encrypted but Unverified?
## A Measurement Study of TLS Defaults in Database Client Drivers

This repository contains research code, test configurations, synthetic datasets, and experimental results for a measurement study of TLS encryption and server-identity verification in database drivers and ORM integrations.

## Security properties studied

The experiments distinguish:
1. TLS encryption: whether the connection is encrypted.
2. Certificate-chain validation: whether the server certificate chains to a trusted certificate authority.
3. Hostname verification: whether the certificate identity matches the hostname used by the client.

An encrypted connection does not necessarily mean that the server's identity has been verified.

## Repository structure

- `Tests/` — Python experiment, verification, and analysis scripts.
- `Bonus_Driver_Matrix/Go/` — Go driver TLS experiments.
- `Bonus_Driver_Matrix/Java/` — Java JDBC, MariaDB Connector/J, and Hibernate experiments.
- `Bonus_Driver_Matrix/JavaScript/` — JavaScript driver and Prisma experiments.
- `Certificates/` — public test certificates and certificate support files; private keys are excluded.
- `Database/` — synthetic dataset generator, CSV fixtures, loading scripts, and schemas.
- `Results/` — selected raw result captures, benchmark data, summaries, and research reports.
- `requirements.txt` — Python dependencies.
- `setup-example.ps1` — example PowerShell configuration.

## Experimental scenarios

- M0: plaintext connection without TLS.
- M1: TLS with an untrusted certificate.
- M2: TLS with a trusted certificate and matching hostname.
- M3: TLS with a trusted certificate but an incorrect hostname.

Successful TLS negotiation alone does not establish that certificate-chain validation and hostname verification were enforced.

## Tested components and scope

The experiments cover database drivers and ORM integrations across Python, Java, JavaScript, and Go. They include default-configuration behavior, explicit verification scenarios, negative TLS tests, and performance measurements.

The documentation audit and performance benchmark focus on Psycopg 3 and MySQL Connector/Python. Consult the reports in `Results/` for tested versions, component inventories, and detailed findings.

## Requirements

Depending on the experiment, you may need:

- Python and the packages in `requirements.txt`.
- Docker Engine or Docker Desktop with Docker Compose.
- A JDK and Maven for Java experiments.
- Node.js and npm for JavaScript experiments.
- Go for Go experiments.
- PowerShell for the supplied Windows commands.

Use the versions recorded in the experiment reports when reproducing the measurements.

## Python setup

From the repository root, create a virtual environment and install dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Run experiment scripts using the virtual environment's Python executable. The `.venv/` directory is excluded from version control.

## Local database credentials

Some local test scripts use the disposable credentials `tester`, `testpass`, and `testdb`. These are for the local research database environment only. Do not reuse them for production systems.

## Synthetic datasets

The CSV fixtures in `Database/` are synthetic research data. They are provided for reproducible local experiments and do not represent real customer records.

## Results and interpretation

The `Results/` directory contains selected experimental captures, benchmark observations, analysis summaries, and research reports. Refer to the individual reports for methodology, versions, limitations, and interpretation.

The results describe the tested configurations and software versions. They should not be interpreted as guarantees about every version or deployment of a database driver.

## Security notes

- Private keys, local virtual environments, dependency directories, and generated build artifacts are excluded.
- The certificates in this repository are for controlled testing, not production trust configuration.
- Do not use the test credentials or certificates in production.

## Reproducibility

Run experiments only in a controlled local environment. Review each script and its configuration before execution, and start the required database services before running tests.

## License and citation

See the repository's license and research documentation for reuse and citation information.