Type: grilling
Status: open
Blocked by: 01

# The no-downtime migration approach and its switch mechanism

## Question

Which approach moves the data and the read/write traffic from SQLite to PostgreSQL with no downtime, and how is the switch made?

Weigh the realistic candidates against the facts from the current-store research: an offline copy in a short maintenance window (only if the downtime budget allows it), change-data capture or triggers, and application-level dual-write with a backfill and shadow reads, plus any maintained migration tooling that fits. Decide the approach, name the switch mechanism (flag, config, deploy) and the bounding constraints (write loss or divergence tolerance, duration of the overlap). State why the rejected options lose.

## Answer

<!-- appended when resolved -->
