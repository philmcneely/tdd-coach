# Framework Plugin: Mocha + Chai (TypeScript / JavaScript)

**Stack**: TypeScript or JavaScript · Mocha 10+ · Chai 4+ · (optionally Sinon for mocks)
**Activation**: loaded automatically when `.tdd-coach.json` sets `"framework": "mocha-chai"`, or when Mocha is detected from `package.json`.

---

## When to use Mocha + Chai

- Older Node.js projects with established Mocha test suites
- Teams that prefer BDD-style (`expect(x).to.equal(y)`) over Jest's matcher style
- Projects where Chai plugins (`chai-as-promised`, `chai-http`, `chai-uuid`) are already in use
- When migrating from Jasmine (API is similar)

For new projects, prefer **Jest** (simpler config) or **Vitest** (Vite projects).

---

## File Layout

```
test/
  unit/
    cart.test.ts
  integration/
    api.test.ts
.mocharc.yml
tsconfig.json
```

**.mocharc.yml:**
```yaml
require: ts-node/register
spec: test/**/*.test.ts
timeout: 5000
```

---

## Test Structure — Chai `expect`

```typescript
import { expect } from 'chai';
import { Cart } from '../../src/cart';

describe('Cart', () => {
  let cart: Cart;

  beforeEach(() => {
    cart = new Cart();
  });

  describe('#addItem', () => {
    it('should add an item to an empty cart', () => {
      cart.addItem({ id: 'sku-1', name: 'Widget', price: 9.99, qty: 1 });
      expect(cart.items).to.have.length(1);
      expect(cart.items[0].id).to.equal('sku-1');
    });

    it('should increment quantity when item already exists', () => {
      cart.addItem({ id: 'sku-1', name: 'Widget', price: 9.99, qty: 1 });
      cart.addItem({ id: 'sku-1', name: 'Widget', price: 9.99, qty: 2 });
      expect(cart.items).to.have.length(1);
      expect(cart.items[0].qty).to.equal(3);
    });

    it('should throw when quantity is not positive', () => {
      expect(() =>
        cart.addItem({ id: 'sku-1', name: 'Widget', price: 9.99, qty: 0 })
      ).to.throw('Quantity must be positive');
    });
  });
});
```

---

## Chai Assertion Styles

Chai supports three styles. **Pick one and stick with it.**

| Style | Example | When to use |
|-------|---------|-------------|
| `expect` | `expect(x).to.equal(5)` | Recommended — explicit, composable |
| `should` | `x.should.equal(5)` | Reads naturally but fails on `null`/`undefined` |
| `assert` | `assert.equal(x, 5)` | TDD-style, similar to Node's `assert` |

---

## Async Tests

> **ESM vs CJS**: Mocha projects are often CommonJS. Use the form that matches your project's module system.
>
> ESM (`"type": "module"` in package.json or `.mjs` files):
> ```typescript
> import chaiAsPromised from 'chai-as-promised';
> ```
> CJS (default Node.js, most older Mocha projects):
> ```typescript
> const chaiAsPromised = require('chai-as-promised');
> ```

```typescript
import { expect } from 'chai';
import chaiAsPromised from 'chai-as-promised';
import chai from 'chai';

chai.use(chaiAsPromised);

describe('UserService', () => {
  it('should return user by id', async () => {
    const user = await userService.getById('user-1');
    expect(user.email).to.equal('alice@example.com');
  });

  it('should reject with NotFound on unknown id', async () => {
    await expect(userService.getById('unknown')).to.be.rejectedWith('Not found');
  });
});
```

---

## Mocking with Sinon

```typescript
import sinon from 'sinon';
import { expect } from 'chai';
import * as emailService from '../../src/emailService';

describe('OrderService', () => {
  let sendStub: sinon.SinonStub;

  beforeEach(() => {
    sendStub = sinon.stub(emailService, 'send').resolves(undefined);
  });

  afterEach(() => {
    sinon.restore();    // always restore stubs after each test
  });

  it('should send confirmation email on order creation', async () => {
    await orderService.create({ userId: 'u-1', items: [] });
    expect(sendStub.calledOnce).to.be.true;
    expect(sendStub.firstCall.args[0]).to.include({ to: 'u-1@example.com' });
  });
});
```

---

## Chai HTTP (API tests)

```typescript
import chaiHttp from 'chai-http';
import chai from 'chai';
import app from '../../src/app';

chai.use(chaiHttp);
const { request } = chai;

describe('GET /api/cart/:userId', () => {
  it('should return 200 with cart data', async () => {
    const res = await request(app).get('/api/cart/user-1');
    expect(res).to.have.status(200);
    expect(res.body.items).to.be.an('array');
  });

  it('should return 404 for unknown user', async () => {
    const res = await request(app).get('/api/cart/unknown');
    expect(res).to.have.status(404);
  });
});
```

---

## Common Gotchas

| Problem | Fix |
|---------|-----|
| `should` style fails on null values | Use `expect` style — `null.should.equal(...)` throws a TypeError |
| `chai-as-promised` not working | Must call `chai.use(chaiAsPromised)` before any test runs — do it in a shared setup file |
| `sinon.restore()` not called | Stubs leak between tests; always call in `afterEach` |
| Timeout on async test | Increase `timeout` in `.mocharc.yml` or use `this.timeout(10000)` in the test |
| TypeScript decorators not working | Ensure `ts-node` uses `esModuleInterop: true` and `experimentalDecorators: true` |
| ESM import fails in CJS project | Use `const x = require('chai-as-promised')` not `import x from ...` — check your `package.json` for `"type": "module"` |

---

## .tdd-coach.json for this stack

```json
{
  "language": "typescript",
  "framework": "mocha-chai",
  "assertionLibrary": "chai",
  "mockLibrary": "sinon",
  "variant": "chai-http"
}
```

The `variant` field switches between `chai-http` (Express/Koa API testing) and the default (unit tests only).
