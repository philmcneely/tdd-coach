"""Unit tests for scripts/fixture_generator.py."""

import json

import pytest

from fixture_generator import FixtureGenerator


@pytest.fixture
def gen():
    return FixtureGenerator(seed=42)


class TestBoundaryValues:
    def test_integer_boundaries_include_min_max_and_zero(self, gen):
        values = gen.generate_boundary_values("int", {"min": 0, "max": 100})

        assert 0 in values
        assert 1 in values
        assert 99 in values
        assert 100 in values

    def test_integer_boundaries_negative_min_adds_minus_one(self, gen):
        values = gen.generate_boundary_values("int", {"min": -10, "max": 10})

        assert -10 in values
        assert -1 in values
        assert 0 in values
        assert 10 in values

    def test_integer_boundaries_are_sorted_and_unique(self, gen):
        values = gen.generate_boundary_values("int", {"min": 0, "max": 1})

        assert values == sorted(values)
        assert len(values) == len(set(values))

    def test_string_boundaries_cover_empty_and_over_max(self, gen):
        values = gen.generate_boundary_values(
            "string", {"min_length": 2, "max_length": 5}
        )

        assert "" in values
        assert "aa" in values  # minimum length
        assert "aaaaa" in values  # maximum length
        assert "aaaaaa" in values  # exceeds maximum (invalid input probe)

    def test_string_boundaries_include_special_chars_for_long_fields(self, gen):
        values = gen.generate_boundary_values("string", {"max_length": 20})

        assert any("@#$" in v for v in values)
        assert any("你好" in v for v in values)

    def test_array_boundaries(self, gen):
        values = gen.generate_boundary_values("array", {"min_size": 1, "max_size": 3})

        sizes = [len(v) for v in values]
        assert 0 in sizes  # empty array
        assert 1 in sizes  # min
        assert 3 in sizes  # max
        assert 4 in sizes  # exceeds max

    def test_email_boundaries_mix_valid_and_invalid(self, gen):
        values = gen.generate_boundary_values("email")

        assert "valid@example.com" in values
        assert "invalid" in values
        assert "" in values

    def test_url_boundaries_mix_valid_and_invalid(self, gen):
        values = gen.generate_boundary_values("url")

        assert "https://example.com" in values
        assert "not a url" in values

    def test_unknown_type_returns_empty(self, gen):
        assert gen.generate_boundary_values("quaternion") == []


class TestEdgeCases:
    def test_auth_edge_cases_include_sql_injection(self, gen):
        cases = gen.generate_edge_cases("auth")

        names = {case["name"] for case in cases}
        assert "sql_injection_attempt" in names
        assert "empty_credentials" in names

    def test_form_edge_cases_derived_from_fields(self, gen):
        cases = gen.generate_edge_cases(
            "form", {"fields": [{"name": "email", "type": "email"}]}
        )

        names = {case["name"] for case in cases}
        assert "email_empty" in names
        assert "email_very_long" in names

    def test_unknown_scenario_returns_empty(self, gen):
        assert gen.generate_edge_cases("teleportation") == []


class TestMockData:
    SCHEMA = {
        "name": {"type": "string"},
        "age": {"type": "int", "min": 18, "max": 65},
        "active": {"type": "bool"},
        "email": {"type": "email"},
        "tags": {"type": "array", "items": {"type": "string"}},
    }

    def test_generates_requested_count(self, gen):
        records = gen.generate_mock_data(self.SCHEMA, count=3)
        assert len(records) == 3

    def test_field_types_respected(self, gen):
        record = gen.generate_mock_data(self.SCHEMA, count=1)[0]

        assert isinstance(record["name"], str)
        assert isinstance(record["age"], int)
        assert 18 <= record["age"] <= 65
        assert isinstance(record["active"], bool)
        assert "@example.com" in record["email"]
        assert isinstance(record["tags"], list)

    def test_string_options_are_honoured(self, gen):
        schema = {"status": {"type": "string", "options": ["open", "closed"]}}
        records = gen.generate_mock_data(schema, count=10)

        assert all(r["status"] in ("open", "closed") for r in records)

    def test_seed_makes_output_reproducible(self):
        first = FixtureGenerator(seed=7).generate_mock_data(self.SCHEMA, count=5)
        second = FixtureGenerator(seed=7).generate_mock_data(self.SCHEMA, count=5)

        assert first == second

    def test_unknown_field_type_yields_none(self, gen):
        record = gen.generate_mock_data({"blob": {"type": "binary"}}, count=1)[0]
        assert record["blob"] is None


class TestFixtureFile:
    def test_json_format_round_trips(self, gen):
        data = [{"id": 1}, {"id": 2}]
        content = gen.generate_fixture_file("users", data, format="json")

        assert json.loads(content) == data

    def test_python_format_contains_constant(self, gen):
        content = gen.generate_fixture_file("users", [{"id": 1}], format="python")

        assert "USERS = " in content
        assert "[{'id': 1}]" in content

    def test_yaml_format_emits_keys(self, gen):
        content = gen.generate_fixture_file(
            "cfg", {"name": "test", "nested": {"x": 1}}, format="yaml"
        )

        assert "name: test" in content
        assert "nested:" in content
