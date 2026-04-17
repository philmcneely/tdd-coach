// RED phase stub — empty interface so TypeScript resolves the import.
export interface TransferRepository { getTransfersInLast24Hours(id: string, window?: unknown): Promise<unknown[]>; }
