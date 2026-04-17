# Framework Plugin: Spring Boot Tests

**Stack**: Java 11+ · Spring Boot 2.7+ / 3.x · JUnit 5 · Mockito · AssertJ
**Activation**: loaded automatically when `.tdd-coach.json` sets `"framework": "spring-boot"`, or when Spring Boot test annotations are detected in Java test files.

---

## The Golden Rule: Use the Narrowest Slice

Loading `@SpringBootTest` for every test is the most common cause of slow Spring test suites. Each `@SpringBootTest` starts the full application context — which can take 30–90 seconds. Use slice annotations to load only what you need.

| What to test | Annotation | Loads |
|--------------|-----------|-------|
| REST controller | `@WebMvcTest(MyController.class)` | Web layer + MockMvc. No DB. |
| JPA repository | `@DataJpaTest` | JPA + H2 in-memory. No web. |
| Service / domain logic | Plain JUnit 5 + `@Mock` | Nothing. Pure unit test. |
| Security filters | `@WebMvcTest` + `@WithMockUser` | Web layer + Spring Security |
| Full integration | `@SpringBootTest` | Full context. Use sparingly. |

---

## Controller Tests (`@WebMvcTest`)

```java
@WebMvcTest(CartController.class)
class CartControllerTest {

    @Autowired
    private MockMvc mockMvc;

    @MockBean                             // Spring-managed mock: replaces bean in context
    private CartService cartService;      // NOT @Mock — that is plain Mockito with no Spring

    @Autowired
    private ObjectMapper objectMapper;

    @Test
    @DisplayName("GET /api/cart/{userId} → 200 with cart body")
    void shouldReturn200ForValidUser() throws Exception {
        CartDto dto = new CartDto("user-1", List.of());
        given(cartService.getCart("user-1")).willReturn(dto);

        mockMvc.perform(get("/api/cart/user-1")
                .contentType(MediaType.APPLICATION_JSON))
            .andExpect(status().isOk())
            .andExpect(jsonPath("$.userId").value("user-1"))
            .andExpect(jsonPath("$.items").isArray());
    }

    @Test
    @DisplayName("GET /api/cart/{userId} → 404 when cart not found")
    void shouldReturn404WhenCartNotFound() throws Exception {
        given(cartService.getCart("unknown"))
            .willThrow(new CartNotFoundException("unknown"));

        mockMvc.perform(get("/api/cart/unknown"))
            .andExpect(status().isNotFound());
    }

    @Test
    @DisplayName("POST /api/cart/{userId}/items → 400 for invalid request body")
    void shouldReturn400ForInvalidRequestBody() throws Exception {
        AddItemRequest badRequest = new AddItemRequest(null, -1); // invalid

        mockMvc.perform(post("/api/cart/user-1/items")
                .contentType(MediaType.APPLICATION_JSON)
                .content(objectMapper.writeValueAsString(badRequest)))
            .andExpect(status().isBadRequest());
    }

    @Test
    @DisplayName("POST /api/cart/{userId}/items → 201 for valid item")
    void shouldReturn201WhenItemAdded() throws Exception {
        AddItemRequest req = new AddItemRequest("sku-1", 2);
        CartDto result = new CartDto("user-1", List.of(new CartItemDto("sku-1", 2)));
        given(cartService.addItem("user-1", req)).willReturn(result);

        mockMvc.perform(post("/api/cart/user-1/items")
                .contentType(MediaType.APPLICATION_JSON)
                .content(objectMapper.writeValueAsString(req)))
            .andExpect(status().isCreated())
            .andExpect(jsonPath("$.items[0].id").value("sku-1"));
    }
}
```

---

## Repository Tests (`@DataJpaTest`)

```java
@DataJpaTest                // Loads JPA + H2 in-memory — no web layer, no full context
class CartRepositoryTest {

    @Autowired
    private CartRepository cartRepository;

    @Autowired
    private TestEntityManager entityManager;    // for setting up test data

    @Test
    void shouldFindCartByUserId() {
        entityManager.persist(new Cart("user-1"));
        entityManager.flush();

        Optional<Cart> result = cartRepository.findByUserId("user-1");

        assertThat(result).isPresent();
        assertThat(result.get().getUserId()).isEqualTo("user-1");
    }

    @Test
    void shouldReturnEmptyWhenUserIdNotFound() {
        Optional<Cart> result = cartRepository.findByUserId("nonexistent");
        assertThat(result).isEmpty();
    }

    @Test
    void shouldFindCartsByUserIdAndStatus() {
        entityManager.persist(new Cart("user-1", CartStatus.ACTIVE));
        entityManager.persist(new Cart("user-1", CartStatus.ABANDONED));
        entityManager.flush();

        List<Cart> active = cartRepository.findByUserIdAndStatus("user-1", CartStatus.ACTIVE);

        assertThat(active).hasSize(1);
        assertThat(active.get(0).getStatus()).isEqualTo(CartStatus.ACTIVE);
    }
}
```

---

## Service Tests (Pure Unit — No Spring Context)

```java
@ExtendWith(MockitoExtension.class)
class CartServiceTest {

    @Mock                               // Mockito @Mock — no Spring context loaded at all
    private CartRepository cartRepository;

    @Mock
    private EmailService emailService;

    @InjectMocks
    private CartService cartService;

    @Test
    void shouldThrowWhenCartNotFound() {
        given(cartRepository.findByUserId("u-1")).willReturn(Optional.empty());

        assertThatThrownBy(() -> cartService.getCart("u-1"))
            .isInstanceOf(CartNotFoundException.class)
            .hasMessage("Cart not found for user: u-1");
    }

    @Test
    void shouldAddItemAndPersist() {
        Cart cart = new Cart("u-1");
        given(cartRepository.findByUserId("u-1")).willReturn(Optional.of(cart));
        given(cartRepository.save(any(Cart.class))).willAnswer(inv -> inv.getArgument(0));

        CartDto result = cartService.addItem("u-1", new AddItemRequest("sku-1", 2));

        assertThat(result.getItems()).hasSize(1);
        then(cartRepository).should().save(any(Cart.class));
    }
}
```

---

## Security Tests

```java
@WebMvcTest(CartController.class)
@Import(SecurityConfig.class)
class CartControllerSecurityTest {

    @Autowired private MockMvc mockMvc;
    @MockBean private CartService cartService;

    @Test
    void shouldReturn401WhenNotAuthenticated() throws Exception {
        mockMvc.perform(get("/api/cart/user-1"))
            .andExpect(status().isUnauthorized());
    }

    @Test
    @WithMockUser(username = "user-1", roles = "USER")
    void shouldReturn200WhenAuthenticated() throws Exception {
        given(cartService.getCart("user-1")).willReturn(new CartDto());
        mockMvc.perform(get("/api/cart/user-1"))
            .andExpect(status().isOk());
    }

    @Test
    @WithMockUser(username = "user-2", roles = "USER")
    void shouldReturn403WhenAccessingAnotherUsersCart() throws Exception {
        mockMvc.perform(get("/api/cart/user-1"))
            .andExpect(status().isForbidden());
    }
}
```

---

## `@MockBean` vs `@Mock` — The Critical Distinction

| Annotation | Where to use | What it does |
|-----------|-------------|--------------|
| `@MockBean` | Spring slice tests (`@WebMvcTest`, `@DataJpaTest`) | Registers a Mockito mock **as a Spring bean** — replaces the real bean in the application context |
| `@Mock` | Plain JUnit 5 + `@ExtendWith(MockitoExtension.class)` | Creates a Mockito mock **with no Spring involvement** |

**Never mix them.** Using `@MockBean` in a test with no Spring context causes `ApplicationContext` startup failure. Using `@Mock` in a `@WebMvcTest` means your controller still gets the real bean wired in (or startup fails if the bean can't be created).

---

## Test Context Caching

Spring caches the `ApplicationContext` between tests that use identical configuration. Every `@MockBean` you add changes the context fingerprint and forces a new context load. To avoid N×60-second test suites:

1. **Put all `@MockBean` declarations on one base test class** and have all controller tests extend it
2. **Avoid `@DirtiesContext`** unless absolutely necessary — it forces a fresh context for the next test
3. **Use `@WebMvcTest` with explicit controller class** — loading all controllers is slower and more fragile

---

## Build Config

**Maven (`pom.xml`) — core test dependencies:**
```xml
<dependencies>
  <dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-test</artifactId>
    <scope>test</scope>
  </dependency>

  <!-- Required for @WithMockUser and @WithSecurityContext in security tests -->
  <dependency>
    <groupId>org.springframework.security</groupId>
    <artifactId>spring-security-test</artifactId>
    <scope>test</scope>
  </dependency>
</dependencies>
```

---

## Common Gotchas

| Problem | Fix |
|---------|-----|
| `@MockBean` not found | You're in a pure unit test — switch to `@Mock` |
| Context starts but service not mocked | Using `@Mock` in a Spring slice — switch to `@MockBean` |
| `TestEntityManager.flush()` not persisting | Wrap in `@Transactional` or ensure the `@DataJpaTest` transaction is active |
| `@DataJpaTest` failing with "unable to create schema" | Add `spring.jpa.generate-ddl=true` or include `schema.sql` in `src/test/resources` |
| Full context loading despite `@WebMvcTest` | You have a `@Component` that Spring is auto-detecting — exclude it with `excludeFilters` on `@WebMvcTest` |
| `@WithMockUser` not found | Add `spring-security-test` dependency to pom.xml — it is NOT included by default in `spring-boot-starter-test` |

---

## .tdd-coach.json for this stack

```json
{
  "language": "java",
  "framework": "spring-boot",
  "springBootVersion": "3",
  "testSlices": ["webmvc", "datajpa"]
}
```

`testSlices` tells the skill which slice types to generate — omit any you don't need.
