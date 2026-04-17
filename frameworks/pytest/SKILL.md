# Framework Plugin: Pytest (Python)

**Stack**: Python 3.9+ · Pytest 7+
**Activation**: loaded automatically when `.tdd-coach.json` sets `"framework": "pytest"`, or when Pytest is detected from `pyproject.toml` / `requirements*.txt` / imports.

---

## File Layout

```
src/
  cart/
    __init__.py
    cart.py

tests/
  conftest.py           ← shared fixtures
  unit/
    test_cart.py
  integration/
    test_cart_api.py

pyproject.toml          ← or setup.cfg / pytest.ini
```

**pyproject.toml:**
```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "--strict-markers -q"
```

---

## Test Structure

```python
# tests/unit/test_cart.py
import pytest
from src.cart import Cart

class TestCartAddItem:
    @pytest.mark.happy_path
    def test_adds_item_to_empty_cart(self):
        cart = Cart()
        cart.add_item(id='sku-1', name='Widget', price=9.99, qty=1)
        assert len(cart.items) == 1
        assert cart.items[0].id == 'sku-1'

    @pytest.mark.happy_path
    def test_increments_quantity_when_item_exists(self):
        cart = Cart()
        cart.add_item(id='sku-1', name='Widget', price=9.99, qty=1)
        cart.add_item(id='sku-1', name='Widget', price=9.99, qty=2)
        assert len(cart.items) == 1
        assert cart.items[0].qty == 3

    @pytest.mark.negative
    def test_raises_when_quantity_not_positive(self):
        cart = Cart()
        with pytest.raises(ValueError, match='Quantity must be positive'):
            cart.add_item(id='sku-1', name='Widget', price=9.99, qty=0)
```

---

## Parametrize

Use `@pytest.mark.parametrize` when the same assertion logic applies across multiple input values. One parametrize replaces many copy-paste test methods.

```python
import pytest
from src.pricing import calculate_discount

@pytest.mark.boundary
@pytest.mark.parametrize('subtotal,expected_discount', [
    (49.99,  0.0),    # just below minimum — no discount
    (100.0,  5.0),    # 5% tier entry
    (100.01, 5.0005), # just above 5% threshold
    (250.0, 25.0),    # 10% tier entry
    (499.99, 49.999), # just below 15% tier
    (500.0, 75.0),    # 15% tier entry
    (999.99, 149.999),# well above max tier
])
def test_discount_tiers(subtotal, expected_discount):
    assert calculate_discount(subtotal) == pytest.approx(expected_discount, rel=1e-4)
```

---

## Fixtures (conftest.py)

```python
# tests/conftest.py
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from src.db import Base

@pytest.fixture(scope='session')
def db_engine():
    engine = create_engine('sqlite:///:memory:')
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()

@pytest.fixture
def db_session(db_engine):
    """Each test gets a clean, rolled-back session.

    SQLAlchemy 2.x: use Session(engine) directly — the bind= kwarg was removed in 2.0.
    SQLAlchemy 1.4: Session(bind=engine) still works.
    """
    # SQLAlchemy 2.x compatible:
    SessionLocal = sessionmaker(bind=db_engine)
    session = SessionLocal()
    yield session
    session.rollback()
    session.close()

@pytest.fixture
def sample_cart():
    """Pre-populated Cart for tests that need existing data."""
    from src.cart import Cart
    cart = Cart()
    cart.add_item(id='sku-1', name='Widget', price=9.99, qty=2)
    return cart
```

> **SQLAlchemy version note**: `Session(bind=engine)` was removed in SQLAlchemy 2.0. Use `sessionmaker(bind=engine)` instead (works on both 1.4 and 2.x). If you are on 2.x only, the idiomatic form is `with Session(engine) as session:` — but the `sessionmaker` pattern above works across versions.

---

## Mocking with `unittest.mock`

### Which test double? (quick reference)

| Need | Use | `unittest.mock` tool |
|------|-----|----------------------|
| Dependency must exist but test doesn't care about it | **Dummy** | `MagicMock()` — create it, never assert on it |
| Control what a dependency returns | **Stub** | `monkeypatch.setattr` / `patch` + `return_value` |
| Realistic behaviour without the real thing | **Fake** | Hand-written class — e.g. `FakeRepository` with a dict |
| Real method runs but record what was called | **Spy** | `patch.object(..., wraps=real_obj.method)` |
| Verify that a dependency was called (no real method) | **Mock** | `MagicMock()` + `assert_called_once_with(...)` |

> Assert on **return value** → stub. Assert on **interaction** → mock. Real behaviour + record → spy. See the `Test Doubles` section in the root SKILL.md for full examples.

> **Interface rule**: If you're patching an external dependency (database, HTTP client, email, queue, clock) and no abstract base class or `Protocol` exists yet, define one first. The SUT should depend on the abstraction (`PaymentGateway`), not the concrete import (`stripe`). The production code wires the real implementation; the test patches or injects the fake. This is what makes the unit boundary clean and the design modular. See the root SKILL.md `## Test Doubles → Doubles as a design signal` section for the full pattern.

```python
from unittest.mock import MagicMock, patch, AsyncMock

# Patch a dependency for a single test
@pytest.mark.happy_path
def test_sends_email_on_order_creation(monkeypatch):
    # mock — the observable output of create() is that an email is sent;
    #         we verify the interaction (who it was sent to), not a return value.
    #         The real send() must NOT run — no SMTP in unit tests.
    mock_send = MagicMock()
    monkeypatch.setattr('src.email_service.send', mock_send)

    order_service.create(user_id='u-1', items=[])

    mock_send.assert_called_once()
    assert mock_send.call_args.kwargs['to'] == 'u-1@example.com'

# Class-level patch with context manager
@pytest.mark.negative
def test_payment_gateway_failure():
    # stub (via side_effect) — forces a TimeoutError so we can verify that
    #                          the SUT wraps it in a PaymentError correctly.
    #                          Not a mock: we are not asserting charge was called.
    with patch('src.payment.gateway.charge', side_effect=TimeoutError):
        with pytest.raises(PaymentError, match='Gateway timeout'):
            payment_service.process(amount=100.0, card_token='tok_123')
```

---

## Async Tests (pytest-asyncio)

```python
import pytest

@pytest.mark.asyncio
@pytest.mark.happy_path
async def test_fetch_user():
    user = await user_service.get_by_id('user-1')
    assert user.email == 'alice@example.com'

@pytest.mark.negative
@pytest.mark.asyncio
async def test_raises_on_not_found():
    with pytest.raises(UserNotFound):
        await user_service.get_by_id('unknown')
```

Requires `pytest-asyncio` and `asyncio_mode = "auto"` in `pyproject.toml` for less boilerplate.

---

## Hypothesis (Property-Based Testing)

```python
from hypothesis import given, strategies as st
from src.serializers import serialize, deserialize

@given(st.text())
def test_roundtrip_serialization_preserves_value(data):
    """Serializing then deserializing must always return the original string."""
    assert deserialize(serialize(data)) == data

@given(st.floats(min_value=0, max_value=999999, allow_nan=False))
@pytest.mark.boundary
def test_discount_never_exceeds_subtotal(subtotal):
    discount = calculate_discount(subtotal)
    assert 0 <= discount <= subtotal
```

---

## Coverage Configuration

```toml
# pyproject.toml
[tool.coverage.run]
source = ["src"]
omit = ["src/__main__.py", "src/migrations/*"]

[tool.coverage.report]
fail_under = 80
show_missing = true
```

Run:
```bash
pytest --cov=src --cov-report=term-missing --cov-report=lcov:coverage/lcov.info
```

---

## Common Gotchas

| Problem | Fix |
|---------|-----|
| `fixture 'x' not found` | Check fixture scope: session fixtures can't use function-scope fixtures |
| Parametrize test names unreadable | Use `ids=` parameter: `@pytest.mark.parametrize('x', [...], ids=['zero', 'min', 'max'])` |
| `patch` not applying | Patch at the import path, not the definition path: patch `'src.order.send'` not `'src.email.send'` |
| Async test hangs | Use `@pytest.mark.asyncio` and ensure no missing `await` in the SUT |
| Flaky database tests | Use `scope='function'` fixtures with rollback, not `scope='session'` with shared state |

---

## Test Categories (Markers)

Tag generated tests by scenario type using `@pytest.mark`. This lets you run subsets (e.g. `pytest -m negative`) and produces clearer test reports.

### Standard markers

| Marker | When to use |
|--------|-------------|
| `@pytest.mark.happy_path` | Normal / expected success flows |
| `@pytest.mark.negative` | Invalid inputs, error paths, rejected operations |
| `@pytest.mark.edge` | Unusual but valid inputs (None, empty string, max int, unicode) |
| `@pytest.mark.boundary` | Values at the exact edges of a range (0, 1, limit-1, limit, limit+1) |
| `@pytest.mark.integration` | Tests that span multiple real components |

### Example

```python
import pytest
from src.auth import login

@pytest.mark.happy_path
def test_login_returns_token_for_valid_credentials():
    response = login("user@example.com", "correct-password")
    assert response.status_code == 200
    assert response.token is not None

@pytest.mark.negative
def test_login_returns_401_for_wrong_password():
    response = login("user@example.com", "wrong-password")
    assert response.status_code == 401

@pytest.mark.negative
def test_login_returns_401_for_unknown_email():
    response = login("nobody@example.com", "password")
    assert response.status_code == 401

@pytest.mark.boundary
def test_rate_limiter_allows_exactly_100th_request(rate_limiter):
    for _ in range(99):
        rate_limiter.check("key-1")
    # 100th should still pass
    assert rate_limiter.check("key-1") is True

@pytest.mark.boundary
@pytest.mark.negative
def test_rate_limiter_blocks_101st_request(rate_limiter):
    for _ in range(100):
        rate_limiter.check("key-1")
    with pytest.raises(RateLimitExceeded):
        rate_limiter.check("key-1")

@pytest.mark.edge
def test_discount_handles_zero_subtotal(service):
    assert service.calculate(0.0) == 0.0

@pytest.mark.edge
def test_discount_handles_none_promo_code(service):
    assert service.apply_code(None) == 0.0
```

### Register markers to suppress warnings

Add to `pyproject.toml`:

```toml
[tool.pytest.ini_options]
markers = [
    "happy_path: tests for normal expected success flows",
    "negative: tests for invalid inputs and error paths",
    "edge: tests for unusual but valid inputs",
    "boundary: tests at the exact edges of input ranges",
    "integration: tests that span multiple real components",
]
```

### Filtering

```bash
pytest -m happy_path                  # only happy path tests
pytest -m negative                    # only negative tests
pytest -m "negative or boundary"      # negative + boundary
pytest -m "not integration"           # everything except integration
pytest -m negative -v                 # verbose output
```

### Ask the skill to apply markers

```
Generate tests for this function. Framework: Pytest.
Tag each test with @pytest.mark.happy_path, @pytest.mark.negative, @pytest.mark.edge, or @pytest.mark.boundary as appropriate.
```

---

## Variants

```json
{ "framework": "pytest", "variant": "django" }
```
Activates Django-specific patterns: `pytest-django`, `@pytest.mark.django_db`, `django_db_setup`, `Client`, `RequestFactory`.

```json
{ "framework": "pytest", "variant": "fastapi" }
```
Activates FastAPI-specific patterns: `TestClient`, dependency overrides, async test client (`httpx.AsyncClient`).

```json
{ "framework": "pytest", "variant": "flask" }
```
Activates Flask-specific patterns: `app.test_client()`, request context, `flask.testing.FlaskClient`.
