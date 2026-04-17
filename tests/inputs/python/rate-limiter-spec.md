# Spec: RateLimiter — RED phase TDD input
# Format: structured bullets (no code exists)
# Framework: Pytest, Python

Build a rate limiter for an API endpoint.
- Each API key gets 100 requests per 15-minute sliding window
- Exceeding the limit returns False, within limit returns True
- Each call to check() also counts as a request
- Limits are tracked per API key independently
- The window slides — it is not a fixed 15-minute bucket
- If an API key has never been seen before, it starts with a clean slate
