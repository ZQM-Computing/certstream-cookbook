# Stream filtering and backpressure

Certificate Transparency logs record nearly every publicly trusted TLS
certificate as it is issued, and CertStream-style feeds republish those log
entries as a near-real-time stream of events. This page describes how to
consume such a stream safely: filtering early, bounding memory, and deciding
in advance what to drop when the feed is faster than the consumer. It
complements the offline pattern in this repository, which extracts and
deduplicates domains from a bundled event fixture using the Python standard
library. Client package choice, live feed connectivity, and throughput are
not validated by this repository, so measure them in your own environment
before relying on any number.

## Know what an event contains

A typical event describes one certificate: the domains it covers (the common
name and subject alternative names), the issuer, validity dates, a
fingerprint, and which log produced the entry. The same certificate commonly
appears from several logs, and one domain appears on many certificates over
time, including renewals, reissues, and certificates for unrelated services
that happen to share a name pattern. Any consumer that treats each event as
a unique new domain will overcount and re-alert. Deduplication is therefore
part of the design, not an optimization: keep a bounded set of recently seen
certificate fingerprints or domain-and-issuer pairs, sized to the window you
care about, and expire entries so the set cannot grow forever.

Wildcard entries need a decision too. A certificate for a wildcard name tells
you the parent domain exists but not which hosts beneath it are real.
Expanding wildcards by guessing hostnames is a different activity with
different authorization questions; a monitoring consumer should record the
wildcard as issued and stop there.

## Filter as early as possible

The full stream is high volume and mostly irrelevant to any one purpose.
Filtering should happen in stages, cheapest first. A substring or suffix
match on domain names discards almost everything at trivial cost. Only events
that pass should be parsed in full, stored, or sent anywhere. Be precise
about matching semantics: a suffix match for a domain must respect label
boundaries, so that a look-alike name ending in the same characters but under
a different registrable domain does not match, and so that a monitored name
appearing as a subdomain of an unrelated domain is handled deliberately.
Decide whether you match the monitored domain itself, its subdomains, or
names that merely contain a brand string, because those are different
monitoring goals with very different false-positive rates.

Normalize before comparing: lower-case names, strip a trailing dot, and
decide how internationalized names in punycode form are handled. Certificates
carry the ASCII form, so a watchlist written with Unicode names will never
match unless it is converted the same way.

## Backpressure: decide what to drop

A WebSocket consumer that processes events more slowly than they arrive will
accumulate an unbounded buffer unless the design prevents it. Use a bounded
queue between the network reader and the processing step, and choose the
overflow policy in advance. Dropping the oldest events favors freshness and
suits alerting, where a late alert about an old certificate is worth little.
Dropping the newest favors completeness of what is already queued but can
leave the consumer permanently behind. Blocking the reader pushes pressure
back to the connection and risks the server disconnecting a slow client,
which loses events anyway, just less predictably.

Whichever policy is chosen, count the drops and expose that count. A monitor
that silently drops half the stream during a burst reports a false calm.
Bursts are normal: large issuers and log merges produce spikes, and a
consumer sized only for the average rate will fall behind exactly when
something interesting may be happening. Keep per-event work small and
non-blocking; writing each event synchronously to a slow disk or calling a
third-party API inline will stall the reader. Hand matched events to a queue
for enrichment or notification, with its own bounds and retry policy.

## Reconnection and gaps

Connections drop. Implement reconnect with exponential backoff and jitter,
and record disconnect intervals. The important honesty point is that a
disconnected consumer has a gap: certificates issued during the gap are not
replayed by a live feed. If completeness matters, backfill from a
Certificate Transparency log query or a search index for the gap window, and
deduplicate against what the stream already delivered. If completeness does
not matter, say so in the design, and make the gap visible in whatever
dashboard or log an operator reads, so silence is not mistaken for safety.

Also handle malformed events defensively. A single unparseable message should
be counted and skipped, not crash the consumer. Pin the client library
version, because similarly named CertStream packages expose different APIs,
and an unpinned upgrade can change callback signatures or reconnection
behavior without any change in your code.

## Storage, retention, and use

Store matched events with the fields needed for later questions: domains,
issuer, validity window, fingerprint, log source, and first-seen time.
Retention should match the purpose; keeping every matched certificate forever
creates a dataset that needs its own access control. Certificate data is
public, but a curated watchlist and alert history reveal what an organization
monitors, so treat the output as internal. Rate-limit notifications and group
related matches, or a single certificate with many names will page someone
many times for one event. Finally, test the consumer against recorded fixture
events, including duplicates, wildcards, punycode names, and malformed
messages, before connecting it to the live feed. The offline pattern in this
repository is a starting point for that fixture-based testing, and it is the
only part of the workflow this repository validates.
