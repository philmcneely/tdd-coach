// Input: existing source file — used for "generate tests from code" workflow
export class Calculator {
  add(a: number, b: number): number {
    return a + b;
  }

  divide(a: number, b: number): number {
    if (b === 0) throw new Error('Division by zero');
    return a / b;
  }

  applyDiscount(subtotal: number, code: string): number {
    if (subtotal < 0) throw new Error('Subtotal cannot be negative');
    if (code === 'SAVE10') return subtotal * 0.9;
    if (code === 'SAVE20') return subtotal * 0.8;
    return subtotal;
  }
}
