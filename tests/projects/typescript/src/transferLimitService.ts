// RED phase stub — exists so TypeScript resolves the import name.
// No implementation. Tests will fail when they try to call canTransfer().
// Delete and replace with real implementation to move to GREEN.
export class TransferLimitService {
  constructor(..._args: unknown[]) {}
  async canTransfer(..._args: unknown[]): Promise<never> { throw new Error('Not implemented'); }
}
