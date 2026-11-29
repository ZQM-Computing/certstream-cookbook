#!/usr/bin/env python3
"""Extract and deduplicate domains from a certificate stream event.

Offline pattern from the ZQM Computing cookbook series. Uses bundled sample
data only: no credentials, network calls, or upstream tool binaries.
"""
from __future__ import annotations

import json
import math
import re
from typing import Any

SAMPLE: Any = {"leaf_cert":{"all_domains":["www.example.test","example.test"]}}


def pattern(data: Any) -> dict:
    """Return a flat, JSON-serializable record from the sample input."""
    domains = sorted(set(data["leaf_cert"].get("all_domains", [])))
    return {"domains": domains, "count": len(domains)}


if __name__ == "__main__":
    print(json.dumps(pattern(SAMPLE), indent=2, sort_keys=True))
