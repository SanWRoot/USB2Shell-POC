import base64
import time
import socket

try:
    import dns.resolver
except ImportError:
    dns = None

def encode_payload(data):
    return base64.urlsafe_b64encode(data).decode().rstrip("=")

def resolve_txt(name, nameserver, timeout=5):
    if dns is None:
        return None
    resolver = dns.resolver.Resolver(configure=False)
    resolver.nameservers = [nameserver]
    resolver.timeout = timeout
    resolver.lifetime = timeout
    try:
        answer = resolver.resolve(name, "TXT")
        return str(answer[0]).strip('"')
    except Exception:
        return None

def beacon(domain, nameserver, host_id, interval=60, iterations=10):
    sent = []
    for i in range(iterations):
        payload = f"{host_id}:{i}".encode()
        label = encode_payload(payload)
        qname = f"{label}.{domain}"
        response = resolve_txt(qname, nameserver)
        sent.append({"iteration": i, "query": qname, "response": response})
        time.sleep(interval)
    return sent