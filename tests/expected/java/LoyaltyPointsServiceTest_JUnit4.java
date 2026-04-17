package com.example.loyalty;

// JUnit 4 translation of LoyaltyPointsServiceTest.java
// RED phase: LoyaltyPointsService — no implementation exists yet
// Create empty stubs for all referenced types to move from compile-error RED
// to assertion RED.
//
// Key differences from JUnit 5 version:
//   - @RunWith(MockitoJUnitRunner.class) instead of @ExtendWith(MockitoExtension.class)
//   - All classes and methods are public (JUnit 4 requirement)
//   - @Before instead of @BeforeEach, @BeforeClass must be public static
//   - No @Nested — AC groups use flat method names with ac<N>_ prefix
//   - No @ParameterizedTest @CsvSource — AC-1 boundary values: separate @RunWith(Parameterized.class)
//     inner class via @RunWith(Enclosed.class) on the outer class
//   - No @ParameterizedTest @ValueSource — AC-3 below-threshold: separate parameterized inner class
//   - @Rule MockitoRule used inside Parameterized inner classes (cannot double up @RunWith)
//   - @Category instead of @Tag for test classification
//
// Interface rule: CustomerRepository and EventBus are injected as interfaces.
// This is the correct pattern — the SUT depends on abstractions. @Mock on an
// interface is natural and avoids the need to subclass concrete classes.

import com.example.loyalty.event.AwardEvent;
import com.example.loyalty.event.EventBus;
import com.example.loyalty.exception.AccountSuspendedException;
import com.example.loyalty.exception.PointsAwardException;
import com.example.loyalty.model.Customer;
import com.example.loyalty.model.CustomerStatus;
import com.example.loyalty.model.CustomerTier;
import com.example.loyalty.repository.CustomerRepository;
import com.example.tdd.categories.Boundary;
import com.example.tdd.categories.Edge;
import com.example.tdd.categories.HappyPath;
import com.example.tdd.categories.Negative;
import org.junit.Category;
import org.junit.Rule;
import org.junit.Test;
import org.junit.experimental.runners.Enclosed;
import org.junit.runner.RunWith;
import org.junit.runners.Parameterized;
import org.mockito.ArgumentCaptor;
import org.mockito.InOrder;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.MockitoJUnit;
import org.mockito.junit.MockitoJUnitRunner;
import org.mockito.junit.MockitoRule;

import java.math.BigDecimal;
import java.util.Arrays;
import java.util.Collection;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.doThrow;
import static org.mockito.Mockito.inOrder;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

@RunWith(Enclosed.class)
public class LoyaltyPointsServiceTest_JUnit4 {

    // ------------------------------------------------------------------
    // Shared helpers — static so inner classes can reference them
    // ------------------------------------------------------------------

    static Customer activeStandard(String customerId, int balance) {
        Customer c = new Customer();
        c.setId(customerId); c.setTier(CustomerTier.STANDARD);
        c.setStatus(CustomerStatus.ACTIVE); c.setPointsBalance(balance);
        return c;
    }

    static Customer activePremium(String customerId, int balance) {
        Customer c = new Customer();
        c.setId(customerId); c.setTier(CustomerTier.PREMIUM);
        c.setStatus(CustomerStatus.ACTIVE); c.setPointsBalance(balance);
        return c;
    }

    static Customer suspended(String customerId) {
        Customer c = new Customer();
        c.setId(customerId); c.setTier(CustomerTier.STANDARD);
        c.setStatus(CustomerStatus.SUSPENDED); c.setPointsBalance(0);
        return c;
    }

    static final String CUSTOMER_ID = "cust-001";

    // ------------------------------------------------------------------
    // AC-1: 1 point per $1 spent, rounded down — parameterized boundary values
    // ------------------------------------------------------------------

    @RunWith(Parameterized.class)
    public static class Ac1PointsCalculation_BoundaryValues {

        @Rule
        public MockitoRule mockitoRule = MockitoJUnit.rule();

        @Parameterized.Parameters(name = "${0} spent → {1} points")
        public static Collection<Object[]> data() {
            return Arrays.asList(new Object[][] {
                { "9.99",   9   },
                { "1.00",   1   },
                { "5.00",   5   },
                { "5.01",   5   },
                { "100.00", 100 },
                { "10.50",  10  },
                { "7.75",   7   },
            });
        }

        private final String amountStr;
        private final int expectedPoints;

        public Ac1PointsCalculation_BoundaryValues(String amountStr, int expectedPoints) {
            this.amountStr = amountStr;
            this.expectedPoints = expectedPoints;
        }

        // plain Mockito @Mock declarations — NO Spring context, no @MockBean
        @Mock private CustomerRepository customerRepository;
        @Mock private EventBus eventBus;
        @InjectMocks private LoyaltyPointsService loyaltyPointsService;

        @Category(Boundary.class)
        @Test
        public void ac1_floorsPointsToWholeDollars() {
            // AC-1: 1 point per $1 spent, rounded down
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(CUSTOMER_ID, 0)); // stub — provides active customer

            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal(amountStr));

            ArgumentCaptor<Customer> captor = ArgumentCaptor.forClass(Customer.class);
            verify(customerRepository).save(captor.capture()); // mock assertion — save called with updated balance
            assertThat(captor.getValue().getPointsBalance()).isEqualTo(expectedPoints);
        }
    }

    // ------------------------------------------------------------------
    // AC-1: named single-value test (key boundary: $9.99)
    // ------------------------------------------------------------------

    @RunWith(MockitoJUnitRunner.class)
    public static class Ac1PointsCalculation_NamedTests {

        // plain Mockito @Mock declarations — NO Spring context, no @MockBean
        @Mock private CustomerRepository customerRepository;
        @Mock private EventBus eventBus;
        @InjectMocks private LoyaltyPointsService loyaltyPointsService;

        @Category(Boundary.class)
        @Test
        public void ac1_awardsNinePoints_forNineNinetyNine() {
            // AC-1: $9.99 → floor(9.99) = 9 points
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(CUSTOMER_ID, 0)); // stub — provides active customer

            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("9.99"));

            ArgumentCaptor<Customer> captor = ArgumentCaptor.forClass(Customer.class);
            verify(customerRepository).save(captor.capture()); // mock assertion — save called with floor result
            assertThat(captor.getValue().getPointsBalance()).isEqualTo(9);
        }
    }

    // ------------------------------------------------------------------
    // AC-2: Premium customers earn 2x points
    // ------------------------------------------------------------------

    @RunWith(MockitoJUnitRunner.class)
    public static class Ac2PremiumMultiplierTests {

        // plain Mockito @Mock declarations — NO Spring context, no @MockBean
        @Mock private CustomerRepository customerRepository;
        @Mock private EventBus eventBus;
        @InjectMocks private LoyaltyPointsService loyaltyPointsService;

        @Category(HappyPath.class)
        @Test
        public void ac2_doublesPoints_forPremiumCustomer() {
            // AC-2: Premium tier earns 2x
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activePremium(CUSTOMER_ID, 0)); // stub — provides premium customer

            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("10.00"));

            ArgumentCaptor<Customer> captor = ArgumentCaptor.forClass(Customer.class);
            verify(customerRepository).save(captor.capture()); // mock assertion — save called with doubled points
            assertThat(captor.getValue().getPointsBalance()).isEqualTo(20);
        }

        @Category(Edge.class)
        @Test
        public void ac2_doublesFlooredPoints_forPremiumOnFractionalAmount() {
            // AC-2: $9.99 → floor=9, 9×2=18
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activePremium(CUSTOMER_ID, 0)); // stub — provides premium customer

            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("9.99"));

            ArgumentCaptor<Customer> captor = ArgumentCaptor.forClass(Customer.class);
            verify(customerRepository).save(captor.capture()); // mock assertion — save called with floor-then-double result
            assertThat(captor.getValue().getPointsBalance()).isEqualTo(18);
        }

        @Category(HappyPath.class)
        @Test
        public void ac2_doesNotDoublePoints_forStandardCustomer() {
            // AC-2: Standard tier earns 1x (control test)
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(CUSTOMER_ID, 0)); // stub — provides standard customer

            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("10.00"));

            ArgumentCaptor<Customer> captor = ArgumentCaptor.forClass(Customer.class);
            verify(customerRepository).save(captor.capture()); // mock assertion — save called with 1x points
            assertThat(captor.getValue().getPointsBalance()).isEqualTo(10);
        }
    }

    // ------------------------------------------------------------------
    // AC-3: Orders under $5.00 — do nothing, no exception
    // Below-threshold parameterized values
    // ------------------------------------------------------------------

    @RunWith(Parameterized.class)
    public static class Ac3BelowThreshold_ParameterizedTests {

        @Rule
        public MockitoRule mockitoRule = MockitoJUnit.rule();

        @Parameterized.Parameters(name = "${0} is below threshold")
        public static Collection<Object[]> data() {
            return Arrays.asList(new Object[][] {
                { "0.00" },
                { "0.01" },
                { "1.00" },
                { "4.99" },
            });
        }

        private final String amountStr;

        public Ac3BelowThreshold_ParameterizedTests(String amountStr) {
            this.amountStr = amountStr;
        }

        // plain Mockito @Mock declarations — NO Spring context, no @MockBean
        @Mock private CustomerRepository customerRepository;
        @Mock private EventBus eventBus;
        @InjectMocks private LoyaltyPointsService loyaltyPointsService;

        @Category(Boundary.class)
        @Test
        public void ac3_doesNothing_whenAmountIsBelowFiveDollars() {
            // AC-3: no repository or event interaction below threshold
            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal(amountStr));

            verify(customerRepository, never()).findById(any()); // mock assertion — no repository interaction below threshold
            verify(customerRepository, never()).save(any());     // mock assertion — no save below threshold
            verify(eventBus, never()).publish(any());            // mock assertion — no event below threshold
        }
    }

    // ------------------------------------------------------------------
    // AC-3: Exactly $5.00 (boundary — should process)
    // ------------------------------------------------------------------

    @RunWith(MockitoJUnitRunner.class)
    public static class Ac3BelowThreshold_BoundaryTests {

        // plain Mockito @Mock declarations — NO Spring context, no @MockBean
        @Mock private CustomerRepository customerRepository;
        @Mock private EventBus eventBus;
        @InjectMocks private LoyaltyPointsService loyaltyPointsService;

        @Category(Boundary.class)
        @Test
        public void ac3_processesNormally_forExactlyFiveDollars() {
            // AC-3: $5.00 is at (not below) the threshold — must process
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(CUSTOMER_ID, 0)); // stub — provides customer at boundary

            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("5.00"));

            verify(customerRepository).findById(CUSTOMER_ID);        // mock assertion — threshold is inclusive
            verify(customerRepository).save(any(Customer.class));    // mock assertion — save called at threshold
        }
    }

    // ------------------------------------------------------------------
    // AC-4: Suspended account — throw AccountSuspendedException
    // ------------------------------------------------------------------

    @RunWith(MockitoJUnitRunner.class)
    public static class Ac4SuspendedAccountTests {

        // plain Mockito @Mock declarations — NO Spring context, no @MockBean
        @Mock private CustomerRepository customerRepository;
        @Mock private EventBus eventBus;
        @InjectMocks private LoyaltyPointsService loyaltyPointsService;

        @Category(Negative.class)
        @Test
        public void ac4_throwsAccountSuspendedException_forSuspendedCustomer() {
            // AC-4: suspended account must not accumulate points
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(suspended(CUSTOMER_ID)); // stub — provides suspended customer

            assertThatThrownBy(() ->
                loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("20.00")))
                .isInstanceOf(AccountSuspendedException.class);
        }

        @Category(Negative.class)
        @Test
        public void ac4_doesNotSave_whenAccountIsSuspended() {
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(suspended(CUSTOMER_ID)); // stub — provides suspended customer

            assertThatThrownBy(() ->
                loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("20.00")))
                .isInstanceOf(AccountSuspendedException.class);

            verify(customerRepository, never()).save(any()); // mock assertion — save must not happen for suspended account
        }

        @Category(Negative.class)
        @Test
        public void ac4_doesNotPublishEvent_whenAccountIsSuspended() {
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(suspended(CUSTOMER_ID)); // stub — provides suspended customer

            assertThatThrownBy(() ->
                loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("20.00")))
                .isInstanceOf(AccountSuspendedException.class);

            verify(eventBus, never()).publish(any()); // mock assertion — event must not fire for suspended account
        }
    }

    // ------------------------------------------------------------------
    // AC-5: Points are additive
    // ------------------------------------------------------------------

    @RunWith(MockitoJUnitRunner.class)
    public static class Ac5AdditivePointsTests {

        // plain Mockito @Mock declarations — NO Spring context, no @MockBean
        @Mock private CustomerRepository customerRepository;
        @Mock private EventBus eventBus;
        @InjectMocks private LoyaltyPointsService loyaltyPointsService;

        @Category(HappyPath.class)
        @Test
        public void ac5_addsPointsToExistingBalance() {
            // AC-5: new points added to existing balance, not replacing it
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(CUSTOMER_ID, 100)); // stub — customer starts with 100 points

            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("10.00"));

            ArgumentCaptor<Customer> captor = ArgumentCaptor.forClass(Customer.class);
            verify(customerRepository).save(captor.capture()); // mock assertion — saved customer has additive balance
            assertThat(captor.getValue().getPointsBalance()).isEqualTo(110);
        }

        @Category(Negative.class)
        @Test
        public void ac5_doesNotReplaceExistingBalance() {
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(CUSTOMER_ID, 200)); // stub — customer starts with 200 points

            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("15.00"));

            ArgumentCaptor<Customer> captor = ArgumentCaptor.forClass(Customer.class);
            verify(customerRepository).save(captor.capture()); // mock assertion — balance is 200+15, not just 15
            assertThat(captor.getValue().getPointsBalance()).isEqualTo(215);
        }
    }

    // ------------------------------------------------------------------
    // AC-6: Persisted via CustomerRepository.save()
    // ------------------------------------------------------------------

    @RunWith(MockitoJUnitRunner.class)
    public static class Ac6PersistenceTests {

        // plain Mockito @Mock declarations — NO Spring context, no @MockBean
        @Mock private CustomerRepository customerRepository;
        @Mock private EventBus eventBus;
        @InjectMocks private LoyaltyPointsService loyaltyPointsService;

        @Category(HappyPath.class)
        @Test
        public void ac6_callsSaveExactlyOnce() {
            // AC-6: save must be called exactly once per awardPoints call
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(CUSTOMER_ID, 0)); // stub — provides active customer

            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("10.00"));

            verify(customerRepository).save(any(Customer.class)); // mock assertion — exactly one save per awardPoints call
        }

        @Category(HappyPath.class)
        @Test
        public void ac6_savesCustomerWithCorrectIdAndUpdatedBalance() {
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(CUSTOMER_ID, 0)); // stub — provides active customer

            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("10.00"));

            ArgumentCaptor<Customer> captor = ArgumentCaptor.forClass(Customer.class);
            verify(customerRepository).save(captor.capture()); // mock assertion — captures saved customer for field assertions
            assertThat(captor.getValue().getId()).isEqualTo(CUSTOMER_ID);
            assertThat(captor.getValue().getPointsBalance()).isEqualTo(10);
        }
    }

    // ------------------------------------------------------------------
    // AC-7: save() failure → PointsAwardException, balance unchanged
    // ------------------------------------------------------------------

    @RunWith(MockitoJUnitRunner.class)
    public static class Ac7SaveFailureTests {

        // plain Mockito @Mock declarations — NO Spring context, no @MockBean
        @Mock private CustomerRepository customerRepository;
        @Mock private EventBus eventBus;
        @InjectMocks private LoyaltyPointsService loyaltyPointsService;

        @Category(Negative.class)
        @Test
        public void ac7_throwsPointsAwardException_whenSaveFails() {
            // AC-7: save failure must be wrapped in PointsAwardException
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(CUSTOMER_ID, 0)); // stub — provides active customer
            doThrow(new RuntimeException("DB error")).when(customerRepository).save(any());             // stub — simulates DB failure

            assertThatThrownBy(() ->
                loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("10.00")))
                .isInstanceOf(PointsAwardException.class);
        }

        @Category(Negative.class)
        @Test
        public void ac7_wrapsOriginalExceptionAsCause() {
            RuntimeException dbError = new RuntimeException("DB error");
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(CUSTOMER_ID, 0)); // stub — provides active customer
            doThrow(dbError).when(customerRepository).save(any());                                      // stub — simulates DB failure with specific instance

            assertThatThrownBy(() ->
                loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("10.00")))
                .isInstanceOf(PointsAwardException.class)
                .hasCause(dbError);
        }

        @Category(Negative.class)
        @Test
        public void ac7_doesNotUpdateInMemoryBalance_whenSaveFails() {
            // AC-7: in-memory balance rollback — object balance must be original value
            Customer customer = activeStandard(CUSTOMER_ID, 50);
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(customer);                        // stub — provides customer with balance 50
            doThrow(new RuntimeException("DB error")).when(customerRepository).save(any());             // stub — simulates DB failure

            assertThatThrownBy(() ->
                loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("10.00")))
                .isInstanceOf(PointsAwardException.class);

            assertThat(customer.getPointsBalance()).isEqualTo(50); // in-memory balance must roll back
        }

        @Category(Negative.class)
        @Test
        public void ac7_doesNotPublishEvent_whenSaveFails() {
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(CUSTOMER_ID, 0)); // stub — provides active customer
            doThrow(new RuntimeException("DB error")).when(customerRepository).save(any());             // stub — simulates DB failure

            assertThatThrownBy(() ->
                loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("10.00")))
                .isInstanceOf(PointsAwardException.class);

            verify(eventBus, never()).publish(any()); // mock assertion — event must not fire when save fails
        }
    }

    // ------------------------------------------------------------------
    // AC-8: AwardEvent published after successful save, strict ordering
    // ------------------------------------------------------------------

    @RunWith(MockitoJUnitRunner.class)
    public static class Ac8EventPublishingTests {

        // plain Mockito @Mock declarations — NO Spring context, no @MockBean
        @Mock private CustomerRepository customerRepository;
        @Mock private EventBus eventBus;
        @InjectMocks private LoyaltyPointsService loyaltyPointsService;

        @Category(HappyPath.class)
        @Test
        public void ac8_publishesAwardEvent_afterSuccessfulSave() {
            // AC-8: event published for every successful award
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(CUSTOMER_ID, 0)); // stub — provides active customer

            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("10.00"));

            verify(eventBus).publish(any(AwardEvent.class)); // mock assertion — event published on success
        }

        @Category(HappyPath.class)
        @Test
        public void ac8_publishesEventWithCorrectCustomerId() {
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(CUSTOMER_ID, 0)); // stub — provides active customer

            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("10.00"));

            ArgumentCaptor<AwardEvent> captor = ArgumentCaptor.forClass(AwardEvent.class);
            verify(eventBus).publish(captor.capture()); // mock assertion — captures event for field assertions
            assertThat(captor.getValue().getCustomerId()).isEqualTo(CUSTOMER_ID);
        }

        @Category(HappyPath.class)
        @Test
        public void ac8_publishesEventWithCorrectPointsAwarded() {
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(CUSTOMER_ID, 0)); // stub — provides active customer

            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("9.99"));

            ArgumentCaptor<AwardEvent> captor = ArgumentCaptor.forClass(AwardEvent.class);
            verify(eventBus).publish(captor.capture()); // mock assertion — event carries floor(9.99)=9 points
            assertThat(captor.getValue().getPointsAwarded()).isEqualTo(9);
        }

        @Category(HappyPath.class)
        @Test
        public void ac8_saveOccursStrictlyBeforePublish() {
            // AC-8: ordering guarantee — save must happen before event publish
            when(customerRepository.findById(CUSTOMER_ID)).thenReturn(activeStandard(CUSTOMER_ID, 0)); // stub — provides active customer

            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("10.00"));

            InOrder order = inOrder(customerRepository, eventBus);
            order.verify(customerRepository).save(any(Customer.class)); // mock assertion — save first
            order.verify(eventBus).publish(any(AwardEvent.class));      // mock assertion — then publish
        }

        @Category(Edge.class)
        @Test
        public void ac8_doesNotPublishEvent_whenAmountIsBelowThreshold() {
            // AC-8 + AC-3 interaction: no event if amount is below threshold
            loyaltyPointsService.awardPoints(CUSTOMER_ID, new BigDecimal("4.99"));

            verify(eventBus, never()).publish(any()); // mock assertion — no event below threshold
        }
    }
}
