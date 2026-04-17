# Spec: TransferLimitService — RED phase TDD input
# Format: natural language description (no code exists)
# Framework: Jest, TypeScript

A TransferLimitService controls whether a money transfer can proceed:
- A standard customer can send up to $1,000 per day (rolling 24h window)
- A verified customer can send up to $10,000 per day
- A blocked customer cannot send anything regardless of amount
- If adding the new transfer would exceed the daily limit, throw TransferLimitExceededException
  with remainingLimitCents and attemptedAmountCents fields
- The daily total resets per customer, not globally
- If the customer does not exist, throw CustomerNotFoundException
- Amounts are in cents (integers) to avoid floating point

Dependencies to mock:
- CustomerRepository: getById(id: string) -> Customer | null
- TransferRepository: getTransfersInLast24Hours(customerId: string) -> Transfer[]
- Customer shape: { id: string, tier: 'standard' | 'verified' | 'blocked' }
