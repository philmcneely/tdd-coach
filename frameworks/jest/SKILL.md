# Framework Plugin: Jest (TypeScript / JavaScript)

**Stack**: TypeScript or JavaScript · Jest 29+ · Node.js / React / Next.js
**Activation**: loaded automatically when `.tdd-coach.json` sets `"framework": "jest"`, or when Jest is detected from `package.json` / imports.

---

## Step 0 — Check TypeScript strict mode

Before generating any test code, look for `tsconfig.json` (or `tsconfig.*.json`) in the project root.

- If `"strict": true` is set (or `"useUnknownInCatchVariables": true`) → **strict mode is on**. Apply the strict-mode rules throughout this plugin.
- If `"strict": false` or the file doesn't exist → assume lenient mode.
- If you cannot read the tsconfig, ask: `"Does your project use TypeScript strict mode (strict: true in tsconfig)?"` — the answer changes the generated catch patterns.

**Why this matters:** In strict mode, caught errors are typed `unknown` rather than `any`. Code like `.catch(e => e)` produces `e: unknown`, and accessing `e.someProperty` is a compile error. The generated tests must use the patterns in the **Strict mode** column below.

| Pattern | Lenient (`strict: false`) | Strict (`strict: true`) |
|---|---|---|
| Catch and inspect exception | `.catch(e => e)` then `err.field` | `.catch((e: unknown) => e) as SpecificException` then `err.field` |
| Callback with inferred param | `async (id) => ...` | `async (id: string) => ...` (explicit type) |
| Re-throw with type guard | not needed | `if (e instanceof Foo) throw e;` |

---

---

## File Layout Conventions

```
src/
  cart/
    cart.ts
    cart.test.ts        ← co-located (preferred for small projects)

tests/                  ← separate test folder (common in larger codebases)
  unit/
  integration/
jest.config.ts
```

Import style: `import { Cart } from '../cart'` (not require).

---

## Test Structure

```typescript
import { describe, it, expect, beforeEach, afterEach, jest } from '@jest/globals';
import { Cart } from '../src/cart';

describe('Cart', () => {
  let cart: Cart;

  beforeEach(() => {
    cart = new Cart();
  });

  afterEach(() => {
    jest.clearAllMocks();   // clears call history but keeps mock implementation
    // clearAllMocks vs resetAllMocks vs restoreAllMocks — choose carefully:
    // clearAllMocks()   → clears call counts/args. Mock implementation stays. Use when you want to track calls fresh each test but keep the mock returning the same value.
    // resetAllMocks()   → also removes the mock implementation (mockResolvedValue, etc.). Safest for preventing cross-test contamination.
    // restoreAllMocks() → restores original implementation. Only works for jest.spyOn() mocks, not jest.fn().
    // Recommendation: use resetAllMocks() in most projects, or set 'resetMocks: true' in jest.config.ts to apply globally.
  });

  describe('addItem', () => {
    it('[happy-path] should add a new item to an empty cart', () => {
      cart.addItem({ id: 'sku-1', name: 'Widget', price: 9.99, qty: 1 });
      expect(cart.items).toHaveLength(1);
      expect(cart.items[0]).toMatchObject({ id: 'sku-1', qty: 1 });
    });

    it('[happy-path] should increment quantity when item already exists', () => {
      cart.addItem({ id: 'sku-1', name: 'Widget', price: 9.99, qty: 1 });
      cart.addItem({ id: 'sku-1', name: 'Widget', price: 9.99, qty: 2 });
      expect(cart.items).toHaveLength(1);
      expect(cart.items[0].qty).toBe(3);
    });

    it('[negative] should throw when quantity is zero or negative', () => {
      expect(() =>
        cart.addItem({ id: 'sku-1', name: 'Widget', price: 9.99, qty: 0 })
      ).toThrow('Quantity must be positive');
    });
  });
});
```

---

## Mocking Patterns

### Which test double? (quick reference)

| Need | Use | Jest tool |
|------|-----|-----------|
| Dependency must exist but test doesn't care about it | **Dummy** | `{ method: jest.fn() }` — create it, never assert on it |
| Control what a dependency returns | **Stub** | `mockFn.mockReturnValue(x)` / `mockResolvedValue(x)` |
| Realistic behaviour without the real thing | **Fake** | Hand-written object or class with real logic |
| Real method runs but record what was called | **Spy** | `jest.spyOn(obj, 'method')` — no `.mockReturnValue()` |
| Verify that a dependency was called (no real method) | **Mock** | `jest.fn()` + `expect(fn).toHaveBeenCalledWith(...)` |

> Assert on **return value** → stub. Assert on **interaction** → mock. Real behaviour + record → spy. See the `Test Doubles` section in the root SKILL.md for full examples.

> **Interface rule**: If you're mocking an external dependency (HTTP client, email service, database, queue, clock) and the SUT imports the concrete module directly, consider extracting an interface or injecting the dependency instead. The SUT should depend on an abstraction — a TypeScript interface or injected constructor parameter — not a hard import of `stripe` or `nodemailer`. This makes `jest.mock()` unnecessary: you inject a stub or fake object directly. See the root SKILL.md `## Test Doubles → Doubles as a design signal` section for the full pattern.

### Module mocks

```typescript
// Auto-mock an entire module
jest.mock('../src/emailService');

// Manual mock with implementation
jest.mock('../src/paymentGateway', () => ({
  // stub — returns a canned success response so tests can verify how the
  //         SUT reacts to a successful charge, without hitting a real gateway.
  charge: jest.fn().mockResolvedValue({ success: true, transactionId: 'txn-123' }),
}));
```

### Spy on methods

```typescript
import * as emailService from '../src/emailService';

// spy — the real emailService.send() will still execute (serialisation, formatting
//       are part of what we're testing). We record the call so we can verify
//       the recipient address AFTER the SUT runs.
const sendSpy = jest.spyOn(emailService, 'send').mockResolvedValue(undefined);
// ⚠️ Adding .mockResolvedValue() here turns it into a mock — the real send() won't run.
//    Remove it if you need the real implementation to execute.
// ... run code ...
expect(sendSpy).toHaveBeenCalledWith(
  expect.objectContaining({ to: 'user@example.com' })
);
```

### Timer mocks

```typescript
beforeEach(() => jest.useFakeTimers());
afterEach(() => jest.useRealTimers());

  it('retries after 5 seconds', () => {
    // spy — real retry() must run; we just want to verify it was called
    //        after the timer fires (confirms the delay is wired correctly).
    const spy = jest.spyOn(service, 'retry');
    jest.advanceTimersByTime(5000);
    expect(spy).toHaveBeenCalledTimes(1);
  });
```

### Time-window assertions (rolling windows, 24h lookbacks, expiry)

When code queries a time range relative to "now", fix the clock and assert the window shape:

```typescript
it('queries transfers within the last 24 hours', async () => {
  const now = new Date('2025-06-15T12:00:00.000Z');
  jest.useFakeTimers().setSystemTime(now);

  // stub — returns empty list so the SUT doesn't fail on missing data;
  //         we're testing the time window shape, not the transfer logic.
  transferRepo.getTransfersInLast24Hours.mockResolvedValue([]);
  // stub — provides a known customer so the SUT can proceed past the lookup.
  customerRepo.getById.mockResolvedValue({ id: 'u-1', tier: 'standard' });

  await service.canTransfer('u-1', 5000);

  // mock assertion — verifies the SUT passed the correct window to the repo.
  expect(transferRepo.getTransfersInLast24Hours).toHaveBeenCalledWith(
    'u-1',
    expect.objectContaining({
      from: new Date('2025-06-14T12:00:00.000Z'),  // exactly 24h before now
      to: now,
    }),
  );

  jest.useRealTimers();
});
```

**Rules:**
- Always call `jest.useRealTimers()` after the test (or in `afterEach`) — fake timers leak into subsequent tests
- Use `jest.useFakeTimers().setSystemTime(date)` (Jest 27+); older: `jest.setSystemTime(date)` after `jest.useFakeTimers()`
- Pin to a specific ISO date string so the test is deterministic across time zones
- For rolling windows, assert both the `from` (now minus window) and `to` (now) values
- `expect.objectContaining` is safe when the call passes additional fields you don't care about

---

## Exception Shape Conventions

When a service throws a typed exception, the test defines the exception's field contract. **Be explicit and consistent — the test is the spec.**

### Naming fields in custom exceptions

Use `camelCase` property names. Prefer full-word names over abbreviations — they appear in stack traces and logs:

```typescript
// Good — clear, searchable, consistent
class TransferLimitExceededException extends Error {
  constructor(
    public readonly remainingLimitCents: number,   // NOT remainingLimit, NOT remaining
    public readonly attemptedAmountCents: number,  // NOT attemptedAmount, NOT amount
    public readonly customerId: string,
  ) {
    super(`Transfer would exceed daily limit. Remaining: ${remainingLimitCents} cents`);
    this.name = 'TransferLimitExceededException';
  }
}
```

### Asserting exception shape in tests

```typescript
// Assert the exception type
await expect(service.canTransfer('u-1', 200_000)).rejects.toThrow(
  TransferLimitExceededException,
);

// Assert specific fields — catch and inspect the thrown instance
// ✅ Lenient mode (strict: false or JavaScript) — 'e' is implicitly 'any'
const err = await service.canTransfer('u-1', 200_000).catch(e => e);
expect(err).toBeInstanceOf(TransferLimitExceededException);
expect(err.remainingLimitCents).toBe(30_000);

// ✅ Strict mode (strict: true in tsconfig) — 'e' is 'unknown', must cast
const err = await service.canTransfer('u-1', 200_000)
  .catch((e: unknown) => e) as TransferLimitExceededException;
expect(err).toBeInstanceOf(TransferLimitExceededException);
expect(err.remainingLimitCents).toBe(30_000);

// Or use expect.objectContaining inside rejects.toThrow (works in both modes)
await expect(service.canTransfer('u-1', 200_000)).rejects.toThrow(
  expect.objectContaining({
    remainingLimitCents: 30_000,
    attemptedAmountCents: 200_000,
  }),
);
```

**Rules:**
- Pick one naming convention per project and document it — the RED phase test defines the contract, so the name you use in the test becomes the name in the implementation
- Always include `Cents` / `Ms` / `Bytes` suffix for numeric fields with units — avoids ambiguity when the domain mixes currencies or time units
- `toThrow(expect.objectContaining(...))` works in Jest 29+; for older versions use the `.catch()` pattern
- Always assert `err instanceof SpecificException` in addition to field values — `toThrow('message string')` only checks the message, not the type
- **In strict mode**: always annotate callback parameters explicitly — `async (id: string) =>` not `async (id) =>`

---

## Async Tests

```typescript
// async/await (preferred)
it('[happy-path] should fetch user by id', async () => {
  const user = await userService.getById('user-1');
  expect(user.email).toBe('alice@example.com');
});

// Rejected promises
it('[negative] should throw on 404', async () => {
  await expect(userService.getById('nonexistent')).rejects.toThrow('Not found');
});
```

---

## Snapshot Testing

Use sparingly — snapshots are useful for stable serialised output (CLI text, API response shapes). Avoid for components that change frequently.

```typescript
it('should serialise cart to expected JSON shape', () => {
  cart.addItem({ id: 'sku-1', name: 'Widget', price: 9.99, qty: 1 });
  expect(cart.toJSON()).toMatchSnapshot();
});
```

---

## Coverage Configuration

```typescript
// jest.config.ts
export default {
  collectCoverageFrom: ['src/**/*.ts', '!src/**/*.d.ts'],
  coverageThresholds: {
    global: { lines: 80, branches: 70, functions: 90 },
  },
  coverageReporters: ['text', 'lcov'],
};
```

Run: `npx jest --coverage`

---

## Mocking Anti-Patterns

Before adding a mock, run through these gate checks. Skipping them is the most common source of tests that pass for the wrong reason.

### Gate: before mocking any dependency

1. **What side effects does the real method have?** Write them down.
2. **Does this test depend on any of those side effects?** If yes, mock at a lower level — mock the slow/external operation, not the method the test logic relies on.
3. **Do I understand what the test actually needs?** If unsure, run the test against the real implementation first to see what it actually exercises, then mock minimally.

Red flags — stop and reconsider:
- "I'll mock this to be safe"
- "This might be slow, better mock it"
- Mock setup is longer than the test assertions

### Anti-pattern: testing mock behaviour, not real behaviour

```typescript
// ❌ BAD — verifies that a mock was called, not that behaviour is correct
test('checkout calls paymentService.process', async () => {
  const mockPayment = { process: jest.fn().mockResolvedValue({ ok: true }) };
  await checkout(cart, mockPayment);
  expect(mockPayment.process).toHaveBeenCalledWith(cart.total);
});

// ✅ GOOD — verifies observable outcome through the public interface
test('checkout returns confirmed status for valid cart', async () => {
  const result = await checkout(cart, paymentMethod);
  expect(result.status).toBe('confirmed');
});
```

The warning sign: your test breaks when you rename an internal method but the user-facing behaviour is unchanged. That test was testing implementation, not behaviour.

### Anti-pattern: incomplete mocks

```typescript
// ❌ BAD — partial mock hides downstream failures
const mockResponse = { status: 'success', data: { userId: '123' } };
// breaks silently when code later accesses response.metadata.requestId

// ✅ GOOD — mirror the real response structure completely
const mockResponse = {
  status: 'success',
  data: { userId: '123', name: 'Alice' },
  metadata: { requestId: 'req-789', timestamp: 1234567890 },
};
```

If you're creating a mock response, check the actual API contract and include all fields downstream code might access.

### Anti-pattern: test-only methods in production classes

```typescript
// ❌ BAD — destroy() only exists for test cleanup, pollutes the class
class Session {
  async destroy() { /* cleans up test state */ }
}
afterEach(() => session.destroy());

// ✅ GOOD — cleanup lives in test utilities, production class stays clean
// test-utils/sessionHelpers.ts
export async function cleanupSession(session: Session) { /* ... */ }
afterEach(() => cleanupSession(session));
```

Before adding any method to a production class, ask: "Is this only called from tests?" If yes, move it to a test utility file.

---

## Common Gotchas

| Problem | Fix |
|---------|-----|
| `Cannot find module` on path aliases (`@/`) | Add `moduleNameMapper` to `jest.config.ts` matching `tsconfig.paths` |
| Mocks not cleared between tests | Add `jest.clearAllMocks()` in `afterEach` or set `clearMocks: true` in config |
| `window is not defined` | Set `testEnvironment: 'jsdom'` in `jest.config.ts` for browser code |
| ESM imports failing | Set `transform` with `ts-jest` or `babel-jest`; ensure `"type": "module"` handling |
| Flaky async tests | Always `await` Promises; never leave floating `.catch()` |
| Mock state leaking between tests | Use `resetAllMocks()` not `clearAllMocks()` — or set `resetMocks: true` in `jest.config.ts` |
| `TS18046: 'e' is of type 'unknown'` on `.catch(e => e)` | Strict mode: use `.catch((e: unknown) => e) as SpecificException` — see strict-mode table above |
| `TS7006: Parameter implicitly has 'any' type` in callbacks | Strict mode: annotate all callback params — `async (id: string) =>` not `async (id) =>` |

---

## Auto-Run Tests on Save (Claude Code Hook)

To get immediate RED/GREEN feedback during a TDD cycle, add a `PostToolUse` hook to `.claude/settings.json` in your project. Claude will automatically run the test suite after every file write:

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit|Write",
        "command": "npx jest --no-coverage --watchAll=false 2>&1 | tail -20"
      }
    ]
  }
}
```

**When to use this:** During active RED→GREEN cycles when you want Claude to self-verify each phase without you running tests manually. Omit it (or use `--testPathPattern`) on large codebases where a full test run after every edit is too slow.

---

## Test Categories (describe grouping + name prefixes)

Jest has no built-in tag system. The skill uses `describe` blocks for grouping and `[tag]` prefixes in test names so you can filter with `--testNamePattern`.

### Standard tags

| Tag | When to use |
|-----|-------------|
| `[happy-path]` | Normal / expected success flows |
| `[negative]` | Invalid inputs, error paths, rejected operations |
| `[edge]` | Unusual but valid inputs (null, empty, max value, unicode) |
| `[boundary]` | Values at the exact edges of a range |
| `[integration]` | Tests that span multiple real modules |

### Example

```typescript
describe('AuthService', () => {

  describe('happy path', () => {
    it('[happy-path] returns token for valid credentials', async () => {
      const result = await auth.login('user@example.com', 'correct');
      expect(result.token).toBeDefined();
    });
  });

  describe('negative scenarios', () => {
    it('[negative] returns 401 for wrong password', async () => {
      await expect(auth.login('user@example.com', 'wrong')).rejects.toThrow(UnauthorizedError);
    });

    it('[negative] returns 401 for unknown email', async () => {
      await expect(auth.login('nobody@example.com', 'pass')).rejects.toThrow(UnauthorizedError);
    });

    it('[negative] returns 423 for locked account', async () => {
      await expect(auth.login('locked@example.com', 'pass')).rejects.toThrow(AccountLockedError);
    });
  });

  describe('boundary conditions', () => {
    it('[boundary] allows exactly 5th failed attempt before locking', async () => {
      for (let i = 0; i < 4; i++) {
        await auth.login('user@example.com', 'wrong').catch(() => {});
      }
      // 5th attempt — still 401, not yet locked
      await expect(auth.login('user@example.com', 'wrong')).rejects.toThrow(UnauthorizedError);
    });

    it('[boundary] locks account on 6th consecutive failure', async () => {
      for (let i = 0; i < 5; i++) {
        await auth.login('user@example.com', 'wrong').catch(() => {});
      }
      await expect(auth.login('user@example.com', 'wrong')).rejects.toThrow(AccountLockedError);
    });
  });

  describe('edge cases', () => {
    it('[edge] handles email with + sign in local part', async () => {
      const result = await auth.login('user+tag@example.com', 'correct');
      expect(result.token).toBeDefined();
    });

    it('[edge] is case-insensitive for email', async () => {
      const result = await auth.login('USER@EXAMPLE.COM', 'correct');
      expect(result.userId).toBe('user-1');
    });
  });

});
```

### Filtering

```bash
# Run only happy path tests
npx jest --testNamePattern="\[happy-path\]"

# Run only negative tests
npx jest --testNamePattern="\[negative\]"

# Run negative + boundary
npx jest --testNamePattern="\[negative\]|\[boundary\]"

# Run everything except integration
npx jest --testNamePattern="^(?!.*\[integration\]).*"
```

### Ask the skill to apply tags

```
Generate tests for this service. Framework: Jest, TypeScript.
Tag each test name with [happy-path], [negative], [edge], or [boundary] as appropriate and group them in describe blocks.
```

---

## Variants

If your project uses **Jest + React Testing Library**, add to your `.tdd-coach.json`:

```json
{
  "framework": "jest",
  "variant": "react-testing-library"
}
```

This activates React-specific patterns: `render`, `screen`, `userEvent`, `waitFor`.

If your project uses **Jest + Supertest** for Express API tests:

```json
{
  "framework": "jest",
  "variant": "supertest"
}
```
