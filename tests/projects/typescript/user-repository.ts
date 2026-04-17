// RED phase stub — empty interface so TypeScript resolves the import.
export interface UserRepository { getById(id: string): Promise<unknown | null>; }
