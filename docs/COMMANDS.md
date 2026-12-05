# Command history and reproducibility reference

Repository: `https://github.com/enisina/encrypted-but-unverified-db-tls`

Local working copy: `C:\Users\EniSina\Desktop\T4B-GitHub-Compare`\
Original research workspace:
`C:\Users\EniSina\Desktop\T4B-Measurement`

## Evidence and scope

This revision incorporates the uploaded `project-commands-filtered.txt`,
generated from the Windows PowerShell PSReadLine history. The uploaded
filtered file contains 3,471 source lines and points back to line
numbers in `powershell-history-export.txt`.

-   Commands below that carry a **history line** reference were present
    in the uploaded filtered history.
-   Repeated commands are grouped or shown once where repetition adds no
    value.
-   Multiline commands are normalized for readability; PowerShell
    continuation prompts (`>>`) are not part of the command.
-   Some matches in the filtered file are fragments of multiline
    scripts, documentation text, or output, not independently executable
    commands. They are not presented as standalone commands.
-   The uploaded file is a keyword-filtered extract, not the complete
    raw PSReadLine history. Commands that did not match its filter may
    be absent.
-   The original full history file was not uploaded, so this document
    cannot claim to contain every command executed.

**Security sanitization:** The history contained local database password
arguments. They are replaced below with placeholders such as
`<DB_PASSWORD>` and `<ROOT_PASSWORD>`. An unrelated command that downloaded and immediately executed a
third-party PowerShell script was omitted from the project command
reference; do not run remote scripts with `irm ... | iex` unless you
have independently inspected and trust the source.

## 1. Environment and toolchain checks

History examples:

``` powershell
python -h
python --version
.\.venv\Scripts\python.exe --version
java -version
javac -version
node --version
npm.cmd --version
go version
git --version
docker version
docker compose version
```

## 2. Python environment and dependencies

The history shows a project virtual environment and
installation/verification of database drivers and supporting packages.

``` powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install psycopg
.\.venv\Scripts\python.exe -m pip install "psycopg[binary]" mysql-connector-python
.\.venv\Scripts\python.exe -m pip install psycopg2-binary
.\.venv\Scripts\python.exe -m pip install psycopg2-binary==2.9.13 pg8000==1.31.6 PyMySQL==1.2.4
.\.venv\Scripts\python.exe -m pip install cryptography
.\.venv\Scripts\python.exe -m pip freeze > requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pip show PyMySQL
.\.venv\Scripts\python.exe -m pip show -f PyMySQL
```

Package/import and interpreter checks included:

``` powershell
python -c "import sys; print(sys.executable)"
.\.venv\Scripts\python.exe -c "import psycopg; print('Psycopg version:', psycopg.__version__)"
.\.venv\Scripts\python.exe -c "import psycopg, mysql.connector; print('Psycopg:', psycopg.__version__); print('MySQL Connector/Python:', mysql.connector.__version__)"
.\.venv\Scripts\python.exe -c "import cryptography; print('cryptography version:', cryptography.__version__)"
```

The history also contains version/index checks for `psycopg2-binary`,
`pg8000`, and `PyMySQL` using `pip index versions`, plus package
metadata/hash diagnostics for PyMySQL. These were troubleshooting
investigations rather than experiment execution.

## 3. Docker and database services

### 3.1 Start and inspect Compose services

``` powershell
docker ps
docker ps -a
docker compose config
docker compose config --quiet
docker compose up -d
docker compose up -d postgres
docker compose up -d mysql
docker compose up -d postgres mysql
docker compose ps
docker compose ps -a
docker compose ps postgres
docker compose ps mysql
docker compose logs --tail=40 postgres
docker compose logs --tail=50 mysql
docker compose stop mysql
docker compose start
docker compose restart postgres
docker compose restart mysql
docker compose up -d --force-recreate postgres
docker compose up -d --force-recreate mysql
docker compose up -d --no-deps postgres
docker compose up -d --no-deps mysql
docker compose exec postgres pg_isready -U tester -d testdb
```

### 3.2 Inspect containers, images, mounts, and runtime

``` powershell
docker inspect t4b-postgres --format '{{json .Config.Entrypoint}} {{json .Config.Cmd}}'
docker inspect t4b-postgres --format '{{json .Mounts}}'
docker inspect t4b-mysql --format '{{json .Mounts}}'
docker inspect t4b-postgres t4b-mysql --format '{{.Name}} | {{.Config.Image}}'
docker image inspect postgres:16 --format '{{.Os}}/{{.Architecture}}'
docker image inspect postgres:17 --format '{{.Os}}/{{.Architecture}}'
docker image inspect mysql:8.4 --format '{{.Id}} | {{.Os}}/{{.Architecture}}'
docker image ls --digests mysql
docker image history mysql:8.4 --no-trunc
docker info --format '{{.OSType}} {{.Architecture}}'
docker system df
docker volume ls
docker compose config --services
```

The history records image compatibility troubleshooting with PostgreSQL
15/16/17, MySQL 8.0/8.4, Alpine, and Debian images. Examples:

``` powershell
docker pull --platform linux/amd64 postgres:16
docker pull --platform linux/amd64 postgres:17
docker pull --platform linux/amd64 postgres:15-bookworm
docker pull --platform linux/amd64 mysql:8.4
docker pull --platform linux/amd64 mysql:8.4-oracle
docker pull --platform linux/amd64 mysql:8.0
docker run --rm alpine:3.22 echo ALPINE_OK
docker run --rm --entrypoint /bin/sh debian:bookworm-slim -c "echo DEBIAN_OK"
```

Some image-shell probes used `docker run --rm ...` with `/bin/sh` or
`/bin/bash` and an `echo` marker to establish whether an image could
start.

### 3.3 Database connectivity and TLS status

PostgreSQL checks:

``` powershell
docker compose exec postgres psql -U tester -d testdb -c "SHOW ssl;"
docker compose exec postgres psql -U tester -d testdb -c "SHOW ssl_cert_file;"
docker compose exec postgres psql -U tester -d testdb -c "SELECT current_database();"
docker compose exec postgres psql -U tester -d testdb -c "SELECT ssl, version, cipher FROM pg_stat_ssl WHERE pid = pg_backend_pid();"
docker compose exec postgres psql -U tester -d testdb -c "SELECT name, setting, source FROM pg_settings WHERE name = 'ssl_cert_file';"
docker compose exec postgres psql -U tester -d postgres -c "\l"
docker compose exec postgres psql -U tester -d testdb -c "\dt"
```

MySQL checks (passwords redacted):

``` powershell
docker compose exec mysql mysql --protocol=TCP -h 127.0.0.1 -P 3306 -u tester -p<DB_PASSWORD> testdb -e "SELECT DATABASE(); SHOW SESSION STATUS LIKE 'Ssl_cipher';"
docker compose exec mysql mysql -u tester -p<DB_PASSWORD> -D testdb -e "SHOW VARIABLES LIKE 'have_ssl';"
docker compose exec mysql mysql -u tester -p<DB_PASSWORD> -D testdb -e "SHOW VARIABLES LIKE 'ssl_cert';"
docker compose exec mysql mysql -u tester -p<DB_PASSWORD> -D testdb -e "SHOW TABLES;"
docker compose exec mysql mysqladmin -u tester -p<DB_PASSWORD> ping
```

The command history includes creating the test database and checking it:

``` powershell
docker compose exec postgres createdb -U tester testdb
docker compose exec postgres psql -U tester -d testdb -c "SELECT current_database();"
```

### 3.4 Database configuration troubleshooting

The history includes editing and validating `docker-compose.yml`,
inspecting service logs, and querying server TLS configuration. A
PostgreSQL test configuration was changed and reloaded during a
negative-certificate experiment:

``` powershell
docker compose exec postgres psql -U tester -d testdb -c "ALTER SYSTEM SET ssl_cert_file = '/var/lib/postgresql/data/untrusted.crt';"
docker compose exec postgres psql -U tester -d testdb -c "SELECT pg_reload_conf();"
docker compose exec postgres psql -U tester -d testdb -c "SHOW ssl_cert_file;"
docker compose config --quiet
docker compose up -d --no-deps postgres
```

A backup of the Compose file was made before an edit and restored
afterwards:

``` powershell
Copy-Item .\docker-compose.yml .\docker-compose.yml.backup
Get-Item .\docker-compose.yml.backup | Select-Object Name, Length
notepad .\docker-compose.yml
Copy-Item .\docker-compose.yml.backup .\docker-compose.yml -Force
```

## 4. Certificate inspection and verification

The history includes OpenSSL checks executed inside a temporary Alpine
container with the `Certificates` directory mounted read-only:

``` powershell
docker run --rm -v "${PWD}/Certificates:/certs:ro" alpine:3.22 sh -c 'apk add --no-cache openssl >/dev/null && openssl verify -CAfile /certs/ca.pem /certs/server.pem'
docker run --rm -v "${PWD}/Certificates:/certs:ro" alpine:3.22 sh -c 'apk add --no-cache openssl >/dev/null && openssl x509 -in /certs/Untrusted/server.pem -noout -subject -issuer -ext subjectAltName'
```

Server certificate details and fingerprints were inspected in the
database containers:

``` powershell
docker compose exec postgres sh -c "openssl x509 -in /var/lib/postgresql/data/server.crt -noout -subject -issuer -ext subjectAltName"
docker compose exec mysql sh -c "openssl x509 -in /var/lib/mysql/server.crt -noout -subject -issuer -ext subjectAltName"
docker compose exec postgres sh -c "openssl x509 -in /var/lib/postgresql/data/server.crt -noout -fingerprint -sha256"
docker compose exec mysql sh -c "openssl x509 -in /var/lib/mysql/server.crt -noout -fingerprint -sha256"
```

A Java certificate inspection helper was also invoked:

``` powershell
java InspectCa.java "..\..\Certificates\ca.pem"
```

The earlier project review separately confirmed that the two tracked
Java `.p12` truststores contained one trusted certificate entry each and
no private-key entries.

## 5. Python experiment and test execution

### 5.1 Connection and driver checks

``` powershell
.\.venv\Scripts\python.exe test_connection.py
.\.venv\Scripts\python.exe .\Tests\test_connections.py
.\.venv\Scripts\python.exe .\Tests\test_psycopg2_connection.py
.\.venv\Scripts\python.exe .\Tests\test_pg8000_connection.py
.\.venv\Scripts\python.exe .\Tests\test_pymysql_connection.py
.\.venv\Scripts\python.exe .\Tests\test_driver_defaults.py
.\.venv\Scripts\python.exe .\Tests\test_additional_driver_defaults.py
.\.venv\Scripts\python.exe .\Tests\test_additional_driver_verification.py
```

### 5.2 Certificate verification and negative tests

``` powershell
.\.venv\Scripts\python.exe .\Tests\test_postgres_verification.py
.\.venv\Scripts\python.exe .\Tests\test_mysql_verification.py
.\.venv\Scripts\python.exe .\Tests\test_postgres_wrong_hostname.py
.\.venv\Scripts\python.exe .\Tests\test_mysql_wrong_hostname.py
.\.venv\Scripts\python.exe .\Tests\test_postgres_default_wrong_hostname.py
.\.venv\Scripts\python.exe .\Tests\test_mysql_default_wrong_hostname.py
.\.venv\Scripts\python.exe .\Tests\test_postgres_wrong_ca.py
.\.venv\Scripts\python.exe .\Tests\test_mysql_wrong_ca.py
.\.venv\Scripts\python.exe .\Tests\test_pg8000_verification_test.py
.\.venv\Scripts\python.exe .\Tests\test_pg8000_untrusted_ca.py
.\.venv\Scripts\python.exe .\Tests\test_pg8000_wrong_hostname.py
.\.venv\Scripts\python.exe .\Tests\test_psycopg2_verification_test.py
.\.venv\Scripts\python.exe .\Tests\test_pymysql_verification.py
```

### 5.3 TLS matrix scenarios

The history records the M0, M1, M2, and M3 matrix runs:

``` powershell
python .\Tests\test_tls_matrix.py M0
python .\Tests\test_tls_matrix.py M1
python .\Tests\test_tls_matrix.py M2
python .\Tests\test_tls_matrix.py M3
```

Additional individual verification/negative test runs were also made
with the same scripts listed above.

## 6. Dataset generation, loading, and SQL validation

``` powershell
python .\Database\generate_dataset.py
python -m py_compile .\Database\load_dataset.py
python .\Database\load_dataset.py
```

Database row counts and aggregate checks were run against both database
engines. The recorded SQL checked customer/order counts, distinct
customers with orders, and total order amount. Example structure:

``` sql
SELECT
  (SELECT COUNT(*) FROM customers) AS customers,
  (SELECT COUNT(*) FROM orders) AS orders,
  (SELECT COUNT(DISTINCT customer_id) FROM orders) AS customers_with_orders,
  (SELECT SUM(amount) FROM orders) AS total_order_amount;
```

Indexes and a representative customer join were inspected:

``` sql
SELECT indexname, indexdef
FROM pg_indexes
WHERE tablename IN ('customers', 'orders')
ORDER BY tablename, indexname;

SHOW INDEX FROM customers;
SHOW INDEX FROM orders;
```

## 7. Benchmarking and result analysis

``` powershell
python -m py_compile .\Tests\benchmark_tls.py
python .\Tests\benchmark_tls.py --smoke-test
python .\Tests\benchmark_tls.py --connection-smoke-test
python .\Tests\benchmark_tls.py --connection-benchmark
python .\Tests\benchmark_tls.py
python -m py_compile .\Tests\analyze_benchmarks.py
python .\Tests\analyze_benchmarks.py
.\.venv\Scripts\python.exe .\Tests\combine_verification_results.py
.\.venv\Scripts\python.exe .\Tests\test_additional_driver_default_matrix.py
.\.venv\Scripts\python.exe .\Tests\consolidate_five_driver_rq1.py
```

## 8. JavaScript / Node.js work

The history records Node/npm setup, dependency installation, syntax
checks, and TLS test execution:

``` powershell
node --version
npm.cmd --version
npm.cmd init -y
npm.cmd install pg mysql2
npm.cmd list pg mysql2
node --check .\test_tls_matrix.js
node .\test_tls_matrix.js
node --check .\test_pg_negative_tls.js
node .\test_pg_negative_tls.js
node --check .\test_mysql2_negative_tls.js
node .\test_mysql2_negative_tls.js
node --check .\test_mysql2_m3_verify_identity.js
node .\test_mysql2_m3_verify_identity.js
node --check .\test_mysql2_m3_hostname_mismatch.js
node .\test_mysql2_m3_hostname_mismatch.js
```

The history also records Prisma package metadata/version investigations
(`npm.cmd view`, `npm.cmd ls`, `npm.cmd audit`, and install-script
approval commands). Those were dependency/toolchain troubleshooting
steps and are not needed to rerun the TLS matrix itself.

## 9. Go work

The history records installation of PostgreSQL/MySQL Go drivers, package
documentation checks, and compilation/test checks:

``` powershell
go get github.com/jackc/pgx/v5
go get github.com/lib/pq
go get github.com/go-sql-driver/mysql
go get github.com/jackc/pgx/v5/pgxpool@v5.13.0
go test ./...
go doc github.com/jackc/pgx/v5.ConnConfig
go doc github.com/lib/pq
go doc github.com/jackc/pgx/v5/pgconn.Config
go doc github.com/go-sql-driver/mysql.Config
go doc github.com/go-sql-driver/mysql.NewConnector
go list -f "{{.Dir}}" github.com/jackc/pgx/v5/pgconn
go list -f "{{.Dir}}" github.com/lib/pq
```

A negative-TLS Go test source was syntax/build-checked with
`go test -run "^$" ...` during development. The exact working directory
and target variable varied during troubleshooting.

## 10. GitHub preparation, repository checks, and upload

### 10.1 Git configuration and initial repository work

The history includes:

``` powershell
git --version
git init
git status --short
git status --ignored --short
git add .gitignore README.md requirements.txt
git status
git diff --cached --check
git branch -M main
git log -1 --oneline
```

A Git author identity was configured locally/global during the earlier
work. The personal email address from the history is intentionally not
reproduced here.

### 10.2 Clone and inspect the GitHub repository

``` powershell
git clone https://github.com/enisina/encrypted-but-unverified-db-tls
git -C ".\encrypted-but-unverified-db-tls" ls-files
git -C ".\encrypted-but-unverified-db-tls" branch -a
git -C ".\encrypted-but-unverified-db-tls" log -1
```

### 10.3 Review staged content and commit the project

``` powershell
git status --short --branch
git ls-files
git diff --check
git diff --cached --check
git diff --cached --stat
git diff --cached --name-only
git --no-pager diff --cached --name-only
git log -1 --oneline
```

The uploaded history records the project commit:

``` powershell
git commit -m "Add cross-language TLS measurement experiments and results"
git push origin main
```

Commit recorded in the project conversation:
`a2647b852126f4951061d2b2af0f7284a0d1a088`.

### 10.4 Verify remote files and GitHub language statistics

``` powershell
git ls-files .gitattributes
git ls-tree -r -l HEAD -- Bonus_Driver_Matrix/Go Bonus_Driver_Matrix/Java Bonus_Driver_Matrix/JavaScript
git check-attr --all -- Bonus_Driver_Matrix/Go/tls_matrix.go
git check-attr --all -- Bonus_Driver_Matrix/Java/TlsMatrixTest.java
git check-attr --all -- Bonus_Driver_Matrix/JavaScript/test_tls_matrix.js
```

GitHub API checks in the history:

``` powershell
(Invoke-RestMethod -Uri 'https://api.github.com/repos/enisina/encrypted-but-unverified-db-tls/languages').PSObject.Properties |
  Sort-Object {[long]$_.Value} -Descending |
  Format-Table Name,Value -AutoSize

(Invoke-RestMethod 'https://api.github.com/repos/enisina/encrypted-but-unverified-db-tls/commits/main').sha

(Invoke-RestMethod 'https://api.github.com/repos/enisina/encrypted-but-unverified-db-tls/contents/Bonus_Driver_Matrix/Go/tls_matrix.go').size
```

### 10.5 Configure and push `.gitattributes`

The history records opening and reviewing `.gitattributes`, staging it,
committing, and pushing:

``` powershell
notepad .gitattributes
git status --short
git add .gitattributes
git diff --cached
git commit -m "Configure GitHub language detection"
git push origin main
```

Commit recorded in the project conversation: `24e826c`.

The GitHub Languages API was checked again after the `.gitattributes`
push. At that point it still reported Python and PowerShell only; the
command log does not establish that the language breakdown was
subsequently fixed.

## 11. Other PowerShell file and project inspection commands

The history contains repeated project navigation and file inspection.
Examples include:

``` powershell
Set-Location "C:\Users\f-society\Desktop\T4B-Measurement"
Set-Location "C:\Users\f-society\Desktop\T4B-GitHub-Compare"
Get-Content .\docker-compose.yml
Get-Content .gitattributes
Get-ChildItem -Recurse -File
Get-ChildItem -Recurse -Filter *.py
Test-Path .\docker-compose.yml
Copy-Item .\docker-compose.yml .\docker-compose.yml.backup
```

Some source-preparation steps created a separate GitHub-share directory
and copied selected test scripts and `requirements.txt` into it. Those
were staging/packaging operations, not commands required for the final
repository's normal test workflow.

## 12. Recommended clean reproduction sequence

This is a concise, practical run sequence derived from the commands
above. It is a **recommended sequence**, not a verbatim transcript of
one historical run:

``` powershell
# Start from the repository root
Set-Location "C:\Users\f-society\Desktop\T4B-GitHub-Compare"

# Check tool availability
python --version
docker version
docker compose version

# Install Python dependencies into the existing virtual environment
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# Start local databases and inspect readiness
docker compose up -d postgres mysql
docker compose ps

# Run TLS scenarios
.\.venv\Scripts\python.exe .\Tests\test_tls_matrix.py M0
.\.venv\Scripts\python.exe .\Tests\test_tls_matrix.py M1
.\.venv\Scripts\python.exe .\Tests\test_tls_matrix.py M2
.\.venv\Scripts\python.exe .\Tests\test_tls_matrix.py M3

# Run benchmark smoke tests and analysis
.\.venv\Scripts\python.exe .\Tests\benchmark_tls.py --smoke-test
.\.venv\Scripts\python.exe .\Tests\analyze_benchmarks.py

# Review repository state before any Git operation
git status
git diff --check
```

Check the current README and Compose configuration before running this
sequence; exact services and dependencies can change as the repository
evolves.

## 13. PowerShell history provenance and privacy

The history was located using:

``` powershell
$historyPath = (Get-PSReadLineOption).HistorySavePath
Write-Host "History file: $historyPath"
```

It was exported with:

``` powershell
$destination = "C:\Users\EniSina\Desktop\T4B-GitHub-Compare"
$historyPath = (Get-PSReadLineOption).HistorySavePath
Copy-Item -Path $historyPath -Destination "$destination\powershell-history-export.txt"
```

The keyword-filtered extract was generated with:

``` powershell
Select-String `
  -Path "$destination\powershell-history-export.txt" `
  -Pattern "T4B-Measurement|T4B-GitHub-Compare|docker|python|pytest|java|keytool|npm|node|go test|git|robocopy" |
  Out-File "$destination\project-commands-filtered.txt"
```