# Framework Plugin: JUnit 5 (Java — no Spring)

**Stack**: Java 11+ · JUnit Jupiter 5.9+ · AssertJ · Mockito 5+
**Activation**: loaded automatically when `.tdd-coach.json` sets `"framework": "junit5"`, or when JUnit 5 imports are detected in Java test files.

**Use this plugin for pure Java unit tests with no Spring context.** For Spring Boot controller/repository/service tests, use the `spring-boot` plugin instead.

---

## Build Config

**Maven (`pom.xml`):**
```xml
<dependencies>
  <dependency>
    <groupId>org.junit.jupiter</groupId>
    <artifactId>junit-jupiter</artifactId>
    <version>5.10.0</version>
    <scope>test</scope>
  </dependency>
  <dependency>
    <groupId>org.assertj</groupId>
    <artifactId>assertj-core</artifactId>
    <version>3.25.0</version>
    <scope>test</scope>
  </dependency>
  <dependency>
    <groupId>org.mockito</groupId>
    <artifactId>mockito-core</artifactId>
    <version>5.7.0</version>
    <scope>test</scope>
  </dependency>
</dependencies>
```

---

## Test Structure

```java
// src/test/java/com/example/cart/CartTest.java
import org.junit.jupiter.api.*;
import static org.assertj.core.api.Assertions.*;

class CartTest {

    private Cart cart;

    @BeforeEach
    void setUp() {
        cart = new Cart();
    }

    @Test
    @Tag("happy-path")
    @DisplayName("should add a new item to an empty cart")
    void shouldAddItemToEmptyCart() {
        cart.addItem(new Item("sku-1", "Widget", 9.99, 1));
        assertThat(cart.getItems()).hasSize(1);
        assertThat(cart.getItems().get(0).getId()).isEqualTo("sku-1");
    }

    @Test
    @Tag("happy-path")
    @DisplayName("should increment quantity when item already exists")
    void shouldIncrementQuantityForExistingItem() {
        cart.addItem(new Item("sku-1", "Widget", 9.99, 1));
        cart.addItem(new Item("sku-1", "Widget", 9.99, 2));
        assertThat(cart.getItems()).hasSize(1);
        assertThat(cart.getItems().get(0).getQty()).isEqualTo(3);
    }

    @Test
    @Tag("negative")
    @DisplayName("should throw IllegalArgumentException when quantity is zero")
    void shouldThrowWhenQuantityIsZeroOrNegative() {
        assertThatThrownBy(() -> cart.addItem(new Item("sku-1", "Widget", 9.99, 0)))
            .isInstanceOf(IllegalArgumentException.class)
            .hasMessageContaining("Quantity must be positive");
    }
}
```

---

## Parametrized Tests

```java
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import static org.assertj.core.api.Assertions.*;

class DiscountCalculatorTest {

    private final DiscountCalculator calc = new DiscountCalculator();

    @ParameterizedTest(name = "subtotal={0} → discount={1}")
    @CsvSource({
        "49.99,  0.0",
        "100.0,  5.0",
        "250.0, 25.0",
        "500.0, 75.0",
    })
    @Tag("boundary")
    void shouldApplyCorrectDiscountTier(double subtotal, double expectedDiscount) {
        assertThat(calc.calculate(subtotal)).isEqualTo(expectedDiscount);
    }

    @ParameterizedTest
    @ValueSource(doubles = {-0.01, -1.0, -999.0})
    @Tag("negative")
    void shouldRejectNegativeSubtotals(double subtotal) {
        assertThatThrownBy(() -> calc.calculate(subtotal))
            .isInstanceOf(IllegalArgumentException.class);
    }
}
```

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

```java
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import static org.mockito.BDDMockito.*;
import static org.assertj.core.api.Assertions.*;

@ExtendWith(MockitoExtension.class)     // no need for MockitoAnnotations.openMocks()
class CartServiceTest {

    @Mock
    private CartRepository cartRepository;    // plain Mockito @Mock — NO Spring context

    @Mock
    private EmailService emailService;        // plain Mockito @Mock — NO Spring context

    @InjectMocks
    private CartService cartService;

    @Test
    @Tag("negative")
    void shouldThrowWhenCartNotFound() {
        // stub — returns empty so we can verify the SUT raises CartNotFoundException
        given(cartRepository.findByUserId("unknown")).willReturn(Optional.empty());

        assertThatThrownBy(() -> cartService.getCart("unknown"))
            .isInstanceOf(CartNotFoundException.class)
            .hasMessage("Cart not found for user: unknown");
    }

    @Test
    @Tag("happy-path")
    void shouldSendEmailWhenItemAdded() throws Exception {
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

> **`@Mock` vs `@MockBean`**: Use `@Mock` here. `@MockBean` is a Spring annotation and only works inside a Spring test slice (`@WebMvcTest`, `@DataJpaTest`). Using `@MockBean` in a plain JUnit test causes the test to fail to start.

---

## Nested Tests

```java
@DisplayName("CartService")
class CartServiceTest {

    @Nested
    @DisplayName("getCart()")
    class GetCart {
        @Test
        void shouldReturnCartForKnownUser() { ... }
        @Test
        void shouldThrowForUnknownUser() { ... }
    }

    @Nested
    @DisplayName("addItem()")
    class AddItem {
        @Test
        void shouldAddNewItem() { ... }
        @Test
        void shouldIncrementExistingItem() { ... }
        @Test
        void shouldRejectNegativeQuantity() { ... }
    }
}
```

---

## Lifecycle Annotations

| Annotation | When it runs | Typical use |
|------------|-------------|-------------|
| `@BeforeAll` | Once before all tests in the class | Expensive one-time setup (DB connection) |
| `@BeforeEach` | Before every test | Create fresh SUT instance |
| `@AfterEach` | After every test | Reset mocks, close resources |
| `@AfterAll` | Once after all tests | Release shared resources |

---

## AssertJ Cheat Sheet

```java
// Collections
assertThat(list).hasSize(3).contains("a", "b").doesNotContain("z");
assertThat(list).extracting("name").containsExactly("Alice", "Bob");

// Exceptions
assertThatThrownBy(() -> sut.doThing()).isInstanceOf(IllegalArgumentException.class);
assertThatExceptionOfType(NullPointerException.class).isThrownBy(() -> sut.doThing());

// Floating point
assertThat(result).isCloseTo(0.333, within(0.001));

// Soft assertions (don't fail on first)
SoftAssertions soft = new SoftAssertions();
soft.assertThat(user.getName()).isEqualTo("Alice");
soft.assertThat(user.getEmail()).endsWith("@example.com");
soft.assertAll();
```

---

## Test Categories (`@Tag`)

JUnit 5 `@Tag` is a first-class feature. Apply it to individual tests or entire `@Nested` classes. Maven Surefire and Gradle both support tag-based filtering.

### Standard tags

| Tag | When to use |
|-----|-------------|
| `"happy-path"` | Normal / expected success flows |
| `"negative"` | Invalid inputs, error paths, rejected operations |
| `"edge"` | Unusual but valid inputs (null, empty, max value) |
| `"boundary"` | Values at the exact edges of a range |
| `"integration"` | Tests that span multiple real components |

### Example

```java
import org.junit.jupiter.api.*;
import static org.assertj.core.api.Assertions.*;

@ExtendWith(MockitoExtension.class)
class AuthServiceTest {

    @Mock private UserRepository userRepository;  // plain Mockito @Mock — NO Spring context
    @InjectMocks private AuthService authService;

    @Test
    @Tag("happy-path")
    @DisplayName("returns token for valid credentials")
    void shouldReturnTokenForValidCredentials() {
        // stub — provides a user with the right password hash;
        //         test asserts on the SUT's return value (the token), not on the repo call
        given(userRepository.findByEmail("user@example.com"))
            .willReturn(Optional.of(userWithPassword("hashed-correct")));

        AuthToken token = authService.login("user@example.com", "correct");

        assertThat(token).isNotNull();
        assertThat(token.getUserId()).isEqualTo("user-1");
    }

    // Tag an entire @Nested class
    @Nested
    @Tag("negative")
    @DisplayName("login() — error paths")
    class LoginErrorPaths {

        @Test
        @DisplayName("returns 401 for wrong password")
        void shouldReturn401ForWrongPassword() {
            // stub — same user, but wrong password passed to SUT
            given(userRepository.findByEmail("user@example.com"))
                .willReturn(Optional.of(userWithPassword("hashed-correct")));

            assertThatThrownBy(() -> authService.login("user@example.com", "wrong"))
                .isInstanceOf(UnauthorizedException.class);
        }

        @Test
        @DisplayName("returns 401 for unknown email — no user enumeration")
        void shouldReturn401ForUnknownEmail() {
            // stub — returns empty to simulate no account for this email
            given(userRepository.findByEmail("nobody@example.com")).willReturn(Optional.empty());

            assertThatThrownBy(() -> authService.login("nobody@example.com", "pass"))
                .isInstanceOf(UnauthorizedException.class);
        }
    }

    // Tag individual tests in a mixed @Nested class
    @Nested
    @DisplayName("login() — rate limiting")
    class LoginRateLimiting {

        @Test
        @Tag("boundary")
        @DisplayName("allows exactly the 5th failed attempt (not yet locked)")
        void shouldAllow5thFailedAttempt() { ... }

        @Test
        @Tag("boundary")
        @DisplayName("locks account on 6th consecutive failure")
        void shouldLockAccountOn6thFailure() { ... }

        @Test
        @Tag("edge")
        @DisplayName("resets counter after successful login")
        void shouldResetCounterAfterSuccess() { ... }
    }
}
```

### Filtering in Maven (pom.xml)

```xml
<plugin>
  <groupId>org.apache.maven.plugins</groupId>
  <artifactId>maven-surefire-plugin</artifactId>
  <version>3.1.2</version>
  <configuration>
    <!-- Run only negative tests -->
    <groups>negative</groups>
    <!-- Exclude integration tests from the default build -->
    <excludedGroups>integration</excludedGroups>
  </configuration>
</plugin>
```

Or on the command line:
```bash
mvn test -Dgroups=negative
mvn test -Dgroups="negative | boundary"
mvn test -DexcludedGroups=integration
```

### Ask the skill to apply tags

```
Generate tests for this service. Framework: JUnit 5.
Apply @Tag("happy-path"), @Tag("negative"), @Tag("edge"), or @Tag("boundary") to each test method as appropriate.
Tag entire @Nested classes when all tests in a group share the same category.
```

---

## Common Gotchas

| Problem | Fix |
|---------|-----|
| `@ExtendWith(MockitoExtension.class)` missing | Mocks not injected; method-level `@Mock` doesn't auto-inject without the extension |
| Test method not public | JUnit 5 doesn't require `public` — but `private` methods won't run. Use package-private. |
| Parametrized test name not showing | Add `name = "..."` attribute to `@ParameterizedTest` |
| `@BeforeAll` method not static | Must be `static` unless using `@TestInstance(Lifecycle.PER_CLASS)` |
| Mockito strict stubbing failures | Remove `given(...)` calls for stubs not used in the test — or use `lenient()` selectively |
