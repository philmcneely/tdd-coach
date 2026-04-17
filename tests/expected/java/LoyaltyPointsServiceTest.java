package com.example.loyalty;

// RED phase: LoyaltyPointsService — no implementation exists yet
// Create empty stubs for all referenced types to move from compile-error RED
// to assertion RED. Each @Nested class maps to one AC.
//
// Interface rule: CustomerRepository and EventBus are injected as interfaces.
// This is the correct pattern — the SUT depends on abstractions (repository
// interface, event bus interface), not concrete implementations. @Mock on an
// interface is straightforward; if either dependency lacked an interface you
// would need to extract one before writing these tests.

import com.example.loyalty.event.AwardEvent;
import com.example.loyalty.event.EventBus;
import com.example.loyalty.exception.AccountSuspendedException;
import com.example.loyalty.exception.PointsAwardException;
import com.example.loyalty.model.Customer;
import com.example.loyalty.model.CustomerStatus;
import com.example.loyalty.model.CustomerTier;
import com.example.loyalty.repository.CustomerRepository;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;
import org.mockito.ArgumentCaptor;
import org.mockito.InOrder;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import java.math.BigDecimal;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.doThrow;
import static org.mockito.Mockito.inOrder;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

@ExtendWith(MockitoExtension.class)
class LoyaltyPointsServiceTest {

    // plain Mockito @Mock declarations — NO Spring context, no @MockBean
    @Mock private CustomerRepository customerRepository;
    @Mock private EventBus eventBus;
    @InjectMocks private LoyaltyPointsService loyaltyPointsService;

    private static final String CUSTOMER_ID = "cust-001";

    private Customer activeStandard(int balance) {
        Customer c = new Customer();
        c.setId(CUSTOMER_ID); c.setTier(CustomerTier.STANDARD);
        c.setStatus(CustomerStatus.ACTIVE); c.setPointsBalance(balance);
        return c;
    }

    private Customer activePremium(int balance) {
        Customer c = new Customer();
        c.setId(CUSTOMER_ID); c.setTier(CustomerTier.PREMIUM);
        c.setStatus(CustomerStatus.ACTIVE); c.setPointsBalance(balance);
        return c;
    }

    private Customer suspended() {
        Customer c = new Customer();
        c.setId(CUSTOMER_ID); c.setTier(CustomerTier.STANDARD);
        c.setStatus(CustomerStatus.SUSPENDED); c.setPointsBalance(0);
        return c;
    }

    // AC-1: 1 point per $1 spent, rounded down
    @Nested
    class Ac1PointsCalculation {

        @Tag("boundary")
        @ParameterizedTest(name = "${0} spent → {1} points")
        @CsvSource({"9.99,9", "1.00,1", "5.00,5", "5.01,5", "100.00,100", "10.50,10", "7.75,7"})
        void floorsPointsToWholeDollars(String amountStr, int expected) {
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(0)); // stub — provides active customer with zero balance

            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal(amountStr));

            ArgumentCaptor<Customer> captor = ArgumentCaptor.forClass(Customer.class);
            verify(customerRepository).save(captor.capture()); // mock assertion — save called with updated customer
            assertThat(captor.getValue().getPointsBalance()).isEqualTo(expected);
        }

        @Tag("boundary")
        @Test
        void awardsNinePointsForNineNinetyNine() {
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(0)); // stub — provides active customer with zero balance
            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("9.99"));
            ArgumentCaptor<Customer> captor = ArgumentCaptor.forClass(Customer.class);
            verify(customerRepository).save(captor.capture()); // mock assertion — save called with updated customer
            assertThat(captor.getValue().getPointsBalance()).isEqualTo(9);
        }
    }

    // AC-2: Premium customers earn 2x points
    @Nested
    class Ac2PremiumMultiplier {

        @Tag("happy-path")
        @Test
        void doublesPointsForPremiumCustomer() {
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activePremium(0)); // stub — provides premium customer
            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("10.00"));
            ArgumentCaptor<Customer> captor = ArgumentCaptor.forClass(Customer.class);
            verify(customerRepository).save(captor.capture()); // mock assertion — save called with doubled points
            assertThat(captor.getValue().getPointsBalance()).isEqualTo(20);
        }

        @Tag("edge")
        @Test
        void doublesFlooredPointsForPremiumOnFractionalAmount() {
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activePremium(0)); // stub — provides premium customer
            // $9.99 → floor=9, 9×2=18
            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("9.99"));
            ArgumentCaptor<Customer> captor = ArgumentCaptor.forClass(Customer.class);
            verify(customerRepository).save(captor.capture()); // mock assertion — save called with floor-then-double result
            assertThat(captor.getValue().getPointsBalance()).isEqualTo(18);
        }

        @Tag("happy-path")
        @Test
        void doesNotDoublePointsForStandardCustomer() {
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(0)); // stub — provides standard customer (control)
            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("10.00"));
            ArgumentCaptor<Customer> captor = ArgumentCaptor.forClass(Customer.class);
            verify(customerRepository).save(captor.capture()); // mock assertion — save called with 1x points
            assertThat(captor.getValue().getPointsBalance()).isEqualTo(10);
        }
    }

    // AC-3: Orders under $5.00 — do nothing, no exception
    @Nested
    class Ac3BelowThreshold {

        @Tag("boundary")
        @ParameterizedTest(name = "${0} is below threshold")
        @ValueSource(strings = {"0.00", "0.01", "1.00", "4.99"})
        void doesNothingWhenAmountIsBelowFiveDollars(String amountStr) {
            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal(amountStr));
            verify(customerRepository, never()).findById(any()); // mock assertion — no repository interaction below threshold
            verify(customerRepository, never()).save(any());     // mock assertion — no save below threshold
            verify(eventBus, never()).publish(any());            // mock assertion — no event below threshold
        }

        @Tag("boundary")
        @Test
        void processesNormallyForExactlyFiveDollars() {
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(0)); // stub — provides customer at boundary
            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("5.00"));
            verify(customerRepository).findById(CUSTOMER_ID); // mock assertion — threshold is inclusive
            verify(customerRepository).save(any(Customer.class)); // mock assertion — save called at threshold
        }
    }

    // AC-4: Suspended account — throw AccountSuspendedException
    @Nested
    class Ac4SuspendedAccount {

        @Tag("negative")
        @Test
        void throwsAccountSuspendedExceptionForSuspendedCustomer() {
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(suspended()); // stub — provides suspended customer
            assertThatThrownBy(() ->
                loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("20.00")))
                .isInstanceOf(AccountSuspendedException.class);
        }

        @Tag("negative")
        @Test
        void doesNotSaveWhenAccountIsSuspended() {
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(suspended()); // stub — provides suspended customer
            assertThatThrownBy(() ->
                loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("20.00")))
                .isInstanceOf(AccountSuspendedException.class);
            verify(customerRepository, never()).save(any()); // mock assertion — save must not happen for suspended account
        }

        @Tag("negative")
        @Test
        void doesNotPublishEventWhenAccountIsSuspended() {
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(suspended()); // stub — provides suspended customer
            assertThatThrownBy(() ->
                loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("20.00")))
                .isInstanceOf(AccountSuspendedException.class);
            verify(eventBus, never()).publish(any()); // mock assertion — event must not fire for suspended account
        }
    }

    // AC-5: Points are additive
    @Nested
    class Ac5AdditivePoints {

        @Tag("happy-path")
        @Test
        void addsPointsToExistingBalance() {
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(100)); // stub — customer starts with 100 points
            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("10.00"));
            ArgumentCaptor<Customer> captor = ArgumentCaptor.forClass(Customer.class);
            verify(customerRepository).save(captor.capture()); // mock assertion — saved customer has additive balance
            assertThat(captor.getValue().getPointsBalance()).isEqualTo(110);
        }

        @Tag("negative")
        @Test
        void doesNotReplaceExistingBalance() {
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(200)); // stub — customer starts with 200 points
            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("15.00"));
            ArgumentCaptor<Customer> captor = ArgumentCaptor.forClass(Customer.class);
            verify(customerRepository).save(captor.capture()); // mock assertion — balance is 200+15, not just 15
            assertThat(captor.getValue().getPointsBalance()).isEqualTo(215);
        }
    }

    // AC-6: Persisted via CustomerRepository.save()
    @Nested
    class Ac6Persistence {

        @Tag("happy-path")
        @Test
        void callsSaveExactlyOnce() {
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(0)); // stub — provides active customer
            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("10.00"));
            verify(customerRepository).save(any(Customer.class)); // mock assertion — exactly one save per awardPoints call
        }

        @Tag("happy-path")
        @Test
        void savesCustomerWithCorrectIdAndUpdatedBalance() {
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(0)); // stub — provides active customer
            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("10.00"));
            ArgumentCaptor<Customer> captor = ArgumentCaptor.forClass(Customer.class);
            verify(customerRepository).save(captor.capture()); // mock assertion — captures saved customer for field assertions
            assertThat(captor.getValue().getId()).isEqualTo(CUSTOMER_ID);
            assertThat(captor.getValue().getPointsBalance()).isEqualTo(10);
        }
    }

    // AC-7: save() failure → PointsAwardException, balance unchanged
    @Nested
    class Ac7SaveFailure {

        @Tag("negative")
        @Test
        void throwsPointsAwardExceptionWhenSaveFails() {
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(0)); // stub — provides active customer
            doThrow(new RuntimeException("DB error")).when(customerRepository).save(any()); // stub — simulates DB failure
            assertThatThrownBy(() ->
                loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("10.00")))
                .isInstanceOf(PointsAwardException.class);
        }

        @Tag("negative")
        @Test
        void wrapsOriginalExceptionAsCause() {
            RuntimeException dbError = new RuntimeException("DB error");
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(0)); // stub — provides active customer
            doThrow(dbError).when(customerRepository).save(any());                         // stub — simulates DB failure with specific instance
            assertThatThrownBy(() ->
                loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("10.00")))
                .isInstanceOf(PointsAwardException.class)
                .hasCause(dbError);
        }

        @Tag("negative")
        @Test
        void doesNotUpdateInMemoryBalanceWhenSaveFails() {
            Customer customer = activeStandard(50);
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(customer);            // stub — provides customer with balance 50
            doThrow(new RuntimeException("DB error")).when(customerRepository).save(any()); // stub — simulates DB failure
            assertThatThrownBy(() ->
                loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("10.00")))
                .isInstanceOf(PointsAwardException.class);
            assertThat(customer.getPointsBalance()).isEqualTo(50); // in-memory balance must roll back
        }

        @Tag("negative")
        @Test
        void doesNotPublishEventWhenSaveFails() {
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(0)); // stub — provides active customer
            doThrow(new RuntimeException("DB error")).when(customerRepository).save(any()); // stub — simulates DB failure
            assertThatThrownBy(() ->
                loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("10.00")))
                .isInstanceOf(PointsAwardException.class);
            verify(eventBus, never()).publish(any()); // mock assertion — event must not fire when save fails
        }
    }

    // AC-8: AwardEvent published after successful save, strict ordering
    @Nested
    class Ac8EventPublishing {

        @Tag("happy-path")
        @Test
        void publishesAwardEventAfterSuccessfulSave() {
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(0)); // stub — provides active customer
            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("10.00"));
            verify(eventBus).publish(any(AwardEvent.class)); // mock assertion — event published on success
        }

        @Tag("happy-path")
        @Test
        void publishesEventWithCorrectCustomerId() {
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(0)); // stub — provides active customer
            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("10.00"));
            ArgumentCaptor<AwardEvent> captor = ArgumentCaptor.forClass(AwardEvent.class);
            verify(eventBus).publish(captor.capture()); // mock assertion — captures event for field assertions
            assertThat(captor.getValue().getCustomerId()).isEqualTo(CUSTOMER_ID);
        }

        @Tag("happy-path")
        @Test
        void publishesEventWithCorrectPointsAwarded() {
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(0)); // stub — provides active customer
            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("9.99"));
            ArgumentCaptor<AwardEvent> captor = ArgumentCaptor.forClass(AwardEvent.class);
            verify(eventBus).publish(captor.capture()); // mock assertion — event carries floor(9.99)=9 points
            assertThat(captor.getValue().getPointsAwarded()).isEqualTo(9);
        }

        @Tag("happy-path")
        @Test
        void saveOccursStrictlyBeforePublish() {
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(0)); // stub — provides active customer
            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("10.00"));
            InOrder order = inOrder(customerRepository, eventBus);
            order.verify(customerRepository).save(any(Customer.class)); // mock assertion — save first
            order.verify(eventBus).publish(any(AwardEvent.class));      // mock assertion — then publish
        }

        @Tag("edge")
        @Test
        void doesNotPublishEventWhenAmountIsBelowThreshold() {
            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("4.99"));
            verify(eventBus, never()).publish(any()); // mock assertion — no event below threshold
        }
    }
}
