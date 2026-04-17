// RED phase stub — exists so TypeScript can resolve the import name.
// No implementation. Tests will fail when they try to instantiate NotificationManager.
// Delete this file and replace with real implementation to move to GREEN.
export class NotificationManager {
  constructor(..._args: unknown[]) {}
  // Return type matches contract: {sent, channel} — no implementation, throws at runtime (RED phase)
  async send(..._args: unknown[]): Promise<{ sent: boolean; channel: string }> { throw new Error('Not implemented'); }
  getSentCount(_userId: string): number { throw new Error('Not implemented'); }
}
