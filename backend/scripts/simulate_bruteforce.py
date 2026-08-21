import sys
import time
from datetime import datetime, timezone, timedelta

import requests


BASE_URL = "http://127.0.0.1:8000"

EMAIL = "ruphas.sentinel2026@gmail.com"
PASSWORD = "RuphasCyber#2026!"

LOG_SOURCE_ID = "324ffe05-620a-401d-bca2-3a4629f8fc53"

SOURCE_IP = "192.168.1.50"
SOURCE_PORT = 42132
DESTINATION_IP = "192.168.1.10"
DESTINATION_PORT = 22

TOTAL_ATTEMPTS = 5
DELAY_SECONDS = 1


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

    data = response.json()
    return data["access_token"]


def send_event(
    token: str,
    attempt: int,
    timestamp: datetime,
) -> dict:
    payload = {
        "log_source_id": LOG_SOURCE_ID,
        "event_timestamp": timestamp.isoformat(),
        "event_type": "AUTHENTICATION",
        "severity": "MEDIUM",
        "source_ip": SOURCE_IP,
        "source_port": SOURCE_PORT,
        "destination_ip": DESTINATION_IP,
        "destination_port": DESTINATION_PORT,
        "protocol": "SSH",
        "username": "root",
        "hostname": "ubuntu-web-01",
        "message": (
            f"Failed password for root from "
            f"{SOURCE_IP} port {SOURCE_PORT} ssh2"
        ),
        "raw_log": (
            f"Failed password for root from "
            f"{SOURCE_IP} port {SOURCE_PORT} ssh2"
        ),
        "parsed_data": {
            "authentication_result": "FAILED",
            "service": "sshd",
            "attempt": attempt,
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
    print("=== CyberSentinel Brute Force Simulator ===")

    try:
        token = login()
    except requests.RequestException as exc:
        print(f"[ERROR] Login gagal: {exc}")
        sys.exit(1)

    print("[OK] Login berhasil")
    print(f"[INFO] Mengirim {TOTAL_ATTEMPTS} failed SSH authentication events")
    print()

    base_time = datetime.now(timezone.utc)

    for attempt in range(1, TOTAL_ATTEMPTS + 1):
        timestamp = base_time + timedelta(seconds=attempt - 1)

        try:
            event = send_event(
                token=token,
                attempt=attempt,
                timestamp=timestamp,
            )

            print(
                f"[{attempt}/{TOTAL_ATTEMPTS}] "
                f"Event created: {event['id']}"
            )

        except requests.RequestException as exc:
            print(
                f"[ERROR] Event #{attempt} gagal: {exc}"
            )
            sys.exit(1)

        if attempt < TOTAL_ATTEMPTS:
            time.sleep(DELAY_SECONDS)

    print()
    print("[DONE] 5 events berhasil dikirim.")
    print("[INFO] Detection Engine seharusnya membuat Alert HIGH.")
    print("=== Selesai ===")


if __name__ == "__main__":
    main()