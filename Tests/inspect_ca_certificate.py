import ssl
from pprint import pprint

certificate_path = r"Certificates\ca.pem"

print("Inspecting:", certificate_path)
certificate = ssl._ssl._test_decode_cert(certificate_path)

print("\nCertificate details:")
pprint(certificate)

print("\nRelevant extensions:")
for extension in certificate.get("extensions", []):
    if extension["name"] in ("basicConstraints", "keyUsage"):
        print(extension["name"], ":", extension["value"])
