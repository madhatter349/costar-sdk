import json
import pathlib
import unittest

from jsonschema import Draft202012Validator


ROOT = pathlib.Path(__file__).resolve().parents[1]


class FixtureSchemaTest(unittest.TestCase):
    def test_every_api_fixture_validates_against_curated_schema(self):
        fixtures = sorted((ROOT / "data" / "fixtures" / "api").glob("*.json"))
        self.assertEqual(len(fixtures), 34)
        for fixture in fixtures:
            schema_file = ROOT / "data" / "schemas" / f"{fixture.stem}.json"
            self.assertTrue(schema_file.exists(), fixture.name)
            record = json.loads(schema_file.read_text())
            Draft202012Validator(record["response_schema"]).validate(
                json.loads(fixture.read_text())
            )

    def test_fixture_values_are_placeholders(self):
        def strings(value):
            if isinstance(value, dict):
                for v in value.values():
                    yield from strings(v)
            elif isinstance(value, list):
                for v in value:
                    yield from strings(v)
            elif isinstance(value, str):
                yield value

        for fixture in (ROOT / "data" / "fixtures" / "api").glob("*.json"):
            values = list(strings(json.loads(fixture.read_text())))
            if values:
                self.assertEqual(set(values), {"<string>"}, fixture.name)

    def test_fixture_index_covers_all_fixtures(self):
        index = json.loads((ROOT / "data" / "fixtures" / "api_index.json").read_text())
        files = {p.name for p in (ROOT / "data" / "fixtures" / "api").glob("*.json")}
        self.assertEqual(files, set(index["fixtures"]))

    def test_tool_examples_still_validate(self):
        from jsonschema import Draft202012Validator
        contracts = json.loads((ROOT / "data" / "schemas" / "tool-contracts.json").read_text()) \
            if (ROOT / "data" / "schemas" / "tool-contracts.json").exists() else None
        if contracts is None:
            return
        by_name = {t["name"]: t for t in contracts["tools"]}
        examples = json.loads((ROOT / "data" / "fixtures" / "tool-examples.json").read_text())["examples"]
        for ex in examples:
            Draft202012Validator(by_name[ex["tool"]]["inputSchema"]).validate(ex["input"])
            Draft202012Validator(by_name[ex["tool"]]["outputSchema"]).validate(ex["output"])


if __name__ == "__main__":
    unittest.main()
