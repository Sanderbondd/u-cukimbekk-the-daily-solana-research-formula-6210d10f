#!/usr/bin/env python3
"""The Daily Solana Research Formula.

Writes a practical AI workflow formula for automating daily Solana market
research and alerting to $MAKEFUN_OUTPUT_DIR/entry.txt (default /output).
Use --print to preview the entry text on stdout without writing a file.

Python standard library only; no network access.
"""

import argparse
import os
import sys

ENTRY = (
    "DAILY SOL RESEARCH LOOP \u2014 07:00 UTC cron (Prefect). "
    "1) PULL: CoinGecko + Birdeye price/24h vol; Helius RPC: TPS, median fee, "
    "active wallets, Raydium/Orca DEX volume; Santiment + X search: SOL mentions, "
    "Binance/Drift funding. "
    "2) SCORE: z-score vs 30d mean for price, vol, TPS; flag |z|>2 or funding "
    ">0.05%/8h. "
    "3) LLM (GPT-5) writes top-3 moves with cause. "
    "4) ALERT: Telegram bot; CRITICAL (|z|>3, whale >$1M) instant, else 08:00 "
    "digest; dedupe 6h per signal; quiet 23:00-06:00 UTC. "
    "5) FAIL-SAFE: retry 3x backoff, cache last good data, PagerDuty if 2 runs miss."
)

MIN_CHARS = 1
MAX_CHARS = 600


def gate_check(text):
    """Built-in gate check: UTF-8 text, 1-600 chars, not only whitespace."""
    if not isinstance(text, str):
        return False, "entry is not text"
    if not text.strip():
        return False, "entry is blank"
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        return False, f"entry is {len(text)} chars, outside 1-600"
    text.encode("utf-8")  # raises if not encodable
    return True, f"gate OK: {len(text)} chars"


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Write the Daily Solana Research Formula entry to "
                    "$MAKEFUN_OUTPUT_DIR/entry.txt."
    )
    parser.add_argument(
        "--print", action="store_true",
        help="print the entry text to stdout instead of writing a file",
    )
    args = parser.parse_args(argv)
    ok, msg = gate_check(ENTRY)
    if not ok:
        print(f"gate FAILED: {msg}", file=sys.stderr)
        return 1
    if args.print:
        print(ENTRY)
        return 0
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(ENTRY)
    print(f"wrote {path}: {msg}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
