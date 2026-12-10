import argparse
import json
import os
import statistics
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")

import django

django.setup()

from django.core.cache import cache
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.tickets.dashboard import DASHBOARD_CACHE_KEY


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Measure cold and warm dashboard API response times."
    )
    parser.add_argument("--iterations", type=int, default=10)
    args = parser.parse_args()
    if args.iterations < 1:
        parser.error("--iterations must be at least 1")

    client = APIClient()
    client.force_authenticate(
        User(username="dashboard-benchmark", role=User.Role.MANAGER)
    )
    cache.delete(DASHBOARD_CACHE_KEY)

    response = client.get("/api/dashboard/", HTTP_HOST="127.0.0.1")
    if response.status_code != 200:
        raise SystemExit(
            f"Dashboard returned HTTP {response.status_code}; benchmark aborted."
        )
    cache.delete(DASHBOARD_CACHE_KEY)

    cold_samples = []
    for _ in range(args.iterations):
        cache.delete(DASHBOARD_CACHE_KEY)
        started = time.perf_counter()
        response = client.get("/api/dashboard/", HTTP_HOST="127.0.0.1")
        cold_samples.append((time.perf_counter() - started) * 1000)
        if response.status_code != 200:
            raise SystemExit(
                f"Dashboard returned HTTP {response.status_code}; benchmark aborted."
            )

    warm_samples = []
    for _ in range(args.iterations):
        started = time.perf_counter()
        response = client.get("/api/dashboard/", HTTP_HOST="127.0.0.1")
        warm_samples.append((time.perf_counter() - started) * 1000)
        if response.status_code != 200:
            raise SystemExit(
                f"Dashboard returned HTTP {response.status_code}; benchmark aborted."
            )

    cold_median = statistics.median(cold_samples)
    warm_median = statistics.median(warm_samples)
    print(
        json.dumps(
            {
                "iterations_per_mode": args.iterations,
                "cold_median_ms": round(cold_median, 3),
                "warm_median_ms": round(warm_median, 3),
                "improvement_percent": round(
                    (cold_median - warm_median) / cold_median * 100,
                    2,
                )
                if cold_median
                else 0,
            },
            ensure_ascii=False,
        )
    )



if __name__ == "__main__":
    main()
