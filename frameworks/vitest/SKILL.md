# Framework Plugin: Vitest (TypeScript / JavaScript)

**Stack**: TypeScript or JavaScript · Vitest 0.34+ · Vite projects (Vue, React+Vite, SvelteKit, etc.)
**Activation**: loaded automatically when `.tdd-coach.json` sets `"framework": "vitest"`, or when Vitest is detected from `package.json` / imports.

---

## Why Vitest over Jest

Vitest runs inside the Vite pipeline — same config, same transforms, same aliases. No separate Babel/ts-jest setup. Native ESM. Typically 10–30× faster for watch mode in Vite projects.

Use Jest when: the project is not Vite-based, or you need Jest-specific ecosystem (e.g. `jest-circus`, `jest-circus-allure-reporter`).

---

## File Layout

```
src/
  cart/
    cart.ts
    cart.test.ts     ← or cart.spec.ts — both work
vitest.config.ts
```

---

## Test Structure

```typescript
import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';
import { Cart } from '../cart';

describe('Cart', () => {
  let cart: Cart;

  beforeEach(() => {
    cart = new Cart();
  });

  afterEach(() => {
    vi.clearAllMocks();    // vi is the Vitest equivalent of jest
  });

  it('should add item to cart', () => {
    cart.addItem({ id: 'sku-1', qty: 1, price: 9.99 });
    expect(cart.items).toHaveLength(1);
  });

  it('should throw for invalid quantity', () => {
    expect(() => cart.addItem({ id: 'sku-1', qty: -1, price: 9.99 }))
      .toThrow('Quantity must be positive');
  });
});
```

> **Note**: The API is intentionally Jest-compatible. `describe`, `it`, `expect`, `beforeEach`, `afterEach` all work identically. The only difference is `vi` instead of `jest` for mocking, and the import source is `'vitest'` not `'@jest/globals'`.

---

## Mocking with `vi`

```typescript
import { vi } from 'vitest';

// Mock a module
vi.mock('../emailService', () => ({
  send: vi.fn().mockResolvedValue(undefined),
}));

// Spy on a method
import * as emailService from '../emailService';
const spy = vi.spyOn(emailService, 'send').mockResolvedValue(undefined);

// Fake timers
vi.useFakeTimers();
vi.advanceTimersByTime(3000);
vi.useRealTimers();
```

---

## In-source Testing

Vitest supports tests embedded directly in source files — useful for small utility modules:

```typescript
// src/utils/format.ts
export function formatCurrency(amount: number): string {
  return `$${amount.toFixed(2)}`;
}

// Only included in test runs, stripped from production builds
if (import.meta.vitest) {
  const { it, expect } = import.meta.vitest;
  it('formats to 2 decimal places', () => {
    expect(formatCurrency(9.9)).toBe('$9.90');
  });
}
```

---

## Async Tests

Identical to Jest:

```typescript
it('should fetch order', async () => {
  const order = await orderService.getById('ord-1');
  expect(order.status).toBe('pending');
});

it('should reject on 404', async () => {
  await expect(orderService.getById('gone')).rejects.toThrow('Not found');
});
```

---

## Coverage Configuration

```typescript
// vitest.config.ts
import { defineConfig } from 'vitest/config';

export default defineConfig({
  test: {
    coverage: {
      provider: 'v8',   // or 'istanbul'
      reporter: ['text', 'lcov'],
      thresholds: {
        lines: 80,
        branches: 70,
        functions: 90,
      },
      include: ['src/**/*.ts'],
      exclude: ['src/**/*.d.ts', 'src/main.ts'],
    },
  },
});
```

Run: `npx vitest run --coverage`

---

## Common Gotchas

| Problem | Fix |
|---------|-----|
| `vi is not defined` | Import `vi` from `'vitest'` explicitly |
| Path aliases not resolving | Add `resolve.alias` in `vitest.config.ts` (or set `root` to share Vite config) |
| Tests run but mocks not applied | Ensure `vi.mock(...)` is at the top of the file — Vitest hoists it like Jest |
| ESM module mocking failing | Use `vi.mock` with factory; avoid mocking ES modules with default exports without factory |
| `window` / DOM APIs missing | Add `environment: 'jsdom'` to `vitest.config.ts` test options |

---

## Variants

```json
{ "framework": "vitest", "variant": "vue" }
```
Activates Vue-specific patterns: `@vue/test-utils`, `mount`, `shallowMount`, `wrapper.find`, `wrapper.trigger`.

```json
{ "framework": "vitest", "variant": "svelte" }
```
Activates Svelte-specific patterns: `@testing-library/svelte`, `render`, `fireEvent`.
