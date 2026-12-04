# 2. Background and Related Work

## 2.1 Transport Layer Security

Transport Layer Security (TLS) is a cryptographic protocol designed to protect communication between two endpoints over a network. It provides confidentiality through encryption and integrity protection, reducing the risk that an unauthorized party can read or modify transmitted data.

TLS can also provide server authentication through digital certificates. During a TLS handshake, the server presents a certificate to the client. The client can use this certificate to determine whether the server is trusted and whether its identity matches the hostname used to establish the connection.

However, the successful negotiation of TLS does not necessarily mean that the client has authenticated the intended server. The security provided by a database connection depends not only on whether encryption is enabled, but also on the certificate-validation settings applied by the client.

This distinction is particularly important for database applications because developers may rely on driver defaults or introductory connection examples without explicitly configuring certificate verification.

## 2.2 Encryption, Certificate-Chain Validation, and Hostname Verification

This study distinguishes three security properties that contribute to secure database communication.

**Encryption**

Encryption protects data transmitted between the database client and server from passive network observation. When TLS is successfully negotiated, application data is transmitted through an encrypted channel.

Encryption alone, however, does not establish that the client is communicating with the intended database server. An encrypted connection can still be established with an untrusted or impersonating endpoint if the client does not properly authenticate the server.

**Certificate-chain validation**

Certificate-chain validation determines whether the server's certificate can be traced to a trusted Certificate Authority (CA). The client checks the certificate against a configured CA certificate or trust store.

When certificate validation is correctly enforced, a self-signed certificate that is not trusted by the client should cause the connection to fail.

**Hostname verification**

Hostname verification checks whether the identity presented in the server certificate matches the hostname used by the client to connect. Modern certificate identities are commonly represented through Subject Alternative Name (SAN) entries.

This check is distinct from certificate-chain validation. A certificate may be issued by a trusted CA but still identify a different server. Therefore, trusting the certificate issuer alone does not necessarily establish that the client has reached the intended database endpoint.

For the purposes of this study, a fully verified TLS connection requires encryption, successful certificate-chain validation, and successful hostname verification. These properties are evaluated separately because a client may provide encryption without enforcing both forms of server-identity verification.

## 2.3 TLS Configuration in PostgreSQL Clients

PostgreSQL clients commonly use the `sslmode` connection parameter to control TLS behavior through the PostgreSQL client library, libpq.

The principal `sslmode` settings include:

- `disable`: TLS is not used.
- `allow`: plaintext is attempted first, with TLS used as a fallback.
- `prefer`: TLS is attempted first, but plaintext is permitted if TLS cannot be established.
- `require`: TLS is required, but this mode does not generally provide the same identity checks as `verify-full`.
- `verify-ca`: TLS is required and the server certificate must chain to a trusted CA.
- `verify-full`: TLS is required, the certificate chain is validated, and the server hostname is checked.

The traditional libpq default is `prefer`. This setting prioritizes TLS but permits a plaintext connection when TLS cannot be established. It also does not provide the complete certificate and hostname verification associated with `verify-full`.

Psycopg 3 uses libpq functionality for its PostgreSQL connections and exposes relevant connection parameters through its Python interface. Psycopg 2 also uses libpq. Consequently, libpq's TLS configuration is relevant to understanding their behavior, although the behavior of each driver must still be established through testing of the actual installed versions and configurations.

Other PostgreSQL drivers, such as pg8000, may implement TLS configuration through their own Python interfaces rather than relying on libpq. Their defaults therefore require separate examination rather than being assumed to match libpq.

## 2.4 TLS Configuration in MySQL Connector/Python

MySQL Connector/Python provides connection arguments that control the use of TLS and the verification of server certificates.

Important arguments include:

- `ssl_disabled`: controls whether TLS is disabled.
- `ssl_ca`: specifies the CA certificate used for certificate validation.
- `ssl_verify_cert`: enables verification of the server certificate.
- `ssl_verify_identity`: enables verification that the server certificate identifies the hostname used by the client.

The Connector/Python documentation lists `False` as the default for both `ssl_verify_cert` and `ssl_verify_identity`. Therefore, enabling or negotiating an encrypted connection should not automatically be interpreted as evidence that certificate-chain and hostname verification are enforced.

This distinction is central to the present study. It motivates testing the actual default connection behavior under controlled certificate conditions, rather than relying exclusively on the presence of TLS-related options in the driver documentation.

The study also evaluates PyMySQL, which provides a separate Python implementation of MySQL client connectivity. Its behavior is examined independently because TLS options and defaults can differ between drivers even when they connect to the same database server.

## 2.5 Database Drivers and Object-Relational Mappers

A database driver implements communication between an application and a database server. It typically handles connection establishment, authentication, query execution, and retrieval of results.

An Object-Relational Mapper (ORM) provides a higher-level programming interface for working with database records. It translates application-level operations into database queries and generally relies on an underlying database driver to establish the connection.

Although ORMs can simplify database access, their TLS behavior may depend on the underlying driver and on how connection parameters are passed through the ORM's configuration interface. An ORM should therefore not automatically be treated as an independent TLS implementation.

The experimental component of this study focuses on five Python database drivers: Psycopg 3, psycopg2, MySQL Connector/Python, pg8000, and PyMySQL. It does not include a separate experimental evaluation of ORM frameworks. ORM integration is therefore treated as relevant context rather than as a tested component of the results.

This distinction keeps the study's conclusions within the scope of the evidence collected.

## 2.6 Related Security Research

Previous research has demonstrated that inadequate TLS certificate validation can undermine the security of encrypted communication.

Georgiev et al. (2012), in *The Most Dangerous Code in the World: Validating SSL Certificates in Non-Browser Software*, examined certificate-validation weaknesses in non-browser software. Their research identified problems in applications and libraries that used TLS without correctly validating server certificates. It highlighted the risks associated with confusing or poorly designed security APIs and the consequences of incorrect certificate-validation configuration.

Fahl et al. (2012), in *Why Eve and Mallory Love Android: An Analysis of SSL (In)Security in Android Apps*, investigated TLS implementation and certificate-validation problems in Android applications. Their analysis identified applications with potentially vulnerable SSL/TLS configurations and demonstrated how inadequate certificate validation could expose communications to man-in-the-middle attacks.

Ukrop et al. (2019), in *Will You Trust This TLS Certificate? Perceptions of People Working in IT*, examined how IT professionals interpret flawed TLS certificates and make related trust decisions. This work is relevant to the human and documentation aspects of certificate validation because developers' understanding of certificate warnings and trust decisions can influence the security of deployed applications.

Together, these studies establish that TLS security depends not only on encryption but also on correct certificate validation, implementation, and user understanding. The present study applies this broader security concern to Python database connectivity, where driver defaults and developer-facing connection examples can influence how applications establish database connections.

*The complete bibliographic details, including publication venue, page range, and DOI or stable URL where available, should be checked against the original publications before the final reference list is submitted.*

## 2.7 Research Gap, Motivation, and Research Questions

Previous research has examined TLS certificate-validation weaknesses in general software, mobile applications, and user trust decisions. However, database client configuration presents a specific context in which application developers may rely on driver defaults and introductory connection examples.

This study addresses that context through three complementary forms of measurement:

1. Experimental testing of database driver behavior under controlled TLS and certificate scenarios.
2. Examination of whether primary official connection examples explicitly demonstrate secure TLS configuration.
3. Performance measurement comparing plaintext, encrypted-only, and certificate-verified TLS connections.

The study is organized around the following research questions:

**RQ1 – TLS security defaults:** Do Python database client drivers establish encrypted connections without enforcing both certificate-chain validation and hostname verification by default?

**RQ2 – Documentation:** Do the primary official connection examples for Python database drivers explicitly demonstrate secure TLS configuration, including certificate-chain and hostname verification?

**RQ3 – Performance:** What performance differences occur between plaintext, encrypted-only, and certificate-verified TLS connections for database connection establishment and query execution?

To address RQ1, five Python database drivers are examined through controlled connection scenarios involving unavailable TLS, an untrusted self-signed certificate, a trusted certificate with a matching hostname, and a trusted certificate with an incorrect hostname. Default behavior is compared with explicitly configured verification where supported by the experimental setup.

For RQ2, the primary official connection examples for Psycopg 3 and MySQL Connector/Python are assessed against defined TLS security criteria. The audit distinguishes the security configuration demonstrated in introductory examples from the additional TLS options described elsewhere in the official documentation.

For RQ3, connection-establishment and query-execution performance are measured under plaintext, encrypted-only, and verified TLS conditions in a controlled database environment. The experiments use PostgreSQL and MySQL with a consistent synthetic dataset and repeated benchmark runs.

By combining behavioral testing, documentation analysis, and performance measurement, the study provides an empirical assessment of the relationship between database connection encryption, server-identity verification, developer guidance, and performance.

The findings are intended to characterize the tested driver versions and experimental environment. They should not be interpreted as evidence that every version, platform, or configuration of a particular driver behaves identically.