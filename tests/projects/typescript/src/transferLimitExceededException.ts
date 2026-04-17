// RED phase stub — class must exist so instanceof checks are reachable.
export class TransferLimitExceededException extends Error {
  remainingLimitCents = 0;
  attemptedAmountCents = 0;
}
