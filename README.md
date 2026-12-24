# tickfall

A small trading stack I am building to learn how a trading desk's software fits
together: read an exchange market data feed, rebuild the order book, run a strategy,
check every order against risk limits, simulate fills, and measure execution quality
afterwards.

**Status: just started.** Right now the repo only has the project layout, the spec and
a smoke test. Nothing in the pipeline exists yet. This README will only describe what
is built and tested.

## The one claim it has to prove

Replaying the same recorded session twice gives byte-identical orders, fills and PnL,
and the strategy code that runs in replay is unchanged in paper mode.

## Planned pieces

1. Feed handler: parse a recorded binary feed into typed events
2. Book builder: price-time order book rebuilt from those events
3. Event log and replay engine
4. Strategy interface: events in, orders out
5. Order manager and pre-trade risk gate
6. Simulated exchange with a latency model and queue position
7. Post-trade analytics: slippage and fill quality
8. Latency profile per stage

The full plan, with the check that decides when each part is done, is in
[SPEC.md](SPEC.md).

## Not in scope

No live trading, no broker connections, no real money. No claim that any strategy makes
money; strategies here are test fixtures. Python limits how fast this can be, and the
latency profile will report that honestly.

## Run the tests

```
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

## Layout

```
src/tickfall/   the stack, one package per piece
tests/          tests
data/           where the sample feed goes (see data/README.md)
docs/decisions/ short notes on design choices
```
