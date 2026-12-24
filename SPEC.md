# tickfall v0.1 spec

## Thesis

A small trading stack that behaves like a desk's: it reads an exchange-format market
data feed, rebuilds the order book, runs a strategy, passes every order through a
pre-trade risk gate, simulates fills with latency and queue position, and reports
execution quality afterwards.

The one claim v0.1 must prove: replaying the same recorded session twice gives
byte-identical orders, fills and PnL, and the strategy code that runs in replay is
unchanged in paper mode.

## Scope

v0.1 handles one instrument and one strategy at a time, in replay and paper mode only.

In scope:

- Parse a recorded exchange feed (a public sample file) and rebuild the order book.
- An append-only event log that makes any session replayable.
- A strategy interface that sees events and emits orders, nothing else.
- A pre-trade risk gate and order manager in the order path.
- A simulated exchange with a latency model and queue-position fills.
- Post-trade analysis: slippage against arrival price and fill quality.
- A latency profile with measured numbers and honest limits.

Out of scope:

- Live trading, broker or exchange connections, real money.
- Multi-asset portfolios, cross-venue routing, smart order routing.
- Ultra-low-latency claims. Python sets a ceiling and the profile reports it.
- Any claim that a strategy makes money.
- A web UI. One command and one static report are enough.

## Architecture

```
feed handler -> book builder -> strategy -> order manager + risk gate -> simulated exchange
      |              |             |                  |                        |
      +--------------+-------------+------------------+------------------------+
                                    |
                               event log (every input and decision, in order)
                                    |
                      post-trade analytics        latency profile
```

Orders reach the simulated exchange only through the risk gate. The event log records
every stage, and the two reports are built from a run.

## Components

| # | Component | Job | Done when |
|---|---|---|---|
| 1 | Feed handler | Parse the recorded binary feed into typed events: add, execute, cancel, delete, replace | Every message in the sample file parses; truncated and corrupt messages are rejected, never guessed |
| 2 | Book builder | Apply events in sequence to a price-time order book | The rebuilt book agrees with the feed's own trade messages; a naive reference book gives identical output on random sequences |
| 3 | Event log and replay | Append every input and decision with a sequence number and timestamp | Replaying a session twice produces the same output hash |
| 4 | Strategy interface | Receives events, returns orders; no clock, no I/O, no unseeded randomness | The same strategy class runs unchanged in replay and in paper mode |
| 5 | Order manager and risk gate | Order state machine plus pre-trade checks: size, position, price collar, rate limit, kill switch | Fuzzed inputs never pass a breached limit; the gate fails closed; the audit chain verifies |
| 6 | Simulated exchange | Fill orders against the replayed book with a seeded latency model and queue position for passive orders | Hand-computed scenarios match; an independent ledger reconciles cash and position |
| 7 | Post-trade analytics | Slippage against arrival price, fill rate, price movement after each fill at fixed horizons | A worked example done by hand matches the code |
| 8 | Latency profile | Time each stage: parse, book update, strategy, risk, simulated exchange | p50 and p99 per stage are published, with the machine and the method |

## Correctness checks

Each check has a pass condition written before the code.

1. Determinism: replay one session twice and hash the full output. The hashes must match.
2. Book integrity: the book is never crossed, every live order is reachable, and the
   rebuilt book agrees with the feed's own executions.
3. Replay and paper parity: the same event stream through both modes gives identical
   strategy orders.
4. Risk gate: fuzzed and malformed orders (NaN, negative, oversized) never pass a
   breached limit, and an unknown state rejects.
5. Accounting: an independent ledger recomputes cash, position and PnL from the fills
   alone and matches the stack's numbers.

Anything that fails a check stays in the README as a known limitation, with the reason.

## Engineering rules

- One direction of dependency: feed, book, strategy, oms, exchange. Nothing imports upstream.
- Every random step takes an explicit seed. No wall-clock time in the core; time comes
  from the event.
- Prices and quantities are integers (ticks and lots), never floats.
- Each component has its own tests before it is wired in. CI runs them on every push.
- Property tests with Hypothesis where an invariant exists.
- A one-page decision record in `docs/decisions/` whenever a design choice is made.
- No claim in the README or anywhere public without a test or measurement behind it.

## Milestones

1. Repo, CI and sample data.
2. Feed handler.
3. Book builder.
4. Event log and replay.
5. Strategy interface and a simple passive quoting test strategy.
6. Order manager and risk gate.
7. Simulated exchange: latency model and queue position.
8. Post-trade analytics.
9. Latency profile and report.
10. Write-up.

Plan: a thin end-to-end slice first, then deepen one component at a time.

## Open decisions

- Feed: a public sample of an exchange's binary feed. Check availability and licence
  terms before building on it. Fallback: a documented simulated feed in the same
  format, with the limitation stated.
- Language: Python 3.12. A faster hot path is a later experiment, driven by the profile.
- Strategy: one simple passive quoting strategy as a test fixture.
- Instrument and day: one liquid instrument for one trading day.

## Risks

- Scope: eight components is a lot. If time runs short, drop analytics and the profile,
  never the determinism and risk checks.
- Realism: a simulated exchange cannot reproduce other traders' reactions to our orders.
  This is the main limit of any replay-based test.
