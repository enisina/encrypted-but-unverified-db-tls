import socket
import ssl
import threading
from pathlib import Path

folder = Path("Certificates/VerificationTest")

server_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
server_context.load_cert_chain(
    certfile=str(folder / "server.pem"),
    keyfile=str(folder / "server.key")
)

client_context = ssl.create_default_context(
    cafile=str(folder / "ca.pem")
)

print("Hostname checking:", client_context.check_hostname)
print("Certificate verification required:",
      client_context.verify_mode == ssl.CERT_REQUIRED)

listener = socket.socket()
listener.bind(("127.0.0.1", 0))
listener.listen(1)
port = listener.getsockname()[1]

server_errors = []

def run_server():
    try:
        raw_socket, _ = listener.accept()
        with raw_socket:
            with server_context.wrap_socket(
                raw_socket, server_side=True
            ) as tls_socket:
                tls_socket.recv(1)
    except Exception as error:
        server_errors.append(error)
    finally:
        listener.close()

thread = threading.Thread(target=run_server)
thread.start()

try:
    with socket.create_connection(("127.0.0.1", port), timeout=5) as raw:
        with client_context.wrap_socket(
            raw, server_hostname="localhost"
        ) as tls:
            print("TLS handshake: SUCCESS")
            print("TLS version:", tls.version())
            print("Cipher:", tls.cipher()[0])
            print("Peer subject:", tls.getpeercert()["subject"])
            tls.sendall(b"x")
except Exception as error:
    print("TLS handshake: FAILED")
    print(type(error).__name__, error)
finally:
    thread.join(timeout=5)

if server_errors:
    print("Server-side error:", repr(server_errors[0]))
