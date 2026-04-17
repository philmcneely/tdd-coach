# RED phase: RateLimiter — no implementation exists yet
# Framework: Pytest, Python
# Create a minimal stub (class RateLimiter: def check(self, api_key): return True)
# to move from import-error RED to assertion RED

import pytest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch, MagicMock

from rate_limiter import RateLimiter

UTC = timezone.utc
WINDOW = timedelta(minutes=15)
ONE_SECOND = timedelta(seconds=1)

# Test doubles used in this file:
#   patch('rate_limiter.datetime', make_mock_dt(t0)) — stub — replaces the datetime
#   module used inside RateLimiter so we control the clock, making the 15-minute
#   sliding window deterministic without sleeping. No real dependency on system time.


def make_mock_dt(fixed_now: datetime) -> MagicMock:
    mock_dt = MagicMock()
    mock_dt.now.return_value = fixed_now
    mock_dt.side_effect = lambda *a, **kw: datetime(*a, **kw)
    return mock_dt


@pytest.fixture
def t0() -> datetime:
    return datetime(2026, 1, 1, 12, 0, 0, tzinfo=UTC)


@pytest.fixture
def limiter() -> RateLimiter:
    return RateLimiter()


class TestUnseenKey:

    @pytest.mark.happy_path
    def test_returns_true_for_first_request(self, limiter, t0):
        with patch('rate_limiter.datetime', make_mock_dt(t0)):
            # stub — controls clock so window calculation is reproducible
            assert limiter.check('key-new') is True

    @pytest.mark.edge
    def test_independent_keys_do_not_share_quota(self, limiter, t0):
        with patch('rate_limiter.datetime', make_mock_dt(t0)):
            # stub — controls clock so window calculation is reproducible
            for _ in range(100):
                limiter.check('key-A')
            assert limiter.check('key-B') is True


class TestWithinLimit:

    @pytest.mark.boundary
    def test_returns_true_on_100th_request(self, limiter, t0):
        with patch('rate_limiter.datetime', make_mock_dt(t0)):
            # stub — controls clock so window calculation is reproducible
            results = [limiter.check('key-A') for _ in range(100)]
        assert results[-1] is True

    @pytest.mark.happy_path
    def test_all_100_requests_return_true(self, limiter, t0):
        with patch('rate_limiter.datetime', make_mock_dt(t0)):
            # stub — controls clock so window calculation is reproducible
            results = [limiter.check('key-A') for _ in range(100)]
        assert all(results) is True


class TestLimitExceeded:

    @pytest.mark.negative
    def test_returns_false_on_101st_request(self, limiter, t0):
        with patch('rate_limiter.datetime', make_mock_dt(t0)):
            # stub — controls clock so window calculation is reproducible
            for _ in range(100):
                limiter.check('key-A')
            assert limiter.check('key-A') is False

    @pytest.mark.negative
    def test_continues_returning_false_beyond_limit(self, limiter, t0):
        with patch('rate_limiter.datetime', make_mock_dt(t0)):
            # stub — controls clock so window calculation is reproducible
            for _ in range(100):
                limiter.check('key-A')
            extra = [limiter.check('key-A') for _ in range(5)]
        assert all(r is False for r in extra)


class TestSlidingWindow:

    @pytest.mark.edge
    def test_old_requests_expire_and_allow_new_ones(self, limiter, t0):
        mock_dt = make_mock_dt(t0)
        with patch('rate_limiter.datetime', mock_dt):
            # stub — initial window at t0
            for _ in range(100):
                limiter.check('key-A')

        mock_dt.now.return_value = t0 + WINDOW + ONE_SECOND
        with patch('rate_limiter.datetime', mock_dt):
            # stub — advance clock past window expiry; old requests drop off
            assert limiter.check('key-A') is True

    @pytest.mark.boundary
    def test_request_exactly_on_window_edge_is_excluded(self, limiter, t0):
        mock_dt = make_mock_dt(t0)
        with patch('rate_limiter.datetime', mock_dt):
            # stub — initial window at t0
            for _ in range(100):
                limiter.check('key-A')

        mock_dt.now.return_value = t0 + WINDOW
        with patch('rate_limiter.datetime', mock_dt):
            # stub — exactly at window boundary; oldest request is excluded
            assert limiter.check('key-A') is True

    @pytest.mark.boundary
    def test_request_just_inside_window_still_counted(self, limiter, t0):
        mock_dt = make_mock_dt(t0)
        with patch('rate_limiter.datetime', mock_dt):
            # stub — initial window at t0
            for _ in range(100):
                limiter.check('key-A')

        # Move forward to just before the window expires
        mock_dt.now.return_value = t0 + WINDOW - ONE_SECOND
        with patch('rate_limiter.datetime', mock_dt):
            # stub — 1s before expiry; all requests still inside window
            assert limiter.check('key-A') is False

    @pytest.mark.boundary
    @pytest.mark.parametrize('offset,expected', [
        (WINDOW - ONE_SECOND, False),  # 1s before expiry — still blocked
        (WINDOW,              True),   # exactly on edge — unblocked
        (WINDOW + ONE_SECOND, True),   # 1s after expiry — unblocked
    ], ids=['just_before_expiry', 'exactly_on_edge', 'just_after_expiry'])
    def test_window_boundary_parametrized(self, limiter, t0, offset, expected):
        mock_dt = make_mock_dt(t0)
        with patch('rate_limiter.datetime', mock_dt):
            # stub — initial window at t0
            for _ in range(100):
                limiter.check('key-A')

        mock_dt.now.return_value = t0 + offset
        with patch('rate_limiter.datetime', mock_dt):
            # stub — advance to parametrized offset; verifies exact boundary semantics
            assert limiter.check('key-A') is expected
