# Spec: LoyaltyPointsService — RED phase TDD input
# Format: full AC list (no code exists)
# Framework: JUnit 5, Java, Mockito, AssertJ

Feature: Loyalty Points Service

AC-1: When a customer completes a purchase, award 1 point per $1 spent (rounded down)
AC-2: Premium customers earn 2x points on all purchases
AC-3: Points cannot be awarded on orders under $5.00 (minimum order threshold)
AC-4: If the customer account is suspended, throw AccountSuspendedException — do not award points
AC-5: Points are added to the customer's existing balance, not replacing it
AC-6: The updated balance is persisted via CustomerRepository.save()
AC-7: If CustomerRepository.save() fails, throw PointsAwardException and do not update the in-memory balance
AC-8: Award events are published to an EventBus after successful save

Dependencies to mock:
- CustomerRepository: findById(String) -> Customer, save(Customer)
- EventBus: publish(Object)
- Customer: id, tier (STANDARD|PREMIUM), status (ACTIVE|SUSPENDED), pointsBalance
- AwardEvent: customerId, pointsAwarded
- AccountSuspendedException extends RuntimeException
- PointsAwardException extends RuntimeException (wraps cause)
