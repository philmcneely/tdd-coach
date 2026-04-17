# Writing Your Own Framework Plugins

You don't need to fork or modify the `tdd-coach` skill to add a new framework, override a built-in one, or enforce team conventions. Everything is driven by files you own.

---

## Three Ways to Customize

| Goal | How |
|------|-----|
| Use a built-in framework with your team's style (naming, comments, structure) | Add a `variant` entry pointing to your own plugin file |
| Replace a built-in plugin entirely (e.g. swap the Jest plugin for yours) | Drop an `override` plugin in your project's `.tdd-coach/` directory |
| Add a completely new framework (Spock, NUnit, RSpec, etc.) | Create a new plugin file and register it in `.tdd-coach.json` |

---

## Option 1 — Team Conventions on Top of a Built-in Framework

You like the Jest plugin but your team has specific rules: JSDoc comments on every test, `given_when_then` naming, always use `it.each` for parametrized tests.

Create a file anywhere in your project — convention is `.tdd-coach/conventions.md`:

```
my-project/
  .tdd-coach/
    conventions.md    ← your team rules, applied on top of the built-in plugin
  package.json
  .tdd-coach.json
```

**`.tdd-coach.json`:**
```json
{
  "framework": "jest",
  "conventions": {
    "namingStyle": "given_when_then",
    "extraInstructions": ".tdd-coach/conventions.md"
  }
}
```

**`.tdd-coach/conventions.md`** — write it in plain English or show examples. Claude reads this file and applies it to everything it generates:

```markdown
# Team Test Conventions

## Naming
All test names follow: given_<state>_when_<action>_then_<outcome>
Examples:
  given_empty_cart_when_add_item_then_item_count_is_one
  given_invalid_password_when_login_then_returns_401

## Comments
Every describe block gets a one-line JSDoc comment explaining what is under test.
Every it() block gets an inline comment on the first assertion explaining why that
specific value is expected — not what the assertion does.

Example:
  /**
   * Cart.addItem — manages item collection and quantity aggregation
   */
  describe('Cart.addItem', () => {
    it('given_empty_cart_when_add_item_then_item_count_is_one', () => {
      cart.addItem({ id: 'sku-1', qty: 1 });
      expect(cart.items).toHaveLength(1); // first item — list must not be empty
    });
  });

## Parametrized tests
Always use it.each() for tests with more than 2 input variations.
Never write separate it() blocks for the same logic with different values.

## Mocking
Never use jest.mock() at module level. Always use jest.spyOn() inside beforeEach.
Always call jest.restoreAllMocks() in afterEach.
```

That's it. No changes to the skill. The `extraInstructions` path is read by the skill before generating tests, and those rules are applied on top of the built-in Jest plugin.

---

## Option 2 — Replace a Built-in Plugin Entirely

You want to completely replace the Jest plugin — maybe your team has migrated away from some patterns it shows, or you want to enforce a radically different structure.

Create `.tdd-coach/frameworks/jest/SKILL.md` in your project:

```
my-project/
  .tdd-coach/
    frameworks/
      jest/
        SKILL.md    ← your replacement plugin — shadows the built-in one
  package.json
  .tdd-coach.json
```

**`.tdd-coach.json`:**
```json
{
  "framework": "jest",
  "pluginDir": ".tdd-coach/frameworks"
}
```

When `pluginDir` is set, the skill looks there **first** before falling back to the built-in `frameworks/` directory. If it finds `.tdd-coach/frameworks/jest/SKILL.md` it uses that and ignores the built-in version entirely.

Your replacement `SKILL.md` can be as minimal or detailed as you like — you're not required to cover everything the built-in plugin covers. Write only what matters for your team.

**Minimal example** — just enforce structure, trust Claude for the rest:

```markdown
# Jest Plugin — Acme Corp Standards

## File location
All test files go in `__tests__/` next to the source file. Never co-located in src/.

## Test structure
- One describe per class or module
- One it() per behaviour — never test two things in one it()
- Use it.each() for any test with more than one data variation

## Mocking
- Only jest.spyOn() — never jest.mock() at module level
- Always jest.restoreAllMocks() in afterEach

## Assertions
- Use expect().toEqual() for objects, expect().toBe() for primitives
- Never use expect().toBeTruthy() — always assert the specific value

## Comments
- No test should need a comment to explain what it tests — the name should be enough
- If you need a comment, rename the test instead
```

---

## Option 3 — A Completely New Framework (Spock, NUnit, RSpec, etc.)

### Example: Spock (Groovy / Java)

**Step 1** — create your plugin file. Put it in the skill's `frameworks/` directory if you want it available in all projects, or in your project's `.tdd-coach/frameworks/` if it's project-specific.

**`frameworks/spock/SKILL.md`** (or `.tdd-coach/frameworks/spock/SKILL.md`):

```markdown
# Framework Plugin: Spock (Groovy / Java)

**Stack**: Java 11+ / Groovy 4+ · Spock Framework 2.3+
**Activation**: loaded when .tdd-coach.json sets "framework": "spock"

## Build Config (Maven)
Add to pom.xml:
  <dependency>
    <groupId>org.spockframework</groupId>
    <artifactId>spock-core</artifactId>
    <version>2.3-groovy-4.0</version>
    <scope>test</scope>
  </dependency>

## Test Structure
Spock uses Groovy specification classes. Each feature method is one test.
The when/then blocks replace JUnit assertions.

  class CartSpec extends Specification {

    def "should add item to empty cart"() {
      given: "an empty cart"
        def cart = new Cart()

      when: "an item is added"
        cart.addItem(new Item("sku-1", "Widget", 9.99, 1))

      then: "the cart contains exactly one item"
        cart.items.size() == 1
        cart.items[0].id == "sku-1"
    }

    def "should throw when quantity is not positive"() {
      when:
        cart.addItem(new Item("sku-1", "Widget", 9.99, qty))

      then:
        thrown(IllegalArgumentException)

      where:
        qty << [0, -1, -100]
    }
  }

## Data-Driven Tests (where blocks)
Use where: blocks instead of @ParameterizedTest. Spock generates one
test per row automatically.

  def "should apply correct discount tier"() {
    expect:
      calc.calculate(subtotal) == discount

    where:
      subtotal | discount
      49.99    | 0.0
      100.0    | 5.0
      250.0    | 25.0
      500.0    | 75.0
  }

## Mocking
Spock has built-in mocks — no Mockito needed (though you can use it).

  def cartRepository = Mock(CartRepository)
  def cartService = new CartService(cartRepository)

  def "should throw when cart not found"() {
    given:
      cartRepository.findByUserId("u-1") >> Optional.empty()

    when:
      cartService.getCart("u-1")

    then:
      thrown(CartNotFoundException)
  }

## Interaction verification
  then:
    1 * emailService.send({ it.to == "user@example.com" })
    0 * _   // no other interactions

## Common Gotchas
- Feature method names are strings — use descriptive sentences, not camelCase
- then: blocks are assertions — no need for assert keyword
- >> is the stub operator (returns value); >>> returns different values per call
- Mock() is strict (verifies calls); Stub() is lenient (only returns values)
```

**Step 2** — register it in `.tdd-coach.json`:

```json
{
  "language": "java",
  "framework": "spock"
}
```

If the plugin is in your project's `.tdd-coach/frameworks/spock/SKILL.md`, also add:
```json
{
  "pluginDir": ".tdd-coach/frameworks"
}
```

That's all. No changes to the skill repo required.

---

## Plugin File Structure

A plugin `SKILL.md` can contain whatever sections are useful for your framework. These are the ones the skill looks for (all optional — include only what's relevant):

| Section heading | What to put in it |
|-----------------|-------------------|
| `## File Layout` | Where test files go relative to source |
| `## Test Structure` | Full example of a well-structured test file |
| `## Mocking Patterns` | How to mock dependencies in this framework |
| `## Async Tests` | How to handle async/Promise/Future tests |
| `## Parametrized / Data-Driven Tests` | How to test multiple input combinations |
| `## Coverage Configuration` | How to generate coverage reports |
| `## Common Gotchas` | Table of frequent mistakes and fixes |
| `## Variants` | Sub-variants and what changes for each |

You don't need all of them. A plugin that only has `## Test Structure` and `## Common Gotchas` is perfectly valid — Claude fills in the gaps from its own knowledge.

---

## Plugin Resolution Order

When the skill loads a framework plugin, it checks in this order:

1. `<project-root>/<pluginDir>/<framework>/SKILL.md` — project-local override (highest priority)
2. `<skill-install-dir>/frameworks/<framework>/SKILL.md` — built-in plugin
3. Claude's built-in knowledge of the framework — fallback if no plugin file exists

This means:
- Your project override always wins
- Built-in plugins provide good defaults without any config
- Unknown frameworks still work — just without a plugin file

---

## Sharing Plugins Across Projects

If you want your Spock plugin (or your team Jest conventions) available in **all** your projects without copying files:

Install the skill at the **user level** and put your custom plugins there:

```
~/.claude/skills/tdd-coach/
  frameworks/
    spock/
      SKILL.md          ← available in every project
    jest/
      SKILL.md          ← replaces built-in Jest plugin everywhere
  SKILL.md
  ...
```

Or keep the built-in Jest plugin and add your conventions as a separate file:

```
~/.claude/skills/tdd-coach/
  my-conventions.md     ← reference this in each project's .tdd-coach.json
```

`.tdd-coach.json` in any project:
```json
{
  "framework": "jest",
  "conventions": {
    "extraInstructions": ".tdd-coach/conventions.md"
  }
}
```

> **Path rules**: `extraInstructions` must be a path **relative to your project root** (same directory as `.tdd-coach.json`). Absolute paths work on the machine where you set them up but break on other developers' machines. Tilde expansion (`~/`) is not supported — never use it here.

---

## Quick Reference — What to Put Where

| What you want | Where to put it | What to set in .tdd-coach.json |
|---------------|----------------|-------------------------------|
| Team naming/comment conventions | `.tdd-coach/conventions.md` | `"conventions.extraInstructions": ".tdd-coach/conventions.md"` |
| Override Jest plugin for this project | `.tdd-coach/frameworks/jest/SKILL.md` | `"pluginDir": ".tdd-coach/frameworks"` |
| New framework for this project only | `.tdd-coach/frameworks/spock/SKILL.md` | `"framework": "spock", "pluginDir": ".tdd-coach/frameworks"` |
| New framework for all your projects | `~/.claude/skills/tdd-coach/frameworks/spock/SKILL.md` | `"framework": "spock"` |
| Override a built-in for all projects | `~/.claude/skills/tdd-coach/frameworks/jest/SKILL.md` | nothing — auto-loaded |
