from pathlib import Path
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

folder = Path("Certificates/VerificationTest")

ca = x509.load_pem_x509_certificate((folder / "ca.pem").read_bytes())
server = x509.load_pem_x509_certificate((folder / "server.pem").read_bytes())

print("=== CA CERTIFICATE ===")
print("Subject:", ca.subject.rfc4514_string())
print("Issuer:", ca.issuer.rfc4514_string())

for ext in ca.extensions:
    print(ext.oid._name, ":", ext.value)

print("\n=== SERVER CERTIFICATE ===")
print("Subject:", server.subject.rfc4514_string())
print("Issuer:", server.issuer.rfc4514_string())

for ext in server.extensions:
    print(ext.oid._name, ":", ext.value)

print("\n=== SIGNATURE CHECK ===")
try:
    ca.public_key().verify(
        server.signature,
        server.tbs_certificate_bytes,
        padding.PKCS1v15(),
        server.signature_hash_algorithm
    )
    print("Server certificate signature: VALID")
except Exception as error:
    print("Server certificate signature: INVALID")
    print(type(error).__name__, error)

print("\n=== PRIVATE KEY MATCHES ===")
for cert_name, key_name in [
    ("ca.pem", "ca-key.pem"),
    ("server.pem", "server.key")
]:
    cert = x509.load_pem_x509_certificate((folder / cert_name).read_bytes())
    key = serialization.load_pem_private_key(
        (folder / key_name).read_bytes(),
        password=None
    )
    matches = (
        cert.public_key().public_bytes(
            serialization.Encoding.DER,
            serialization.PublicFormat.SubjectPublicKeyInfo
        )
        == key.public_key().public_bytes(
            serialization.Encoding.DER,
            serialization.PublicFormat.SubjectPublicKeyInfo
        )
    )
    print(f"{cert_name} matches {key_name}:", matches)
