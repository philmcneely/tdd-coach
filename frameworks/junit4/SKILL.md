# Framework Plugin: JUnit 4 (Java 8 — no Spring)

**Stack**: Java 8+ · JUnit 4.13.2 · AssertJ 3.x · Mockito 3.x
**Activation**: loaded automatically when `.tdd-coach.json` sets `"framework": "junit4"`, or when `junit` artifact (without `junit-jupiter`) is detected in `pom.xml`.

**Use this plugin for pure Java unit tests targeting Java 8 environments.** For Spring Boot tests, use the `spring-boot` plugin. For Java 11+ with JUnit 5, use the `junit5` plugin.

---

## Build Config

**Maven (`pom.xml`):**
```xml
<dependencies>
  <dependency>
    <groupId>junit</groupId>
    <artifactId>junit</artifactId>
    <version>4.13.2</version>
    <scope>test</scope>
  </dependency>
  <dependency>
    <groupId>org.mockito</groupId>
    <artifactId>mockito-core</artifactId>
    <version>3.12.4</version>
    <scope>test</scope>
  </dependency>
  <dependency>
    <groupId>org.assertj</groupId>
    <artifactId>assertj-core</artifactId>
    <version>3.24.2</version>
    <scope>test</scope>
  </dependency>
</dependencies>
```

**Compiler settings for Java 8 compatibility:**
```xml
<plugin>
  <groupId>org.apache.maven.plugins</groupId>
  <artifactId>maven-compiler-plugin</artifactId>
  <version>3.8.1</version>
  <configuration>
    <source>1.8</source>
    <target>1.8</target>
  </configuration>
</plugin>
<plugin>
  <groupId>org.apache.maven.plugins</groupId>
  <artifactId>maven-surefire-plugin</artifactId>
  <version>2.22.2</version>
</plugin>
```

---

## Test Structure

```java
// src/test/java/com/example/cart/CartTest.java
import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.junit.experimental.categories.Category;
import com.example.categories.HappyPath;
import com.example.categories.Negative;
import static org.assertj.core.api.Assertions.*;

public class CartTest {

    private Cart cart;

    @Before
    public void setUp() {
        cart = new Cart();
    }

    @Test
    @Category(HappyPath.class)
    public void shouldAddItemToEmptyCart() {
        cart.addItem(new Item("sku-1", "Widget", 9.99, 1));
        assertThat(cart.getItems()).hasSize(1);
        assertThat(cart.getItems().get(0).getId()).isEqualTo("sku-1");
    }

    @Test
    @Category(HappyPath.class)
    public void shouldIncrementQuantityForExistingItem() {
        cart.addItem(new Item("sku-1", "Widget", 9.99, 1));
        cart.addItem(new Item("sku-1", "Widget", 9.99, 2));
        assertThat(cart.getItems()).hasSize(1);
        assertThat(cart.getItems().get(0).getQty()).isEqualTo(3);
    }

    @Test
    @Category(Negative.class)
    public void shouldThrowWhenQuantityIsZero() {
        assertThatThrownBy(() -> cart.addItem(new Item("sku-1", "Widget", 9.99, 0)))
            .isInstanceOf(IllegalArgumentException.class)
            .hasMessageContaining("Quantity must be positive");
    }
}
```

> **JUnit 4 visibility requirement**: Test classes and test methods **must be `public`**. JUnit 4 uses reflection and will silently skip non-public methods. This differs from JUnit 5 where package-private is fine.

---

## Mocking with Mockito

### Which test double? (quick reference)

| Need | Use | Mockito annotation / API |
|------|-----|--------------------------|
| Dependency must exist but test doesn't care about it | **Dummy** | `@Mock` — create it, never call `given()` or `verify()` on it |
| Control what a dependency returns | **Stub** | `@Mock` + `given(dep.method()).willReturn(x)` |
| Realistic behaviour without the real thing | **Fake** | Hand-written class implementing the interface |
| Real method runs but record what was called | **Spy** | `@Spy` on a real object + `then(spy).should()` |
| Verify that a dependency was called (no real method) | **Mock** | `@Mock` + `then(dep).should().method(...)` |

> Assert on **return value** → stub. Assert on **interaction** → mock. Real behaviour + record → spy. See the `Test Doubles` section in the root SKILL.md for full examples.

> **Interface rule**: If you're reaching for a `@Mock` on an external dependency (database, HTTP client, email, queue, clock) and no interface exists yet, define one first. The SUT should depend on the interface (`CartRepository`), not the concrete class (`JpaCartRepository`). The production code wires the real implementation; the test wires the mock or fake. This is what makes the unit boundary clean and the design modular. See the root SKILL.md `## Test Doubles → Doubles as a design signal` section for the full pattern.

### Standard case — `@RunWith(MockitoJUnitRunner.class)`

```java
import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.junit.experimental.categories.Category;
import org.mockito.ArgumentCaptor;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.MockitoJUnitRunner;
import com.example.categories.HappyPath;
import com.example.categories.Negative;
import static org.mockito.BDDMockito.*;
import static org.assertj.core.api.Assertions.*;

@RunWith(MockitoJUnitRunner.class)
public class CartServiceTest {

    @Mock
    private CartRepository cartRepository;   // plain Mockito @Mock — NO Spring context

    @Mock
    private EmailService emailService;       // plain Mockito @Mock — NO Spring context

    @InjectMocks
    private CartService cartService;

    @Test
    @Category(Negative.class)
    public void shouldThrowWhenCartNotFound() {
        // stub — returns empty so we can verify the SUT raises CartNotFoundException
        given(cartRepository.findByUserId("unknown")).willReturn(Optional.empty());

        assertThatThrownBy(() -> cartService.getCart("unknown"))
            .isInstanceOf(CartNotFoundException.class)
            .hasMessage("Cart not found for user: unknown");
    }

    @Test
    @Category(HappyPath.class)
    public void shouldSendEmailWhenItemAdded() throws Exception {
        Cart cart = new Cart("user-1");
        // stub — provides a cart so the SUT can proceed past the lookup
        given(cartRepository.findByUserId("user-1")).willReturn(Optional.of(cart));
        // stub — save() must return a cart; the SUT uses the return value
        given(cartRepository.save(any())).willReturn(cart);

        cartService.addItem("user-1", new AddItemRequest("sku-1", 2));

        // mock assertion — the observable output of addItem is that an email was sent;
        //                   real EmailService.send() must NOT run (no SMTP in unit tests)
        then(emailService).should().send(argThat(email ->
            email.getTo().equals("user-1@example.com")
        ));
    }
}
```

### When using a custom runner — `@Rule MockitoRule`

JUnit 4 only allows **one `@RunWith` per class**. When you need `@RunWith(Parameterized.class)` or `@RunWith(Enclosed.class)`, you cannot also use `MockitoJUnitRunner`. Use `MockitoRule` instead:

```java
import org.junit.Rule;
import org.mockito.junit.MockitoJUnit;
import org.mockito.junit.MockitoRule;
import org.mockito.quality.Strictness;

public class CartServiceTest {

    @Rule
    public MockitoRule mockitoRule = MockitoJUnit.rule().strictness(Strictness.STRICT_STUBS);

    @Mock
    private CartRepository cartRepository;

    @InjectMocks
    private CartService cartService;

    // test methods...
}
```

> **`@Mock` vs `@MockBean`**: Use `@Mock` here. `@MockBean` is a Spring annotation and only works inside a Spring test slice (`@WebMvcTest`, `@DataJpaTest`). Using `@MockBean` in a plain JUnit test causes the test to fail to start.

---

## Lifecycle Annotations

| Annotation | When it runs | Typical use |
|------------|-------------|-------------|
| `@BeforeClass` | Once before all tests in the class | Expensive one-time setup (DB connection). **Must be `public static`**. |
| `@Before` | Before every test | Create fresh SUT instance |
| `@After` | After every test | Reset resources, close streams |
| `@AfterClass` | Once after all tests | Release shared resources. **Must be `public static`**. |

```java
@BeforeClass
public static void setUpClass() {
    // runs once; must be static
}

@Before
public void setUp() {
    // runs before each test
}

@After
public void tearDown() {
    // runs after each test
}

@AfterClass
public static void tearDownClass() {
    // runs once; must be static
}
```

---

## Parameterized Tests

JUnit 4 uses `@RunWith(Parameterized.class)` with a static `@Parameters` method and constructor injection. There is no `@ValueSource` or `@CsvSource` — parameters are passed via the constructor.

```java
import org.junit.Test;
import org.junit.runner.RunWith;
import org.junit.runners.Parameterized;
import org.junit.Rule;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.MockitoJUnit;
import org.mockito.junit.MockitoRule;
import com.example.categories.Boundary;
import java.util.Arrays;
import java.util.Collection;
import static org.assertj.core.api.Assertions.*;

@RunWith(Parameterized.class)
public class DiscountCalculatorTest {

    // Cannot use @RunWith(MockitoJUnitRunner.class) with Parameterized — use @Rule instead
    @Rule
    public MockitoRule mockitoRule = MockitoJUnit.rule();

    @Parameterized.Parameters(name = "subtotal={0} → discount={1}")
    public static Collection<Object[]> data() {
        return Arrays.asList(new Object[][] {
            { 49.99,  0.0 },
            { 100.0,  5.0 },
            { 250.0, 25.0 },
            { 500.0, 75.0 },
        });
    }

    private final double subtotal;
    private final double expectedDiscount;

    public DiscountCalculatorTest(double subtotal, double expectedDiscount) {
        this.subtotal = subtotal;
        this.expectedDiscount = expectedDiscount;
    }

    private final DiscountCalculator calc = new DiscountCalculator();

    @Test
    @Category(Boundary.class)
    public void shouldApplyCorrectDiscountTier() {
        assertThat(calc.calculate(subtotal)).isEqualTo(expectedDiscount);
    }
}
```

### Multiple parameterized groups in one file — `@RunWith(Enclosed.class)`

When a test file needs both regular tests and parameterized tests, use `Enclosed` runner with public static inner classes:

```java
import org.junit.experimental.runners.Enclosed;
import org.junit.runner.RunWith;
import org.junit.runners.Parameterized;
import org.junit.Rule;
import org.junit.Test;
import org.mockito.junit.MockitoJUnit;
import org.mockito.junit.MockitoRule;
import java.util.Arrays;
import java.util.Collection;
import static org.assertj.core.api.Assertions.*;

@RunWith(Enclosed.class)
public class CartServiceTest {

    // Non-parameterized tests group
    @RunWith(MockitoJUnitRunner.class)
    public static class StandardTests {
        @Mock CartRepository cartRepository;
        @InjectMocks CartService cartService;

        @Test
        public void shouldReturnCartForKnownUser() { ... }
    }

    // Parameterized group — note: uses @Rule, not MockitoJUnitRunner
    @RunWith(Parameterized.class)
    public static class InvalidQuantityTests {

        @Rule
        public MockitoRule mockitoRule = MockitoJUnit.rule();

        @Parameterized.Parameters(name = "qty={0}")
        public static Collection<Object[]> data() {
            return Arrays.asList(new Object[][] { {0}, {-1}, {-100} });
        }

        private final int qty;
        public InvalidQuantityTests(int qty) { this.qty = qty; }

        @Mock CartRepository cartRepository;
        @InjectMocks CartService cartService;

        @Test
        public void throwsIllegalArgumentException_forNonPositiveQuantity() {
            assertThatThrownBy(() -> cartService.addItem("u-1", "sku-1", qty))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("positive");
        }
    }
}
```

---

## Exception Testing

Two approaches are available. **Prefer AssertJ** — it allows asserting on the message, cause, and type in one chain.

### Option 1 — AssertJ (recommended)
```java
@Test
@Category(Negative.class)
public void shouldThrowWhenItemUnavailable() {
    assertThatThrownBy(() -> cartService.addItem("u-1", "sku-out", 1))
        .isInstanceOf(InsufficientStockException.class)
        .hasMessageContaining("out of stock");
}
```

### Option 2 — `@Test(expected=...)` attribute
```java
@Test(expected = InsufficientStockException.class)
@Category(Negative.class)
public void shouldThrowWhenItemUnavailable() {
    cartService.addItem("u-1", "sku-out", 1);
}
```

> Use `@Test(expected=...)` only when you don't need to inspect the exception message or cause. If in doubt, use AssertJ — it's more expressive and gives better failure messages.

---

## Naming Conventions (no @DisplayName, no @Nested)

JUnit 4 has no `@DisplayName` or `@Nested`. Use **method name prefixes** to group tests logically:

```java
// Group: addItem behaviour
public void addItem_createsNewCart_whenUserHasNoCart() { ... }
public void addItem_updatesExistingCart_whenCartExists() { ... }
public void addItem_throwsInsufficientStock_whenItemUnavailable() { ... }
public void addItem_throwsIllegalArgument_forNonPositiveQuantity() { ... }

// Group: removeItem behaviour
public void removeItem_removesItemAndSaves_whenCartExists() { ... }
public void removeItem_throwsCartNotFound_whenCartDoesNotExist() { ... }
```

Pattern: `methodUnderTest_expectedBehaviour_givenCondition`

For AC traceability, use comments:
```java
// AC-1: 1 point per $1 spent, rounded down
@Test
public void ac1_floorsPointsToWholeDollars_nineNinetyNine() { ... }
```

---

## AssertJ Cheat Sheet

```java
// Collections
assertThat(list).hasSize(3).contains("a", "b").doesNotContain("z");
assertThat(list).extracting("name").containsExactly("Alice", "Bob");

// Exceptions
assertThatThrownBy(() -> sut.doThing()).isInstanceOf(IllegalArgumentException.class);
assertThatThrownBy(() -> sut.doThing())
    .isInstanceOf(PointsAwardException.class)
    .hasCause(originalException);

// Floating point
assertThat(result).isCloseTo(0.333, within(0.001));

// Soft assertions (don't fail on first)
SoftAssertions soft = new SoftAssertions();
soft.assertThat(user.getName()).isEqualTo("Alice");
soft.assertThat(user.getEmail()).endsWith("@example.com");
soft.assertAll();
```

---

## Test Categories (`@Category`)

JUnit 4 uses marker interfaces instead of string tags. Define the interfaces once in your test source tree, then apply them with `@Category`.

### Define category interfaces (once per project)

```java
// src/test/java/com/example/categories/HappyPath.java
package com.example.categories;
public interface HappyPath {}

// src/test/java/com/example/categories/Negative.java
package com.example.categories;
public interface Negative {}

// src/test/java/com/example/categories/Edge.java
package com.example.categories;
public interface Edge {}

// src/test/java/com/example/categories/Boundary.java
package com.example.categories;
public interface Boundary {}

// src/test/java/com/example/categories/Integration.java
package com.example.categories;
public interface Integration {}
```

### Standard categories

| Interface | When to use |
|-----------|-------------|
| `HappyPath.class` | Normal / expected success flows |
| `Negative.class` | Invalid inputs, error paths, rejected operations |
| `Edge.class` | Unusual but valid inputs (null, empty, max int, unicode) |
| `Boundary.class` | Values at the exact edges of a range |
| `Integration.class` | Tests that span multiple real components |

### Example

```java
import com.example.categories.HappyPath;
import com.example.categories.Negative;
import com.example.categories.Boundary;
import com.example.categories.Edge;
import org.junit.Test;
import org.junit.experimental.categories.Category;
import org.junit.runner.RunWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.MockitoJUnitRunner;
import static org.assertj.core.api.Assertions.*;

@RunWith(MockitoJUnitRunner.class)
public class AuthServiceTest {

    @Mock private UserRepository userRepository;  // plain Mockito @Mock — NO Spring context
    @InjectMocks private AuthService authService;

    @Test
    @Category(HappyPath.class)
    public void login_returnsToken_forValidCredentials() {
        // stub — provides a user with the right password hash;
        //         test asserts on the SUT's return value (the token), not on the repo call
        when(userRepository.findByEmail("user@example.com"))
            .thenReturn(userWithPassword("hashed-correct"));

        AuthToken token = authService.login("user@example.com", "correct");

        assertThat(token).isNotNull();
    }

    @Test
    @Category(Negative.class)
    public void login_throwsUnauthorized_forWrongPassword() {
        // stub — same user returned, but we pass the wrong password to the SUT
        when(userRepository.findByEmail("user@example.com"))
            .thenReturn(userWithPassword("hashed-correct"));

        assertThatThrownBy(() -> authService.login("user@example.com", "wrong"))
            .isInstanceOf(UnauthorizedException.class);
    }

    @Test
    @Category(Negative.class)
    public void login_throwsUnauthorized_forUnknownEmail() {
        // stub — returns null to simulate no user found for this email
        when(userRepository.findByEmail("nobody@example.com")).thenReturn(null);

        assertThatThrownBy(() -> authService.login("nobody@example.com", "pass"))
            .isInstanceOf(UnauthorizedException.class);
    }

    @Test
    @Category(Boundary.class)
    public void login_allows5thFailedAttempt_notYetLocked() { ... }

    @Test
    @Category(Boundary.class)
    public void login_locksAccountOn6thConsecutiveFailure() { ... }

    @Test
    @Category({Edge.class, Boundary.class})   // multiple categories allowed
    public void login_isCaseInsensitiveForEmail() { ... }
}
```

### Filtering in Maven (pom.xml)

```xml
<plugin>
  <groupId>org.apache.maven.plugins</groupId>
  <artifactId>maven-surefire-plugin</artifactId>
  <version>2.22.2</version>
  <configuration>
    <!-- Run only negative tests -->
    <groups>com.example.categories.Negative</groups>
    <!-- Exclude integration tests from default build -->
    <excludedGroups>com.example.categories.Integration</excludedGroups>
  </configuration>
</plugin>
```

Or on the command line:
```bash
mvn test -Dgroups=com.example.categories.Negative
```

### Ask the skill to apply categories

```
Generate tests for this service. Framework: JUnit 4.
Apply @Category(HappyPath.class), @Category(Negative.class), @Category(Edge.class), or @Category(Boundary.class)
to each test method as appropriate.
Use package com.example.categories for the category interfaces.
```

---

## Common Gotchas

| Problem | Fix |
|---------|-----|
| Test class or method not `public` | JUnit 4 requires `public` on both the class and test methods — silently skips non-public. Always declare `public class` and `public void test...()`. |
| Two `@RunWith` annotations on one class | JUnit 4 only supports one runner per class. Use `@Rule MockitoRule` when using `@RunWith(Parameterized.class)` or `@RunWith(Enclosed.class)`. |
| `@BeforeClass` / `@AfterClass` method not static | These must be `public static void` — a non-static `@BeforeClass` causes an `InvalidTestClassError` at runtime. |
| No `@Nested` / no `@DisplayName` | JUnit 4 has neither. Use method name prefixes (`addItem_creates_whenNew`) for grouping; use comments for `// AC-N` traceability. |
| No `@ValueSource` / `@CsvSource` | JUnit 4 parameterized tests use `@RunWith(Parameterized.class)` + static `@Parameters` method + constructor injection. |
| Parameterized + Mockito conflict | `@RunWith(Parameterized.class)` prevents `@RunWith(MockitoJUnitRunner.class)`. Use `@Rule public MockitoRule mockitoRule = MockitoJUnit.rule()` inside the parameterized class. |
| Mockito strict stubs in JUnit 4 | `MockitoJUnit.rule().strictness(Strictness.STRICT_STUBS)` gives the same strictness as `MockitoJUnitRunner.Strict` — remove unused `when(...)` stubs or use `lenient()`. |
| `Optional` in Java 8 | `Optional` is available in Java 8 (`java.util.Optional`) — no issue. `Optional.isEmpty()` is Java 11+ — use `!optional.isPresent()` instead. |
