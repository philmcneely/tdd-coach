// RED phase: TransferLimitService — no implementation exists yet
// Framework: Jest 29+, TypeScript
// Run after creating empty stubs for all imported types to reach true RED
//
// Interface rule: CustomerRepository and TransferRepository are injected as
// interfaces (types). This is the correct ports-and-adapters pattern — the SUT
// depends on abstractions, not concrete DB implementations. Jest stubs replace
// real repositories without jest.mock() at the module level.

import { TransferLimitService } from './src/transferLimitService';
import { TransferLimitExceededException } from './src/transferLimitExceededException';
import { CustomerNotFoundException } from './src/customerNotFoundException';
import type { CustomerRepository } from './src/customerRepository';
import type { TransferRepository } from './src/transferRepository';

const STANDARD_LIMIT_CENTS = 100_000;  // $1,000
const VERIFIED_LIMIT_CENTS = 1_000_000; // $10,000

function makeCustomerRepo(): jest.Mocked<CustomerRepository> {
  return { getById: jest.fn() } as jest.Mocked<CustomerRepository>; // stub — provides customer data; no real DB
}

function makeTransferRepo(): jest.Mocked<TransferRepository> {
  return { getTransfersInLast24Hours: jest.fn() } as jest.Mocked<TransferRepository>; // stub — provides transfer history; no real DB
}

describe('TransferLimitService', () => {
  let customerRepo: jest.Mocked<CustomerRepository>;
  let transferRepo: jest.Mocked<TransferRepository>;
  let service: TransferLimitService;

  beforeEach(() => {
    customerRepo = makeCustomerRepo();
    transferRepo = makeTransferRepo();
    service = new TransferLimitService(customerRepo, transferRepo);
  });

  afterEach(() => {
    jest.restoreAllMocks();
  });

  describe('canTransfer', () => {

    describe('when customer does not exist', () => {
      it('[negative] throws CustomerNotFoundException', async () => {
        customerRepo.getById.mockResolvedValue(null); // stub — simulates unknown customer
        await expect(service.canTransfer('unknown-id', 500))
          .rejects.toThrow(CustomerNotFoundException);
      });

      it('[negative] throws CustomerNotFoundException containing the customer id', async () => {
        customerRepo.getById.mockResolvedValue(null); // stub — simulates unknown customer
        const err = await service.canTransfer('cust-99', 500).catch((e: unknown) => e) as CustomerNotFoundException;
        expect(err).toBeInstanceOf(CustomerNotFoundException);
        expect(err.customerId).toBe('cust-99');
      });
    });

    describe('when customer tier is blocked', () => {
      beforeEach(() => {
        customerRepo.getById.mockResolvedValue({ id: 'cust-blocked', tier: 'blocked' }); // stub — blocked customer
        transferRepo.getTransfersInLast24Hours.mockResolvedValue([]);                     // stub — no prior transfers
      });

      it('[negative] throws TransferLimitExceededException even for a 1-cent transfer', async () => {
        await expect(service.canTransfer('cust-blocked', 1))
          .rejects.toThrow(TransferLimitExceededException);
      });

      it('[negative] throws with remainingLimitCents of 0', async () => {
        const err = await service.canTransfer('cust-blocked', 1).catch((e: unknown) => e) as TransferLimitExceededException;
        expect(err.remainingLimitCents).toBe(0);
      });

      it('[negative] throws with correct attemptedAmountCents', async () => {
        const err = await service.canTransfer('cust-blocked', 250).catch((e: unknown) => e) as TransferLimitExceededException;
        expect(err.attemptedAmountCents).toBe(250);
      });
    });

    describe('standard customer — within limit', () => {
      beforeEach(() => {
        customerRepo.getById.mockResolvedValue({ id: 'cust-std', tier: 'standard' }); // stub — standard-tier customer
      });

      it('[happy-path] returns true when no prior transfers and amount is below limit', async () => {
        transferRepo.getTransfersInLast24Hours.mockResolvedValue([]); // stub — clean slate
        await expect(service.canTransfer('cust-std', 50_000)).resolves.toBe(true);
      });

      it('[boundary] returns true when amount equals the full daily limit (boundary — at cap)', async () => {
        transferRepo.getTransfersInLast24Hours.mockResolvedValue([]); // stub — clean slate
        await expect(service.canTransfer('cust-std', STANDARD_LIMIT_CENTS)).resolves.toBe(true);
      });

      it('[boundary] returns true when prior transfers plus amount equals limit exactly', async () => {
        transferRepo.getTransfersInLast24Hours.mockResolvedValue([{ amountCents: 70_000 }]); // stub — $700 already transferred
        await expect(service.canTransfer('cust-std', 30_000)).resolves.toBe(true);
      });
    });

    describe('standard customer — would exceed limit', () => {
      beforeEach(() => {
        customerRepo.getById.mockResolvedValue({ id: 'cust-std', tier: 'standard' }); // stub — standard-tier customer
      });

      it('[negative] throws TransferLimitExceededException when 1 cent over limit', async () => {
        transferRepo.getTransfersInLast24Hours.mockResolvedValue([]); // stub — clean slate
        await expect(service.canTransfer('cust-std', STANDARD_LIMIT_CENTS + 1))
          .rejects.toThrow(TransferLimitExceededException);
      });

      it('[negative] throws when prior transfers leave no remaining quota', async () => {
        transferRepo.getTransfersInLast24Hours.mockResolvedValue([{ amountCents: STANDARD_LIMIT_CENTS }]); // stub — fully exhausted
        await expect(service.canTransfer('cust-std', 1))
          .rejects.toThrow(TransferLimitExceededException);
      });

      it('[negative] throws with correct remainingLimitCents', async () => {
        transferRepo.getTransfersInLast24Hours.mockResolvedValue([{ amountCents: 70_000 }]); // stub — $700 used
        const err = await service.canTransfer('cust-std', 40_000).catch((e: unknown) => e) as TransferLimitExceededException;
        expect(err.remainingLimitCents).toBe(30_000);
      });

      it('[negative] throws with correct attemptedAmountCents', async () => {
        transferRepo.getTransfersInLast24Hours.mockResolvedValue([{ amountCents: 90_000 }]); // stub — $900 used
        const err = await service.canTransfer('cust-std', 20_000).catch((e: unknown) => e) as TransferLimitExceededException;
        expect(err.attemptedAmountCents).toBe(20_000);
      });
    });

    describe('verified customer — within limit', () => {
      beforeEach(() => {
        customerRepo.getById.mockResolvedValue({ id: 'cust-ver', tier: 'verified' }); // stub — verified-tier customer
        transferRepo.getTransfersInLast24Hours.mockResolvedValue([]);                  // stub — clean slate
      });

      it('[happy-path] returns true for an amount that would exceed the standard limit', async () => {
        await expect(service.canTransfer('cust-ver', 200_000)).resolves.toBe(true);
      });

      it('[boundary] returns true at the full verified daily limit (boundary — at cap)', async () => {
        await expect(service.canTransfer('cust-ver', VERIFIED_LIMIT_CENTS)).resolves.toBe(true);
      });
    });

    describe('verified customer — would exceed limit', () => {
      beforeEach(() => {
        customerRepo.getById.mockResolvedValue({ id: 'cust-ver', tier: 'verified' }); // stub — verified-tier customer
        transferRepo.getTransfersInLast24Hours.mockResolvedValue([]);                  // stub — clean slate
      });

      it('[negative] throws when 1 cent over the verified daily limit', async () => {
        await expect(service.canTransfer('cust-ver', VERIFIED_LIMIT_CENTS + 1))
          .rejects.toThrow(TransferLimitExceededException);
      });

      it('[negative] throws with correct remainingLimitCents for verified tier', async () => {
        transferRepo.getTransfersInLast24Hours.mockResolvedValue([{ amountCents: 600_000 }]); // stub — $6,000 used
        const err = await service.canTransfer('cust-ver', 500_000).catch((e: unknown) => e) as TransferLimitExceededException;
        expect(err.remainingLimitCents).toBe(400_000);
      });
    });

    describe('rolling 24h window', () => {
      it('[happy-path] queries TransferRepository with correct customerId', async () => {
        customerRepo.getById.mockResolvedValue({ id: 'cust-xyz', tier: 'standard' }); // stub — standard customer
        transferRepo.getTransfersInLast24Hours.mockResolvedValue([]);                   // stub — clean slate
        await service.canTransfer('cust-xyz', 1_000);
        expect(transferRepo.getTransfersInLast24Hours).toHaveBeenCalledWith('cust-xyz'); // mock assertion — correct delegation
      });

      it('[edge] queries the 24h window using the correct time range', async () => {
        const now = new Date('2026-01-15T12:00:00.000Z');
        jest.useFakeTimers().setSystemTime(now); // stub — controls system clock for window calculation

        customerRepo.getById.mockResolvedValue({ id: 'cust-std', tier: 'standard' }); // stub — standard customer
        transferRepo.getTransfersInLast24Hours.mockResolvedValue([]);                   // stub — clean slate

        await service.canTransfer('cust-std', 1_000);

        expect(transferRepo.getTransfersInLast24Hours).toHaveBeenCalledWith( // mock assertion — window boundaries
          'cust-std',
          expect.objectContaining({
            from: new Date('2026-01-14T12:00:00.000Z'),
            to: now,
          }),
        );

        jest.useRealTimers();
      });
    });

    describe('standard tier — parametrised boundary cases', () => {
      beforeEach(() => {
        customerRepo.getById.mockResolvedValue({ id: 'cust-std', tier: 'standard' }); // stub — standard-tier customer
        transferRepo.getTransfersInLast24Hours.mockResolvedValue([]);                   // stub — clean slate
      });

      it.each([
        [1,                   true],
        [50_000,              true],
        [99_999,              true],
        [STANDARD_LIMIT_CENTS, true],   // at cap — allowed
        [STANDARD_LIMIT_CENTS + 1, false], // one cent over — rejected
        [500_000,             false],
      ])('[boundary] canTransfer(amount=%i) → %s', async (amount, shouldPass) => {
        if (shouldPass) {
          await expect(service.canTransfer('cust-std', amount)).resolves.toBe(true);
        } else {
          await expect(service.canTransfer('cust-std', amount))
            .rejects.toThrow(TransferLimitExceededException);
        }
      });
    });

    describe('verified tier — parametrised boundary cases', () => {
      beforeEach(() => {
        customerRepo.getById.mockResolvedValue({ id: 'cust-ver', tier: 'verified' }); // stub — verified-tier customer
        transferRepo.getTransfersInLast24Hours.mockResolvedValue([]);                   // stub — clean slate
      });

      it.each([
        [1,                    true],
        [STANDARD_LIMIT_CENTS, true],        // standard cap is not verified cap
        [STANDARD_LIMIT_CENTS + 1, true],    // above standard, still under verified
        [999_999,              true],
        [VERIFIED_LIMIT_CENTS, true],        // at verified cap — allowed
        [VERIFIED_LIMIT_CENTS + 1, false],   // one cent over verified cap — rejected
      ])('[boundary] canTransfer(amount=%i) → %s', async (amount, shouldPass) => {
        if (shouldPass) {
          await expect(service.canTransfer('cust-ver', amount)).resolves.toBe(true);
        } else {
          await expect(service.canTransfer('cust-ver', amount))
            .rejects.toThrow(TransferLimitExceededException);
        }
      });
    });

  });
});
