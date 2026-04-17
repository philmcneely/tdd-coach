package com.example.cart;

// JUnit 4 translation of CartServiceTest.java
// Key differences from JUnit 5 version:
//   - @RunWith(MockitoJUnitRunner.class) instead of @ExtendWith(MockitoExtension.class)
//   - All classes and methods are public (JUnit 4 requirement)
//   - @Before instead of @BeforeEach
//   - No @Nested — flat method names with group prefix (addItem_*, removeItem_*, getCart_*)
//   - Parameterized group extracted into @RunWith(Parameterized.class) inner class via Enclosed runner
//   - @Rule MockitoRule used inside Parameterized inner class (cannot double up @RunWith)
//   - @Category instead of @Tag for test classification
//
// Interface rule: CartRepository and InventoryClient are injected as interfaces.
// This is the correct pattern — CartService depends on abstractions, not concrete
// JPA or HTTP implementations. @Mock on an interface is the natural result.

import com.example.tdd.categories.Boundary;
import com.example.tdd.categories.Edge;
import com.example.tdd.categories.HappyPath;
import com.example.tdd.categories.Negative;
import org.junit.Before;
import org.junit.Category;
import org.junit.Rule;
import org.junit.Test;
import org.junit.experimental.runners.Enclosed;
import org.junit.runner.RunWith;
import org.junit.runners.Parameterized;
import org.mockito.ArgumentCaptor;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.MockitoJUnit;
import org.mockito.junit.MockitoJUnitRunner;
import org.mockito.junit.MockitoRule;
import org.mockito.quality.Strictness;

import java.util.Arrays;
import java.util.Collection;
import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyInt;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

@RunWith(Enclosed.class)
public class CartServiceTest_JUnit4 {

    // -------------------------------------------------------------------------
    // addItem — non-parameterized tests
    // -------------------------------------------------------------------------

    @RunWith(MockitoJUnitRunner.class)
    public static class AddItemTests {

        // plain Mockito @Mock declarations — NO Spring context, no @MockBean
        @Mock
        private CartRepository cartRepository;

        @Mock
        private InventoryClient inventoryClient;

        @InjectMocks
        private CartService cartService;

        @Category(HappyPath.class)
        @Test
        public void addItem_createsNewCart_whenUserHasNoCart() {
            when(cartRepository.findByUserId("u-1")).thenReturn(Optional.<Cart>empty()); // stub — no existing cart
            when(inventoryClient.isAvailable("sku-1", 2)).thenReturn(true);              // stub — item in stock
            when(cartRepository.save(any(Cart.class))).thenAnswer(i -> i.getArgument(0)); // stub — save returns the saved cart

            Cart result = cartService.addItem("u-1", "sku-1", 2);

            assertThat(result).isNotNull();
            assertThat(result.getUserId()).isEqualTo("u-1");
            verify(cartRepository).save(any(Cart.class)); // mock assertion — new cart persisted
        }

        @Category(HappyPath.class)
        @Test
        public void addItem_updatesExistingCart_whenCartExists() {
            Cart existing = new Cart("u-1");
            when(cartRepository.findByUserId("u-1")).thenReturn(Optional.of(existing));   // stub — existing cart returned
            when(inventoryClient.isAvailable("sku-1", 3)).thenReturn(true);              // stub — item in stock
            when(cartRepository.save(any(Cart.class))).thenAnswer(i -> i.getArgument(0)); // stub — save returns the saved cart

            Cart result = cartService.addItem("u-1", "sku-1", 3);

            assertThat(result).isSameAs(existing);
        }

        @Category(HappyPath.class)
        @Test
        public void addItem_savesCartWithCorrectUserId() {
            when(cartRepository.findByUserId("u-1")).thenReturn(Optional.<Cart>empty()); // stub — no existing cart
            when(inventoryClient.isAvailable("sku-2", 5)).thenReturn(true);              // stub — item in stock
            when(cartRepository.save(any(Cart.class))).thenAnswer(i -> i.getArgument(0)); // stub — save returns the saved cart

            cartService.addItem("u-1", "sku-2", 5);

            ArgumentCaptor<Cart> captor = ArgumentCaptor.forClass(Cart.class);
            verify(cartRepository).save(captor.capture()); // mock assertion — captures saved cart for userId check
            assertThat(captor.getValue().getUserId()).isEqualTo("u-1");
        }

        @Category(Negative.class)
        @Test
        public void addItem_throwsInsufficientStockException_whenItemUnavailable() {
            when(cartRepository.findByUserId("u-1")).thenReturn(Optional.<Cart>empty()); // stub — no existing cart
            when(inventoryClient.isAvailable("sku-out", 1)).thenReturn(false);           // stub — item out of stock

            assertThatThrownBy(() -> cartService.addItem("u-1", "sku-out", 1))
                    .isInstanceOf(InsufficientStockException.class);

            verify(cartRepository, never()).save(any()); // mock assertion — save must not happen when stock check fails
        }
    }

    // -------------------------------------------------------------------------
    // addItem — parameterized: non-positive quantity validation
    // Cannot use MockitoJUnitRunner with Parameterized — use @Rule instead
    // -------------------------------------------------------------------------

    @RunWith(Parameterized.class)
    public static class AddItem_NonPositiveQuantityTests {

        @Rule
        public MockitoRule mockitoRule = MockitoJUnit.rule().strictness(Strictness.STRICT_STUBS);

        @Parameterized.Parameters(name = "qty={0}")
        public static Collection<Object[]> data() {
            return Arrays.asList(new Object[][] {
                { 0 },
                { -1 },
                { -100 }
            });
        }

        private final int qty;

        public AddItem_NonPositiveQuantityTests(int qty) {
            this.qty = qty;
        }

        // plain Mockito @Mock declarations — NO Spring context, no @MockBean
        @Mock
        private CartRepository cartRepository;

        @Mock
        private InventoryClient inventoryClient;

        @InjectMocks
        private CartService cartService;

        @Category(Boundary.class)
        @Test
        public void addItem_throwsIllegalArgumentException_forNonPositiveQuantity() {
            assertThatThrownBy(() -> cartService.addItem("u-1", "sku-1", qty))
                    .isInstanceOf(IllegalArgumentException.class)
                    .hasMessageContaining("positive");

            verify(cartRepository, never()).findByUserId(anyString()); // mock assertion — validation fires before any repo call
            verify(inventoryClient, never()).isAvailable(anyString(), anyInt()); // mock assertion — inventory not checked for invalid qty
            verify(cartRepository, never()).save(any()); // mock assertion — save not called for invalid qty
        }
    }

    // -------------------------------------------------------------------------
    // removeItem
    // -------------------------------------------------------------------------

    @RunWith(MockitoJUnitRunner.class)
    public static class RemoveItemTests {

        // plain Mockito @Mock declarations — NO Spring context, no @MockBean
        @Mock
        private CartRepository cartRepository;

        @Mock
        private InventoryClient inventoryClient;

        @InjectMocks
        private CartService cartService;

        @Category(HappyPath.class)
        @Test
        public void removeItem_removesItemAndSavesCart_whenCartExists() {
            Cart existing = new Cart("u-1");
            when(cartRepository.findByUserId("u-1")).thenReturn(Optional.of(existing)); // stub — existing cart returned

            cartService.removeItem("u-1", "sku-1");

            verify(cartRepository).save(existing); // mock assertion — modified cart persisted
        }

        @Category(Negative.class)
        @Test
        public void removeItem_throwsCartNotFoundException_whenCartDoesNotExist() {
            when(cartRepository.findByUserId("u-missing")).thenReturn(Optional.<Cart>empty()); // stub — no cart found

            assertThatThrownBy(() -> cartService.removeItem("u-missing", "sku-1"))
                    .isInstanceOf(CartNotFoundException.class);

            verify(cartRepository, never()).save(any()); // mock assertion — save must not happen when cart not found
        }

        @Category(Edge.class)
        @Test
        public void removeItem_doesNotInteractWithInventoryClient() {
            Cart existing = new Cart("u-1");
            when(cartRepository.findByUserId("u-1")).thenReturn(Optional.of(existing)); // stub — existing cart returned

            cartService.removeItem("u-1", "sku-1");

            verify(inventoryClient, never()).isAvailable(anyString(), anyInt()); // mock assertion — remove does not check inventory
        }
    }

    // -------------------------------------------------------------------------
    // getCart
    // -------------------------------------------------------------------------

    @RunWith(MockitoJUnitRunner.class)
    public static class GetCartTests {

        // plain Mockito @Mock declarations — NO Spring context, no @MockBean
        @Mock
        private CartRepository cartRepository;

        @Mock
        private InventoryClient inventoryClient;

        @InjectMocks
        private CartService cartService;

        @Category(HappyPath.class)
        @Test
        public void getCart_returnsCart_whenCartExists() {
            Cart existing = new Cart("u-1");
            when(cartRepository.findByUserId("u-1")).thenReturn(Optional.of(existing)); // stub — existing cart returned

            Optional<Cart> result = cartService.getCart("u-1");

            assertThat(result).isPresent();
            assertThat(result.get()).isSameAs(existing);
        }

        @Category(Edge.class)
        @Test
        public void getCart_returnsEmpty_whenNoCartExists() {
            when(cartRepository.findByUserId("u-none")).thenReturn(Optional.<Cart>empty()); // stub — no cart found

            assertThat(cartService.getCart("u-none")).isEmpty();
        }

        @Category(HappyPath.class)
        @Test
        public void getCart_delegatesToRepository_withCorrectUserId() {
            when(cartRepository.findByUserId("u-42")).thenReturn(Optional.<Cart>empty()); // stub — no cart, just testing delegation

            cartService.getCart("u-42");

            verify(cartRepository).findByUserId("u-42"); // mock assertion — correct userId passed to repository
        }
    }
}
