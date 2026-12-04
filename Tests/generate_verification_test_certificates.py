from datetime import datetime, timedelta, timezone
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID, ExtendedKeyUsageOID

output = Path("Certificates/VerificationTest")

if output.exists():
    raise SystemExit(
        f"STOP: {output} already exists. No files were changed."
    )

output.mkdir(parents=True)

now = datetime.now(timezone.utc)

# Create a dedicated test CA.
ca_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048
)

ca_name = x509.Name([
    x509.NameAttribute(NameOID.COMMON_NAME, "T4B Verification Test CA")
])

ca_cert = (
    x509.CertificateBuilder()
    .subject_name(ca_name)
    .issuer_name(ca_name)
    .public_key(ca_key.public_key())
    .serial_number(x509.random_serial_number())
    .not_valid_before(now - timedelta(minutes=5))
    .not_valid_after(now + timedelta(days=365))
    .add_extension(
        x509.BasicConstraints(ca=True, path_length=0),
        critical=True
    )
    .add_extension(
        x509.KeyUsage(
            digital_signature=True,
            content_commitment=False,
            key_encipherment=False,
            data_encipherment=False,
            key_agreement=False,
            key_cert_sign=True,
            crl_sign=True,
            encipher_only=None,
            decipher_only=None
        ),
        critical=True
    )
    .add_extension(
        x509.SubjectKeyIdentifier.from_public_key(ca_key.public_key()),
        critical=False
    )
    .sign(ca_key, hashes.SHA256())
)

# Create a server certificate for localhost.
server_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048
)

server_name = x509.Name([
    x509.NameAttribute(NameOID.COMMON_NAME, "localhost")
])

server_cert = (
    x509.CertificateBuilder()
    .subject_name(server_name)
    .issuer_name(ca_name)
    .public_key(server_key.public_key())
    .serial_number(x509.random_serial_number())
    .not_valid_before(now - timedelta(minutes=5))
    .not_valid_after(now + timedelta(days=180))
    .add_extension(
        x509.BasicConstraints(ca=False, path_length=None),
        critical=True
    )
    .add_extension(
        x509.KeyUsage(
            digital_signature=True,
            content_commitment=False,
            key_encipherment=True,
            data_encipherment=False,
            key_agreement=False,
            key_cert_sign=False,
            crl_sign=False,
            encipher_only=None,
            decipher_only=None
        ),
        critical=True
    )
    .add_extension(
        x509.SubjectAlternativeName([
            x509.DNSName("localhost"),
            x509.IPAddress(__import__("ipaddress").ip_address("127.0.0.1"))
        ]),
        critical=False
    )
    .add_extension(
        x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]),
        critical=False
    )
    .add_extension(
        x509.SubjectKeyIdentifier.from_public_key(server_key.public_key()),
        critical=False
    )
    .add_extension(
        x509.AuthorityKeyIdentifier.from_issuer_public_key(ca_key.public_key()),
        critical=False
    )
    .sign(ca_key, hashes.SHA256())
)

def save_private_key(path, key):
    path.write_bytes(
        key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.TraditionalOpenSSL,
            serialization.NoEncryption()
        )
    )

def save_certificate(path, cert):
    path.write_bytes(cert.public_bytes(serialization.Encoding.PEM))

save_private_key(output / "ca-key.pem", ca_key)
save_certificate(output / "ca.pem", ca_cert)
save_private_key(output / "server.key", server_key)
save_certificate(output / "server.pem", server_cert)

print("Test certificates created in:", output.resolve())
print("CA subject:", ca_cert.subject.rfc4514_string())
print("Server subject:", server_cert.subject.rfc4514_string())
print("Server issuer:", server_cert.issuer.rfc4514_string())
print("CA extensions:", [e.oid._name for e in ca_cert.extensions])
print("Server extensions:", [e.oid._name for e in server_cert.extensions])
print("Original Certificates directory files were not overwritten.")
