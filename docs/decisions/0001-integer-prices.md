# 0001: Prices and quantities are integers

Status: accepted

Prices are stored as integer ticks and quantities as integer lots. No floats in the
core.

Why: float equality and rounding make fills and PnL differ between runs and machines,
and NaN or infinity can slip past comparisons. Both break the main promise of this
project, that replaying a session gives byte-identical output. My earlier risk service
stored money as floats and I do not want to repeat it.

Cost: conversion at the edges (feed in, report out) and a bit more care writing tests.
