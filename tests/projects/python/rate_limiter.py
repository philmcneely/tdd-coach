# RED phase skeleton — PY-2 (rate-limiter-spec.md, spec-only, no implementation)
#
# This file exists so that `from rate_limiter import RateLimiter` in
# test_rate_limiter.py succeeds at collection time. If this file is missing,
# pytest fails with an ImportError before it can even discover the tests,
# which is not meaningful RED — that is a harness error.
#
# The class intentionally has NO implementation (just `pass`). All tests
# will fail at runtime with AttributeError or AssertionError — which IS the
# correct RED state: "tests collected, tests fail because code doesn't exist."
#
# To move to GREEN: replace this file with a real RateLimiter implementation
# from the spec at tests/inputs/python/rate-limiter-spec.md.
class RateLimiter:
    pass
