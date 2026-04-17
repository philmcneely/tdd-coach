package com.example.cart;

import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import org.mockito.ArgumentCaptor;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyInt;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

// Interface rule: CartRepository and InventoryClient are injected as interfaces.
// This is the correct pattern — CartService depends on abstractions. @Mock on an
// interface is the natural result. If CartRepository were a concrete JPA class,
// you would extract a CartRepository interface first.

@ExtendWith(MockitoExtension.class)
class CartServiceTest {

    // plain Mockito @Mock declarations — NO Spring context, no @MockBean
    @Mock
    private CartRepository cartRepository;

    @Mock
    private InventoryClient inventoryClient;

    @InjectMocks
    private CartService cartService;

    @Nested
    class AddItem {

        @Tag("happy-path")
        @Test
        void createsNewCart_whenUserHasNoCart() {
            when(cartRepository.findByUserId("u-1")).thenReturn(Optional.empty()); // stub — no existing cart
            when(inventoryClient.isAvailable("sku-1", 2)).thenReturn(true);        // stub — item in stock
            when(cartRepository.save(any())).thenAnswer(i -> i.getArgument(0));   // stub — save returns the saved cart

            Cart result = cartService.addItem("u-1", "sku-1", 2);

            assertThat(result).isNotNull();
            assertThat(result.getUserId()).isEqualTo("u-1");
            verify(cartRepository).save(any(Cart.class)); // mock assertion — new cart persisted
        }

        @Tag("happy-path")
        @Test
        void updatesExistingCart_whenCartExists() {
            Cart existing = new Cart("u-1");
            when(cartRepository.findByUserId("u-1")).thenReturn(Optional.of(existing)); // stub — existing cart returned
            when(inventoryClient.isAvailable("sku-1", 3)).thenReturn(true);             // stub — item in stock
            when(cartRepository.save(any())).thenAnswer(i -> i.getArgument(0));         // stub — save returns the saved cart

            Cart result = cartService.addItem("u-1", "sku-1", 3);

            assertThat(result).isSameAs(existing);
        }

        @Tag("happy-path")
        @Test
        void savesCartWithCorrectUserId() {
            when(cartRepository.findByUserId("u-1")).thenReturn(Optional.empty()); // stub — no existing cart
            when(inventoryClient.isAvailable("sku-2", 5)).thenReturn(true);        // stub — item in stock
            when(cartRepository.save(any())).thenAnswer(i -> i.getArgument(0));   // stub — save returns the saved cart

            cartService.addItem("u-1", "sku-2", 5);

            ArgumentCaptor<Cart> captor = ArgumentCaptor.forClass(Cart.class);
            verify(cartRepository).save(captor.capture()); // mock assertion — captures saved cart for userId check
            assertThat(captor.getValue().getUserId()).isEqualTo("u-1");
        }

        @Tag("negative")
        @Test
        void throwsInsufficientStockException_whenItemUnavailable() {
            when(cartRepository.findByUserId("u-1")).thenReturn(Optional.empty()); // stub — no existing cart
            when(inventoryClient.isAvailable("sku-out", 1)).thenReturn(false);    // stub — item out of stock

            assertThatThrownBy(() -> cartService.addItem("u-1", "sku-out", 1))
                    .isInstanceOf(InsufficientStockException.class);

            verify(cartRepository, never()).save(any()); // mock assertion — save must not happen when stock check fails
        }

        @Tag("boundary")
        @ParameterizedTest
        @ValueSource(ints = {0, -1, -100})
        void throwsIllegalArgumentException_forNonPositiveQuantity(int qty) {
            assertThatThrownBy(() -> cartService.addItem("u-1", "sku-1", qty))
                    .isInstanceOf(IllegalArgumentException.class)
                    .hasMessageContaining("positive");

            verify(cartRepository, never()).findByUserId(anyString()); // mock assertion — validation fires before any repo call
            verify(inventoryClient, never()).isAvailable(anyString(), anyInt()); // mock assertion — inventory not checked for invalid qty
            verify(cartRepository, never()).save(any()); // mock assertion — save not called for invalid qty
        }
    }

    @Nested
    class RemoveItem {

        @Tag("happy-path")
        @Test
        void removesItemAndSavesCart_whenCartExists() {
            Cart existing = new Cart("u-1");
            when(cartRepository.findByUserId("u-1")).thenReturn(Optional.of(existing)); // stub — existing cart returned

            cartService.removeItem("u-1", "sku-1");

            verify(cartRepository).save(existing); // mock assertion — modified cart persisted
        }

        @Tag("negative")
        @Test
        void throwsCartNotFoundException_whenCartDoesNotExist() {
            when(cartRepository.findByUserId("u-missing")).thenReturn(Optional.empty()); // stub — no cart found

            assertThatThrownBy(() -> cartService.removeItem("u-missing", "sku-1"))
                    .isInstanceOf(CartNotFoundException.class);

            verify(cartRepository, never()).save(any()); // mock assertion — save must not happen when cart not found
        }

        @Tag("edge")
        @Test
        void doesNotInteractWithInventoryClient() {
            Cart existing = new Cart("u-1");
            when(cartRepository.findByUserId("u-1")).thenReturn(Optional.of(existing)); // stub — existing cart returned

            cartService.removeItem("u-1", "sku-1");

            verify(inventoryClient, never()).isAvailable(anyString(), anyInt()); // mock assertion — remove does not check inventory
        }
    }

    @Nested
    class GetCart {

        @Tag("happy-path")
        @Test
        void returnsCart_whenCartExists() {
            Cart existing = new Cart("u-1");
            when(cartRepository.findByUserId("u-1")).thenReturn(Optional.of(existing)); // stub — existing cart returned

            Optional<Cart> result = cartService.getCart("u-1");

            assertThat(result).isPresent();
            assertThat(result.get()).isSameAs(existing);
        }

        @Tag("edge")
        @Test
        void returnsEmpty_whenNoCartExists() {
            when(cartRepository.findByUserId("u-none")).thenReturn(Optional.empty()); // stub — no cart found

            assertThat(cartService.getCart("u-none")).isEmpty();
        }

        @Tag("happy-path")
        @Test
        void delegatesToRepository_withCorrectUserId() {
            when(cartRepository.findByUserId("u-42")).thenReturn(Optional.empty()); // stub — no cart, just testing delegation

            cartService.getCart("u-42");

            verify(cartRepository).findByUserId("u-42"); // mock assertion — correct userId passed to repository
        }
    }
}
