import copy
import dataclasses
import json
import pathlib
import unittest
from datetime import datetime, timedelta, timezone

from costar_sdk import (
    ChangeSet,
    FieldChange,
    FieldProvenance,
    FreshnessPolicy,
    HistoryLog,
    Monitor,
    delivery_bundle,
    diff_properties,
    has_high_signal,
    hub_events,
    normalize_property,
    whatsapp_message,
)
from costar_sdk.history import new_change_set
from costar_sdk.provenance import isoformat


ROOT = pathlib.Path(__file__).resolve().parents[1]
ROW = json.loads((ROOT / "data" / "fixtures" / "api" / "search_properties_list.json").read_text())["properties"][0]
NOW = datetime(2026, 12, 25, 16, 0, tzinfo=timezone.utc)


def prop(pid=101, units="120", address="1 Main St"):
    row = copy.deepcopy(ROW)
    row.update({
        "PropertyId": pid,
        "BuildingAddress": address,
        "Units": units,
        "YearBuilt": "1999",
        "TrueOwner": [{"name": "Owner One", "id": 9, "type": "Private"}],
    })
    return normalize_property(row, observed_at=NOW, capture_id="test")


class NormalizationTest(unittest.TestCase):
    def test_property_fields_are_typed_and_provenanced(self):
        p = prop()
        self.assertEqual(p.property_id, 101)
        self.assertEqual(p.address, "1 Main St")
        self.assertEqual(p.units, 120)
        self.assertEqual(p.year_built, 1999)
        self.assertEqual(p.true_owner[0].name, "Owner One")
        self.assertEqual(p.provenance.fields["address"].raw_field, "BuildingAddress")
        self.assertEqual(p.provenance.fields["address"].capture_id, "test")
        self.assertEqual(p.provenance.fields["units"].raw_field, "Units")

    def test_freshness_policy_and_age(self):
        meta = FieldProvenance(
            field="units", source="web_api_v1", endpoint="POST /x", method="POST",
            observed_at=NOW - timedelta(hours=2),
        )
        self.assertEqual(meta.age_seconds(NOW), 7200)
        self.assertTrue(meta.is_fresh(3 * 3600, NOW))
        self.assertFalse(meta.is_fresh(3600, NOW))
        policy = FreshnessPolicy(default_ttl_seconds=3600, overrides={"units": 86400})
        self.assertTrue(policy.is_fresh(meta, NOW))
        self.assertEqual(policy.stale_fields(prop().provenance, NOW), ())
        self.assertEqual(isoformat(NOW), "2026-12-25T16:00:00Z")

    def test_diff_is_field_level_and_raw_is_not_noise(self):
        before = prop()
        after = dataclasses.replace(before, units=130, raw={"different": True})
        changes = diff_properties(before, after, observed_at=NOW)
        self.assertTrue(changes.changed)
        self.assertEqual([c.field for c in changes.changes], ["units"])
        self.assertEqual(changes.changes[0].old, 120)
        self.assertEqual(changes.changes[0].new, 130)
        self.assertEqual(changes.kind, "changed")
        rows = changes.to_rows("run-1")
        self.assertEqual(rows[0]["field"], "units")
        self.assertEqual(rows[0]["run_id"], "run-1")
        self.assertEqual(rows[0]["layer"], "canonical")

    def test_unmapped_native_fields_are_canonical(self):
        row = copy.deepcopy(ROW)
        row.update({
            "InstitutionName": "University of Delaware",
            "IsPowerListing": True,
            "GreenRating": {"isEnergyStar": True, "isLeed": False},
            "SubmarketCluster": "Central",
            "YearBuiltRenovated": "2018",
            "PercentOneBed": "45.0",
        })
        p = normalize_property(row, observed_at=NOW)
        self.assertEqual(p.institution_name, "University of Delaware")
        self.assertTrue(p.is_power_listing)
        self.assertEqual(p.green_rating["isEnergyStar"], True)
        self.assertEqual(p.submarket_cluster, "Central")
        self.assertEqual(p.year_built_renovated, "2018")
        self.assertEqual(p.percent_one_bed, "45.0")

    def test_new_fields_do_not_fire_on_baseline_reload(self):
        row = copy.deepcopy(ROW)
        row.update({
            "InstitutionName": "Baseline Institution",
            "YearBuiltRenovated": "2018",
            "SubmarketCluster": "Baseline Cluster",
        })
        monitor = Monitor.from_dict({"known": {"101": {
            "raw": row, "observed_at": isoformat(NOW),
            "source": "web_api_v1", "endpoint": "POST /x",
        }}})
        current = normalize_property(row, observed_at=NOW)
        changes = diff_properties(monitor.known[101], current, observed_at=NOW)
        self.assertFalse(changes.changed, [c.field for c in changes.changes])

    def test_new_field_change_is_detected(self):
        row = copy.deepcopy(ROW)
        row.update({"InstitutionName": "Old Institution", "YearBuiltRenovated": "2018"})
        before = normalize_property(row, observed_at=NOW)
        row2 = copy.deepcopy(row)
        row2["InstitutionName"] = "New Institution"
        row2["YearBuiltRenovated"] = "2019"
        after = normalize_property(row2, observed_at=NOW)
        changes = diff_properties(before, after, observed_at=NOW)
        self.assertEqual({c.field for c in changes.changes},
                         {"institution_name", "year_built_renovated"})

    def test_unchanged_diff_has_no_changes(self):
        changes = diff_properties(prop(), prop(), observed_at=NOW)
        self.assertFalse(changes.changed)
        self.assertEqual(changes.kind, "unchanged")


class MonitorTest(unittest.TestCase):
    def test_plan_fetches_new_and_stale_only(self):
        m = Monitor(known={101: prop()}, last_seen={101: NOW - timedelta(days=2)})
        plan = m.plan([101, 102], complete=True, max_age_seconds=86400, now=NOW)
        self.assertEqual(plan.new_ids, (102,))
        self.assertEqual(plan.missing_ids, ())
        self.assertEqual(plan.stale_ids, (101,))
        self.assertEqual(plan.fetch_ids, (102, 101))
        self.assertEqual(plan.known_count, 1)

    def test_observe_new_changed_unchanged(self):
        m = Monitor()
        first = m.observe(prop(), now=NOW)
        self.assertEqual(first.kind, "new")
        self.assertEqual(first.change_set.kind, "new")
        same = m.observe(prop(), now=NOW)
        self.assertEqual(same.kind, "unchanged")
        changed = m.observe(dataclasses.replace(prop(), units=121), now=NOW)
        self.assertEqual(changed.kind, "changed")
        self.assertEqual(changed.change_set.changes[0].field, "units")
        self.assertEqual(m.state()["known_count"], 1)
        removed = m.remove_missing([101])
        self.assertEqual(removed, (101,))
        self.assertEqual(m.known, {})

    def test_monitor_state_round_trip(self):
        m = Monitor()
        m.observe(prop(), now=NOW)
        restored = Monitor.from_dict(m.to_dict())
        self.assertEqual(set(restored.known), {101})
        self.assertEqual(restored.known[101].units, 120)
        self.assertEqual(restored.known[101].address, "1 Main St")
        self.assertEqual(restored.last_seen[101], NOW)
        self.assertEqual(restored.observe(prop(), now=NOW).kind, "unchanged")

    def test_history_log_and_rows(self):
        changes = diff_properties(prop(), dataclasses.replace(prop(), units=121), observed_at=NOW)
        log = HistoryLog()
        log.append(changes)
        self.assertEqual(len(log), 1)
        self.assertEqual(log.timeline(101)[0]["field"], "units")
        self.assertEqual(log.rows("run")[0]["new"], "121")


class DeliveryTest(unittest.TestCase):
    def test_delivery_bundle_has_hub_events_and_whatsapp_text(self):
        changes = diff_properties(prop(), dataclasses.replace(prop(), units=121), observed_at=NOW)
        bundle = delivery_bundle([changes], subject="CoStar change — test")
        self.assertEqual(bundle["counts"]["properties"], 1)
        self.assertEqual(bundle["counts"]["events"], 1)
        event = bundle["hub_events"][0]
        self.assertEqual(event["property_id"], "101")
        self.assertEqual(event["field"], "units")
        self.assertEqual(event["old"], 120)
        self.assertEqual(event["new"], 121)
        text = bundle["whatsapp_text"]
        self.assertIn("1 Main St", text)
        self.assertIn("units: 120 → 121", text)
        self.assertIn("product.costar.com/redir", text)
        self.assertNotIn("email", text.lower())

    def test_whatsapp_orders_high_signal_changes_first(self):
        rent = ChangeSet(
            property_id=2, observed_at=NOW, address="2 Rent St",
            changes=(FieldChange("average_asking_per_unit", 1000, 1001),),
        )
        owner = ChangeSet(
            property_id=1, observed_at=NOW, address="1 Owner St",
            changes=(FieldChange("true_owner", "A", "B"),),
        )
        text = whatsapp_message([rent, owner])
        self.assertLess(text.index("1 Owner St"), text.index("2 Rent St"))

    def test_high_signal_predicate_ignores_rent_only_churn(self):
        rent = ChangeSet(
            property_id=2, observed_at=NOW, address="2 Rent St",
            changes=(FieldChange("average_asking_per_unit", 1000, 1001),),
        )
        owner = ChangeSet(
            property_id=1, observed_at=NOW, address="1 Owner St",
            changes=(FieldChange("true_owner", "A", "B"),),
        )
        self.assertFalse(has_high_signal([rent]))
        self.assertTrue(has_high_signal([rent, owner]))
        self.assertTrue(has_high_signal([new_change_set(prop())]))

    def test_new_event_and_truncation(self):
        new = new_change_set(prop())
        self.assertEqual(new.kind, "new")
        self.assertEqual(new.changes[0].field, "new")
        self.assertEqual(new.changes[0].new, "1 Main St")
        events = hub_events([new])
        self.assertEqual(events[0]["field"], "new")
        self.assertEqual(events[0]["new"], "1 Main St")
        many = [new] * 20
        text = whatsapp_message(many, max_chars=200)
        self.assertLessEqual(len(text), 200)


if __name__ == "__main__":
    unittest.main()
