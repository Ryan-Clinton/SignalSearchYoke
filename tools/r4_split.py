"""R4's held-out days, fixed in docs/research/r4-domain-plan.md on 23 December 2026 before any block was fetched: 17 of
the 34 measurement days, by random.Random(int(SHA-256("r4-held-out-days"), 16)).sample(sorted days, 17). Their unread
scans are spent only by the project's gate; no block of these days is ever a development block."""

HELD_OUT_DAYS = (58263, 58267, 58285, 58286, 58297, 58298, 58304, 58306, 58325, 58336, 58343, 58347, 58348,
                 58648, 58657, 58658, 58661)
