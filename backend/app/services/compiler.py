
import ipaddress
import socket
from urllib.parse import urlparse

from backend.app.core.config import settings


def validate_url(url: str) -> str:
    parsed = urlparse(url)

    if parsed.scheme not in {"http", "https"}:
        raise ValueError("Only HTTP and HTTPS URLs are supported.")

    if not parsed.hostname:
        raise ValueError("Invalid URL: hostname is missing.")

    if parsed.username or parsed.password:
        raise ValueError("URLs containing embedded credentials are not allowed.")

    host = parsed.hostname.lower().rstrip(".")

    # Optional explicit hostname allowlist.
    # When empty, public websites are allowed.
    if settings.replay_hosts and host not in settings.replay_hosts:
        raise ValueError(f"Host '{host}' is not in ALLOWED_REPLAY_HOSTS.")

    # Block localhost and local-only hostnames.
    if host == "localhost" or host.endswith(".localhost") or host.endswith(".local"):
        raise ValueError("Local network destinations are not allowed.")

    # Block IP addresses that are not globally routable.
    ip = None
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        pass
    if ip is not None and not ip.is_global:
        raise ValueError("Private, local, and reserved IP addresses are not allowed.")

    # Resolve hostnames and reject private/local IP destinations.
    # This is an additional check, not a complete DNS-rebinding defense.
    if ip is None:
        try:
            addresses = socket.getaddrinfo(host, None)
            if not addresses:
                raise ValueError("Hostname could not be resolved.")

            checked_ips = set()
            for address in addresses:
                raw_ip = address[4][0].split("%", 1)[0]
                if raw_ip in checked_ips:
                    continue
                checked_ips.add(raw_ip)
                resolved_ip = ipaddress.ip_address(raw_ip)
                if not resolved_ip.is_global:
                    raise ValueError("Website resolves to a private or non-public IP address.")

        except socket.gaierror:
            raise ValueError("Website hostname could not be resolved.")

    return url


def compile_events(name: str, events: list[dict]) -> dict:
    steps = []

    for event in events:
        event_type = event["event_type"]
        payload = event.get("payload") or {}
        url = event.get("url") or payload.get("url")

        if event_type == "navigate" and url:
            validated_url = validate_url(url)
            # Skip duplicate consecutive navigations to the exact same URL.
            if steps and steps[-1]["type"] == "navigate" and steps[-1]["url"] == validated_url:
                continue
            steps.append({
                "id": f"step_{len(steps) + 1}",
                "type": "navigate",
                "url": validated_url
            })

        elif event_type == "click":
            target = payload.get("target") or {}
            role = str(target.get("role") or "").strip().lower()[:80]
            target_name = str(target.get("name") or "").strip()[:200]

            if role in {"button", "link"} and target_name:
                steps.append({
                    "id": f"step_{len(steps) + 1}",
                    "type": "click",
                    "target": {
                        "role": role,
                        "name": target_name
                    }
                })

        # Input values and passwords are deliberately not recorded.

    if not steps:
        raise ValueError(
            "No replayable steps found. Record navigation or accessible button/link clicks."
        )

    return {
        "schema_version": "1.0",
        "workflow": {
            "name": name,
            "steps": steps
        }
    }
