class DiscountService:
    TIERS = [(500, 0.15), (250, 0.10), (100, 0.05)]

    def calculate(self, subtotal: float, customer_tier: str = 'standard') -> float:
        if subtotal < 0:
            raise ValueError('Subtotal must be non-negative')
        if customer_tier == 'vip':
            return subtotal * 0.20
        for threshold, rate in self.TIERS:
            if subtotal >= threshold:
                return subtotal * rate
        return 0.0

    def apply_code(self, subtotal: float, code: str | None) -> float:
        if not code or not str(code).strip():
            return subtotal
        code = code.strip().upper()
        if code == 'FREESHIP':
            return subtotal  # shipping handled elsewhere
        raise ValueError(f'Unknown discount code: {code}')
