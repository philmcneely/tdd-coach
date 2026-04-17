# Framework Plugin: Playwright (UI Component TDD)

**Stack**: TypeScript · Playwright 1.40+ · Component isolation (Storybook / test page / dev server)
**Activation**: loaded automatically when `.tdd-coach.json` sets `"framework": "playwright"`, or when Playwright imports are detected in test files.

---

## What This Plugin Covers

TDD at the **UI component layer** — write a failing Playwright test that specifies expected behaviour, then implement the component to make it pass. This is not full E2E testing; the focus is a single component or page section in isolation.

Use Playwright TDD when:
- Behaviour is hard to unit test (DOM interactions, focus management, animations, accessibility)
- The component has complex user interaction sequences (multi-step forms, drag-and-drop, keyboard nav)
- You need to verify accessible names and ARIA roles, not just text content

Use Jest/Vitest unit tests instead when the logic is pure (no DOM required).

---

## Setup — How to Mount Components for Testing

Playwright tests need a URL to navigate to. For component TDD there are two approaches:

### Option A — Dedicated test route in your dev server (simplest)

Add a test-only route to your dev server that mounts the component with query-param-driven props. This keeps your test harness inside your existing stack.

**Next.js example:**
```tsx
// app/test/cart-summary/page.tsx  (exclude from production build with an env guard)
import CartSummary from '@/components/CartSummary';

export default function TestPage({ searchParams }: { searchParams: Record<string, string> }) {
  if (process.env.NODE_ENV === 'production') return null;
  return (
    <CartSummary
      items={parseInt(searchParams.items ?? '0')}
      total={parseFloat(searchParams.total ?? '0')}
    />
  );
}
```

Then in your test: `await page.goto('/test/cart-summary?items=3&total=29.97');`

**Vite + React example:**
```tsx
// src/test-pages/CartSummaryTest.tsx
import CartSummary from '../components/CartSummary';
const params = new URLSearchParams(window.location.search);
export default () => <CartSummary items={+params.get('items')!} total={+params.get('total')!} />;
```
Add a route in your dev-only router pointing to this page.

### Option B — Storybook

If you use Storybook, point Playwright at your story URL directly:

```typescript
// tests/cart-summary.spec.ts
await page.goto('http://localhost:6006/iframe.html?id=components-cartsummary--populated&viewMode=story');
```

Or use `@storybook/test-runner` which runs Playwright under the hood per story.

### Option C — Playwright Component Testing (experimental)

`@playwright/experimental-ct-react` (and Vue/Svelte equivalents) mounts components directly without a dev server:

```typescript
import { test, expect } from '@playwright/experimental-ct-react';
import CartSummary from './CartSummary';

test('should show item count', async ({ mount }) => {
  const component = await mount(<CartSummary items={3} total={29.97} />);
  await expect(component.getByTestId('item-count')).toHaveText('3 items');
});
```

This is the cleanest approach but requires additional setup. See [Playwright CT docs](https://playwright.dev/docs/test-components).

---

## Setup — Config

```typescript
// playwright.config.ts
import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: './tests',
  use: {
    baseURL: 'http://localhost:3000',
    screenshot: 'only-on-failure',
    trace: 'retain-on-failure',
  },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] } },
    { name: 'mobile-safari', use: { ...devices['iPhone 14'] } },
  ],
});
```

---

## Component Test Structure

```typescript
// tests/cart-summary.spec.ts
import { test, expect } from '@playwright/test';

test.describe('CartSummary component', () => {

  // Each test navigates to the component mounted in isolation
  // Test page accepts query params to control initial state
  // e.g. /test/cart-summary?items=3&total=29.97

  test('should display item count and formatted total', async ({ page }) => {
    await page.goto('/test/cart-summary?items=3&total=29.97');

    await expect(page.getByTestId('item-count')).toHaveText('3 items');
    await expect(page.getByTestId('cart-total')).toHaveText('$29.97');
  });

  test('should show empty state when cart has 0 items', async ({ page }) => {
    await page.goto('/test/cart-summary?items=0&total=0');

    await expect(page.getByTestId('empty-message')).toBeVisible();
    await expect(page.getByTestId('cart-total')).not.toBeVisible();
  });

  test('should apply discount code and update total', async ({ page }) => {
    await page.goto('/test/cart-summary?items=2&total=50.00');

    await page.getByTestId('discount-input').fill('SAVE10');
    await page.getByTestId('apply-discount').click();

    await expect(page.getByTestId('cart-total')).toHaveText('$45.00');
    await expect(page.getByTestId('discount-badge')).toContainText('SAVE10');
  });

  test('should show error when invalid discount code is applied', async ({ page }) => {
    await page.goto('/test/cart-summary?items=2&total=50.00');

    await page.getByTestId('discount-input').fill('BADCODE');
    await page.getByTestId('apply-discount').click();

    await expect(page.getByTestId('discount-error')).toHaveText('Invalid discount code');
    await expect(page.getByTestId('cart-total')).toHaveText('$50.00');  // total unchanged
  });
});
```

---

## Locator Strategies

Prefer locators in this order (most resilient to least):

```typescript
// 1. Role-based (best — accessible and intent-revealing)
page.getByRole('button', { name: 'Apply discount' })
page.getByRole('textbox', { name: 'Discount code' })

// 2. Label-based
page.getByLabel('Discount code')

// 3. data-testid (acceptable for component isolation)
page.getByTestId('discount-input')

// 4. Text content (fragile — breaks on copy changes)
page.getByText('Apply discount')

// 5. CSS selectors (worst — fragile, not semantic)
page.locator('.discount-btn')   // ← avoid
```

---

## User Interaction Patterns

```typescript
// Text input
await page.getByLabel('Email').fill('user@example.com');

// Click
await page.getByRole('button', { name: 'Submit' }).click();

// Keyboard navigation
await page.keyboard.press('Tab');
await page.keyboard.press('Enter');

// Select / dropdown
await page.getByLabel('Country').selectOption('AU');

// Checkbox
await page.getByLabel('Accept terms').check();
await expect(page.getByLabel('Accept terms')).toBeChecked();

// File upload
await page.getByLabel('Upload').setInputFiles('/path/to/file.pdf');

// Drag and drop
await page.getByTestId('draggable-item').dragTo(page.getByTestId('drop-zone'));
```

---

## Accessibility Assertions

```typescript
test('should have accessible names on all interactive elements', async ({ page }) => {
  await page.goto('/test/cart-summary?items=2&total=50.00');

  // All buttons must have accessible names
  const buttons = page.getByRole('button');
  for (const btn of await buttons.all()) {
    const name = await btn.getAttribute('aria-label')
      ?? await btn.textContent();
    expect(name?.trim()).toBeTruthy();
  }
});

test('should announce discount error to screen readers', async ({ page }) => {
  await page.goto('/test/cart-summary?items=2&total=50.00');
  await page.getByTestId('discount-input').fill('BADCODE');
  await page.getByTestId('apply-discount').click();

  // Error message must be in an aria-live region
  const error = page.getByTestId('discount-error');
  await expect(error).toHaveAttribute('aria-live', 'polite');
  await expect(error).toBeVisible();
});

test('should support keyboard-only navigation', async ({ page }) => {
  await page.goto('/test/cart-summary?items=2&total=50.00');

  // Tab to discount input and apply with keyboard
  await page.keyboard.press('Tab');
  await page.keyboard.type('SAVE10');
  await page.keyboard.press('Tab');  // move to Apply button
  await page.keyboard.press('Enter');

  await expect(page.getByTestId('cart-total')).toHaveText('$45.00');
});
```

---

## Network Mocking

```typescript
test('should show error when discount API is unavailable', async ({ page }) => {
  // Intercept and mock the discount validation API
  await page.route('**/api/discount/validate', route =>
    route.fulfill({ status: 503, body: 'Service Unavailable' })
  );

  await page.goto('/test/cart-summary?items=2&total=50.00');
  await page.getByTestId('discount-input').fill('SAVE10');
  await page.getByTestId('apply-discount').click();

  await expect(page.getByTestId('discount-error'))
    .toHaveText('Could not validate code — try again later');
});

test('should log analytics event when item is removed', async ({ page }) => {
  const analyticsEvents: string[] = [];

  // Capture outgoing analytics calls
  await page.route('**/analytics/event', async (route) => {
    const body = await route.request().postDataJSON();
    analyticsEvents.push(body.event);
    await route.fulfill({ status: 200 });
  });

  await page.goto('/test/cart-summary?items=2&total=50.00');
  await page.getByTestId('remove-item-sku-1').click();

  expect(analyticsEvents).toContain('cart.item_removed');
});
```

---

## Visual Regression (Optional)

```typescript
test('should match approved screenshot for populated cart', async ({ page }) => {
  await page.goto('/test/cart-summary?items=3&total=29.97');
  await expect(page).toHaveScreenshot('cart-summary-populated.png');
});
```

Run with `--update-snapshots` to approve new baselines: `npx playwright test --update-snapshots`

---

## Common Gotchas

| Problem | Fix |
|---------|-----|
| `getByRole` not finding element | Check ARIA role with `npx playwright codegen` or accessibility inspector |
| Test flaky on `click()` | Use `await expect(btn).toBeEnabled()` before clicking; element may not be interactive yet |
| `fill()` clears field, `type()` appends | Use `fill()` to set a value; use `press('Control+a')` + `fill()` to replace |
| Network mock not applying | `page.route()` must be called before `page.goto()` |
| Screenshot diff on CI vs local | Set a fixed viewport in `playwright.config.ts`; disable animations with `page.addInitScript` |
| Element visible but not in DOM yet | Use `await expect(el).toBeVisible()` before asserting attributes |

---

## .tdd-coach.json for this stack

```json
{
  "framework": "playwright",
  "language": "typescript",
  "componentMount": "test-page",
  "baseURL": "http://localhost:3000"
}
```

`componentMount` options:
- `"test-page"` — components mounted at a dedicated test route in your dev server
- `"storybook"` — components mounted in Storybook stories (`http://localhost:6006`)
- `"playwright-ct"` — using `@playwright/experimental-ct-*` for framework-native component mounting (React, Vue, Svelte)
