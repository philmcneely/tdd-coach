import pytest
from src.discount.discount_service import DiscountService

# No test doubles needed — DiscountService is a pure value object with no external dependencies.
# All tests assert on return values directly.


@pytest.fixture
def svc():
    return DiscountService()


class TestCalculateStandardTier:

    @pytest.mark.boundary
    @pytest.mark.parametrize('subtotal,expected', [
        (0.0,    0.0),
        (49.99,  0.0),
        (99.99,  0.0),
        (100.0,  pytest.approx(5.0,    rel=1e-6)),
        (100.01, pytest.approx(5.0005, rel=1e-4)),
        (249.99, pytest.approx(12.4995, rel=1e-4)),
        (250.0,  pytest.approx(25.0,   rel=1e-6)),
        (499.99, pytest.approx(49.999, rel=1e-4)),
        (500.0,  pytest.approx(75.0,   rel=1e-6)),
        (999.0,  pytest.approx(149.85, rel=1e-4)),
    ], ids=[
        'zero', 'below-first-tier', 'just-below-5pct',
        '5pct-exact', 'just-above-5pct', 'just-below-10pct',
        '10pct-exact', 'just-below-15pct', '15pct-exact', 'well-above-15pct',
    ])
    def test_standard_discount_tiers(self, svc, subtotal, expected):
        assert svc.calculate(subtotal) == expected

    @pytest.mark.happy_path
    def test_default_customer_tier_is_standard(self, svc):
        assert svc.calculate(250.0) == svc.calculate(250.0, customer_tier='standard')

    @pytest.mark.boundary
    def test_returns_zero_below_all_tiers(self, svc):
        assert svc.calculate(49.99) == 0.0


class TestCalculateVipTier:

    @pytest.mark.happy_path
    @pytest.mark.parametrize('subtotal,expected', [
        (0.0,   pytest.approx(0.0,   rel=1e-6)),
        (50.0,  pytest.approx(10.0,  rel=1e-6)),
        (100.0, pytest.approx(20.0,  rel=1e-6)),
        (500.0, pytest.approx(100.0, rel=1e-6)),
    ], ids=['vip-zero', 'vip-below-std-min', 'vip-at-5pct-threshold', 'vip-at-15pct-threshold'])
    def test_vip_always_gets_20_percent(self, svc, subtotal, expected):
        assert svc.calculate(subtotal, customer_tier='vip') == expected

    @pytest.mark.happy_path
    def test_vip_overrides_standard_tiers(self, svc):
        standard = svc.calculate(500.0, customer_tier='standard')
        vip = svc.calculate(500.0, customer_tier='vip')
        assert vip > standard

    @pytest.mark.edge
    def test_vip_flag_is_case_sensitive(self, svc):
        # 'VIP' (uppercase) must NOT match the 'vip' branch
        result_upper = svc.calculate(100.0, customer_tier='VIP')
        result_vip   = svc.calculate(100.0, customer_tier='vip')
        assert result_upper != result_vip


class TestCalculateValidation:

    @pytest.mark.negative
    def test_raises_on_negative_subtotal(self, svc):
        with pytest.raises(ValueError, match='non-negative'):
            svc.calculate(-1.0)

    @pytest.mark.edge
    def test_zero_subtotal_returns_zero(self, svc):
        assert svc.calculate(0.0) == 0.0

    @pytest.mark.edge
    def test_unknown_tier_falls_through_to_standard_logic(self, svc):
        result = svc.calculate(500.0, customer_tier='platinum')
        assert result == pytest.approx(75.0, rel=1e-6)


class TestApplyCode:

    @pytest.mark.edge
    @pytest.mark.parametrize('code', [None, '', '   '], ids=['none', 'empty-str', 'whitespace'])
    def test_no_code_returns_subtotal_unchanged(self, svc, code):
        assert svc.apply_code(100.0, code) == 100.0

    @pytest.mark.happy_path
    def test_freeship_returns_subtotal_unchanged(self, svc):
        assert svc.apply_code(99.99, 'FREESHIP') == 99.99

    @pytest.mark.edge
    @pytest.mark.parametrize('raw_code', [
        'freeship', 'Freeship', 'FreeShip', '  FREESHIP  ', '  freeship  ',
    ])
    def test_freeship_case_and_whitespace_insensitive(self, svc, raw_code):
        assert svc.apply_code(200.0, raw_code) == 200.0

    @pytest.mark.negative
    def test_unknown_code_raises_value_error(self, svc):
        with pytest.raises(ValueError, match='Unknown discount code'):
            svc.apply_code(100.0, 'BOGUS')

    @pytest.mark.negative
    def test_unknown_code_message_contains_code_name(self, svc):
        with pytest.raises(ValueError, match='INVALID'):
            svc.apply_code(100.0, 'invalid')

    @pytest.mark.negative
    @pytest.mark.parametrize('code', ['SAVE10', 'BLACKFRIDAY', 'HALF'],
                             ids=['save10', 'blackfriday', 'half'])
    def test_various_unknown_codes_raise(self, svc, code):
        with pytest.raises(ValueError, match='Unknown discount code'):
            svc.apply_code(50.0, code)
