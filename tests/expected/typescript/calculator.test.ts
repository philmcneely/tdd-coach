import { Calculator } from './calculator';

describe('Calculator', () => {
  let calc: Calculator;

  beforeEach(() => {
    calc = new Calculator();
  });

  afterEach(() => {
    jest.restoreAllMocks();
  });

  describe('add', () => {
    it('[happy-path] returns the sum of two positive numbers', () => {
      expect(calc.add(2, 3)).toBe(5);
    });

    it('[happy-path] returns the sum when one operand is negative', () => {
      expect(calc.add(-4, 10)).toBe(6);
    });

    it('[edge] returns zero when both operands are zero', () => {
      expect(calc.add(0, 0)).toBe(0);
    });

    it('[edge] returns the correct sum for two negative numbers', () => {
      expect(calc.add(-3, -7)).toBe(-10);
    });
  });

  describe('divide', () => {
    it('[happy-path] returns the quotient for valid inputs', () => {
      expect(calc.divide(10, 2)).toBe(5);
    });

    it('[happy-path] returns a decimal quotient when result is not a whole number', () => {
      expect(calc.divide(7, 2)).toBe(3.5);
    });

    it('[edge] returns zero when dividend is zero', () => {
      expect(calc.divide(0, 5)).toBe(0);
    });

    it('[edge] handles negative dividend', () => {
      expect(calc.divide(-10, 2)).toBe(-5);
    });

    it('[edge] handles negative divisor', () => {
      expect(calc.divide(10, -2)).toBe(-5);
    });

    it('[negative] throws when divisor is zero', () => {
      expect(() => calc.divide(10, 0)).toThrow('Division by zero');
    });
  });

  describe('applyDiscount', () => {
    // No test doubles needed — Calculator is a pure value object with no external dependencies
    it.each([
      [100, 'SAVE10',  90,  'happy-path'],
      [100, 'SAVE20',  80,  'happy-path'],
      [100, 'UNKNOWN', 100, 'edge'],
      [200, 'SAVE10',  180, 'happy-path'],
      [200, 'SAVE20',  160, 'happy-path'],
      [50,  'SAVE10',  45,  'happy-path'],
    ])('[%s] applyDiscount(%s, %s) returns %s', (subtotal, code, expected) => {
      expect(calc.applyDiscount(subtotal, code)).toBe(expected);
    });

    it('[edge] returns subtotal unchanged when discount code is empty string', () => {
      expect(calc.applyDiscount(100, '')).toBe(100);
    });

    it('[edge] returns zero when subtotal is zero', () => {
      expect(calc.applyDiscount(0, 'SAVE10')).toBe(0);
    });

    it('[negative] throws when subtotal is negative', () => {
      expect(() => calc.applyDiscount(-1, 'SAVE10')).toThrow('Subtotal cannot be negative');
    });

    it('[boundary] throws when subtotal is exactly -1 (boundary below zero)', () => {
      expect(() => calc.applyDiscount(-1, 'UNKNOWN')).toThrow('Subtotal cannot be negative');
    });
  });
});
