# Installation and runtime prerequisites

## Offline pattern

The bundled certificate-transparency event fixture is processed using Python's standard library. It does not require a CertStream client, WebSocket connection, filter configuration, or network access:

```bash
python examples/pattern.py
python -m unittest discover -s tests -v
```

## Optional CertStream client

The README records a CertStream connection in historical fleet tooling but does not identify a pinned client version. Select the intended upstream client implementation, pin its exact package/release and Python compatibility, and install it in an isolated environment. Do not assume different packages named CertStream expose identical APIs.

Live feeds require outbound network access and may deliver high-volume certificate events. Add bounded buffering, reconnect/backoff, event deduplication, and retention controls before using a continuous feed. Filter only for authorized research scope and do not treat a certificate name as proof of ownership or malicious activity.

**Status: offline fixture runnable; client package/version, live feed connectivity, and throughput remain unverified.**
