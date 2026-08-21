import sys
import time
from datetime import datetime, timedelta, timezone

import requests


BASE_URL = "http://127.0.0.1:8000"

EMAIL = "ruphas.sentinel2026@gmail.com"
PASSWORD = "RuphasCyber#2026!"

LOG_SOURCE_ID = "324ffe05-620a-401d-bca2-3a4629f8fc53"

SOURCE_IP = "192.168.1.50"
DESTINATION_IP = "192.168.1.10"

PORTS = [21, 22, 23, 80, 443]


def login() -> str:
    response = requests.post(
        f"{BASE_URL}/api/v1/auth/login",
        json={
            "email": EMAIL,
            "password": PASSWORD,
        },
        timeout=10,
    )

    response.raise_for_status()

    return response.json()["access_token"]


def send_event(
    token: str,
    destination_port: int,
    timestamp: datetime,
) -> dict:
    source_port = 50000 + destination_port

    payload = {
        "log_source_id": LOG_SOURCE_ID,
        "event_timestamp": timestamp.isoformat(),
        "event_type": "NETWORK",
        "severity": "MEDIUM",
        "source_ip": SOURCE_IP,
        "source_port": source_port,
        "destination_ip": DESTINATION_IP,
        "destination_port": destination_port,
        "protocol": "TCP",
        "hostname": "ubuntu-web-01",
        "message": (
            f"TCP connection attempt to port {destination_port}"
        ),
        "raw_log": (
            f"{SOURCE_IP}:{source_port} -> "
            f"{DESTINATION_IP}:{destination_port} TCP"
        ),
        "parsed_data": {
            "connection_result": "ATTEMPT",
            "scan_type": "PORT_SCAN",
        },
    }

    response = requests.post(
        f"{BASE_URL}/api/v1/security-events",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=10,
    )

    response.raise_for_status()

    return response.json()


def main() -> None:
    print("=== CyberSentinel Port Scan Simulator ===")

    try:
        token = login()
    except requests.RequestException as exc:
        print(f"[ERROR] Login gagal: {exc}")
        sys.exit(1)

    print("[OK] Login berhasil")
    print("[INFO] Mengirim 5 koneksi ke port berbeda")
    print()

    base_time = datetime.now(timezone.utc)

    for index, port in enumerate(PORTS, start=1):
        timestamp = base_time + timedelta(seconds=index - 1)

        try:
            event = send_event(
                token=token,
                destination_port=port,
                timestamp=timestamp,
            )

            print(
                f"[{index}/{len(PORTS)}] "
                f"Port {port} -> event {event['id']}"
            )

        except requests.RequestException as exc:
            print(
                f"[ERROR] Port {port} gagal: {exc}"
            )
            sys.exit(1)

        if index < len(PORTS):
            time.sleep(1)

    print()
    print("[DONE] Port scan simulation selesai.")
    print("[INFO] Detection Engine seharusnya membuat HIGH alert.")


if __name__ == "__main__":
    main()