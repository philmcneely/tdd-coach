// RED phase stub — empty interface so TypeScript resolves the import.
export interface CustomerRepository { getById(id: string): Promise<unknown | null>; }
