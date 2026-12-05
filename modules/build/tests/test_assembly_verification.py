import copy
import unittest

from cad_model_build.assembly_verification import (
    verify_assembly, physical_assembly_change, verify_local_cylinder_axes,
    native_cylinder_lines,
)
from cad_model_build.parameter_verification import _verify_edit_counters, _zero_counter_issue
from cad_model_build.measurements import verify_measurements


def frame(x):
    return {"origin": [x, 0, 0], "x": [1, 0, 0], "y": [0, 1, 0], "z": [0, 0, 1]}


class AssemblyVerificationTests(unittest.TestCase):
    def setUp(self):
        self.bodies = [
            {"name": name, "closed": True, "volume_mm3": 8,
             "minimum": [x-1, -1, 0], "maximum": [x+1, 1, 2]}
            for name, x in (("seed", -5), ("copy", 5))
        ]
        self.tree = {"components": [
            {"id": 0, "name": "root", "bodies": []},
            {"id": 1, "name": "Part", "bodies": ["seed"]},
        ]}
        self.mass = {"occurrences": [
            {"component": 1, "occurrence": i, "path": [i], "frame": frame(x),
             "bodies": [{"name": name, "closed": True, "volume_mm3": 8}]}
            for i, x, name in ((2, -5, "seed"), (3, 5, "copy"))
        ]}
        self.interference = {"unchecked": [], "budget_exceeded": False,
                             "checked": 2, "interferences": []}
        self.contract = {"placements": [
            {"definition": "Part", "frame": frame(x), "volume_mm3": 8}
            for x in (-5, 5)
        ], "contacts": []}

    def verify(self):
        return verify_assembly(self.bodies, self.tree, self.mass, self.interference,
                               self.contract, tolerance_mm=0.0001, tolerance_mm3=0.05)

    def test_linked_placements(self):
        identities, _ = self.verify()
        self.assertEqual(identities, [(1, 2, (2,)), (1, 3, (3,))])

    def test_wrong_owner_rejected(self):
        self.tree["components"][0]["bodies"] = ["stray"]
        with self.assertRaisesRegex(RuntimeError, "ownership"):
            self.verify()

    def test_wrong_pose_rejected(self):
        self.mass["occurrences"][1]["frame"] = frame(-5)
        with self.assertRaisesRegex(RuntimeError, "native placement"):
            self.verify()

    def test_unchecked_interference_rejected(self):
        self.interference["unchecked"] = ["unknown"]
        with self.assertRaisesRegex(RuntimeError, "Incomplete"):
            self.verify()

    def test_unexpected_interference_rejected(self):
        self.interference["interferences"] = [{"a": "seed", "b": "copy", "volume_mm3": 1}]
        with self.assertRaisesRegex(RuntimeError, "Unexpected assembly interferences"):
            self.verify()

    def test_unordered_measurement_retains_strict_geometry(self):
        contract = {"bodies": self.bodies, "unordered_bodies": True,
                    "tolerance_mm": 0.0001, "tolerance_mm3": 0.05}
        verify_measurements(list(reversed(self.bodies)), contract)
        wrong = copy.deepcopy(self.bodies)
        wrong[0]["volume_mm3"] = 10
        with self.assertRaisesRegex(RuntimeError, "geometric match"):
            verify_measurements(wrong, contract)

    def test_zero_counter_requires_physical_change(self):
        identities, _ = self.verify()
        before = {"identities": identities, "mass": self.mass}
        after = copy.deepcopy(before)
        def observed():
            return physical_assembly_change(before, after, tolerance_mm=0.0001, tolerance_mm3=0.05)
        response = {"errors": [], "recomputed": 0, "restored": 0}
        self.assertFalse(observed())
        with self.assertRaisesRegex(RuntimeError, "Native parameter edit failed"):
            _verify_edit_counters(response, physical_change=observed())
        after["mass"]["occurrences"][0]["frame"] = frame(-6)
        self.assertTrue(observed())
        _verify_edit_counters(response, physical_change=observed())
        after["identities"] = []
        self.assertFalse(observed())

    def test_zero_counter_accepts_independent_volume_change(self):
        identities, _ = self.verify()
        before = {"identities": identities, "mass": self.mass}
        after = copy.deepcopy(before)
        after["mass"]["occurrences"][0]["bodies"][0]["volume_mm3"] = 9
        self.assertTrue(physical_assembly_change(before, after, tolerance_mm=0.0001, tolerance_mm3=0.05))

    def test_wrong_parent_rejected(self):
        for placement in self.contract["placements"]:
            placement["parent_definition"] = "root"
        self.tree["components"][1]["parent"] = 0
        self.verify()
        self.tree["components"][1]["parent"] = 9
        with self.assertRaisesRegex(RuntimeError, "native placement"):
            self.verify()

    def test_invalid_counters_rejected_even_with_physical_change(self):
        for response in ({"recomputed": -1}, {"recomputed": True}, {"recomputed": 1, "restored": -1}):
            with self.subTest(response=response), self.assertRaises(RuntimeError):
                _verify_edit_counters(response, physical_change=True)


    def test_physical_change_detects_local_bore_shift_without_pose_or_volume_change(self):
        identities, _ = self.verify()
        before = {"identities": identities, "mass": self.mass,
                  "body_geometry": self.bodies}
        after = copy.deepcopy(before)

        def observed():
            return physical_assembly_change(before, after, tolerance_mm=0.0001,
                                            tolerance_mm3=0.05)

        def report(origin, axis, split=False):
            face = {"cylinder": {"origin": origin, "axis": axis, "radius": 2.7}}
            faces = [face, copy.deepcopy(face)] if split else [face]
            return [{"body": "seed", "native_lines": native_cylinder_lines(faces, 0.0001)}]

        before["cylinder_axes"] = report([24, 0, 0], [0, 0, 1])
        after["cylinder_axes"] = report([24, 0, 11], [0, 0, -1], split=True)
        self.assertFalse(observed())
        after["cylinder_axes"] = report([25, 0, 11], [0, 0, -1])
        self.assertTrue(observed())
        del after["cylinder_axes"]
        self.assertFalse(observed())

    def test_zero_counter_exception_requires_explicit_tracked_edit(self):
        contract = {"assembly": self.contract}
        edit = {"assembly": self.contract}
        changed = {"recomputed": 0, "restored": 0}
        self.assertIsNone(_zero_counter_issue(contract, edit))
        with self.assertRaises(RuntimeError):
            _verify_edit_counters(changed, physical_change=bool(_zero_counter_issue(contract, edit)))
        edit["zero_counter_issue"] = "upstream#494"
        self.assertEqual(_zero_counter_issue(contract, edit), "upstream#494")
        _verify_edit_counters(changed, physical_change=bool(_zero_counter_issue(contract, edit)))
        for invalid_contract, invalid_edit in (({}, edit), (contract, {"zero_counter_issue": "upstream#494"}),
                                                (contract, {**edit, "zero_counter_issue": ""}),
                                                (contract, {**edit, "zero_counter_issue": True})):
            with self.subTest(edit=invalid_edit), self.assertRaises(RuntimeError):
                _zero_counter_issue(invalid_contract, invalid_edit)


    def multi_body_fixture(self):
        self.tree["components"][1]["bodies"].append("detail")
        for index, row in enumerate(self.mass["occurrences"]):
            x = row["frame"]["origin"][0]
            name = f"detail-{index}"
            detail = {"name": name, "closed": True, "volume_mm3": 2,
                      "minimum": [x-1, 2, 0], "maximum": [x+1, 3, 1]}
            self.bodies.append(detail)
            row["bodies"].append({"name": name, "closed": True, "volume_mm3": 2})
            p = self.contract["placements"][index]
            p.pop("volume_mm3")
            p["bodies"] = [dict(self.bodies[index]), dict(detail)]
            p["no_children"] = True
        self.interference["checked"] = 4

    def test_multi_body_linked_component_does_not_need_child_components(self):
        self.multi_body_fixture()
        identities, matched = self.verify()
        self.assertEqual(identities, [(1, 2, (2,)), (1, 3, (3,))])
        self.assertEqual(len(matched), 4)
        self.mass["occurrences"][0]["bodies"].reverse()
        self.verify()
        self.tree["components"][1]["children"] = [{"id": 9}]
        with self.assertRaisesRegex(RuntimeError, "Unexpected child components"):
            self.verify()

    def test_multi_body_contract_rejects_misowned_detail_with_same_volume(self):
        self.multi_body_fixture()
        self.mass["occurrences"][0]["bodies"][1], self.mass["occurrences"][1]["bodies"][1] = (
            self.mass["occurrences"][1]["bodies"][1], self.mass["occurrences"][0]["bodies"][1])
        with self.assertRaisesRegex(RuntimeError, "native placement"):
            self.verify()

    def test_multi_body_contract_rejects_missing_bounds(self):
        self.multi_body_fixture()
        del self.contract["placements"][0]["bodies"][1]["minimum"]
        with self.assertRaisesRegex(RuntimeError, "complete body geometry"):
            self.verify()

    def test_physical_change_checks_nonfirst_body_and_world_bounds(self):
        self.multi_body_fixture()
        identities, _ = self.verify()
        before = {"identities": identities, "mass": self.mass, "body_geometry": self.bodies}
        after = copy.deepcopy(before)
        def observed():
            return physical_assembly_change(before, after, tolerance_mm=0.0001, tolerance_mm3=0.05)
        self.assertFalse(observed())
        after["mass"]["occurrences"][0]["bodies"][1]["volume_mm3"] = 3
        self.assertTrue(observed())
        after = copy.deepcopy(before)
        after["body_geometry"][2]["minimum"][1] += 1
        after["body_geometry"][2]["maximum"][1] += 1
        self.assertTrue(observed())
        after["mass"]["occurrences"][0]["bodies"][1]["name"] = "unexpected"
        self.assertFalse(observed())


    def test_equal_display_names_can_identify_distinct_definitions(self):
        self.tree["components"].append({"id": 4, "name": "Part", "bodies": ["copy"]})
        self.mass["occurrences"][1]["component"] = 4
        self.contract["placements"][0]["definition_key"] = "left"
        self.contract["placements"][1]["definition_key"] = "right"
        self.verify()
        self.contract["placements"][1]["definition_key"] = "left"
        with self.assertRaisesRegex(RuntimeError, "shared component definitions"):
            self.verify()

    def test_linked_groups_cannot_be_exchanged(self):
        self.tree["components"].append({"id": 4, "name": "Part", "bodies": ["copy"]})
        self.mass["occurrences"][1]["component"] = 4
        # Each group needs two linked occurrences, not merely two definitions
        # with the same display name.
        for index, row in enumerate(copy.deepcopy(self.mass["occurrences"])):
            x = 20 + index * 10
            row.update(occurrence=10+index, path=[10+index], frame=frame(x))
            row["bodies"][0]["name"] = f"extra{index}"
            self.mass["occurrences"].append(row)
            self.bodies.append({"name": f"extra{index}", "closed": True,
                                "volume_mm3": 8, "minimum": [x-1,-1,0],
                                "maximum": [x+1,1,2]})
            self.contract["placements"].append({"definition": "Part",
                "frame": frame(x), "volume_mm3": 8})
        self.interference["checked"] = 4
        for index, placement in enumerate(self.contract["placements"]):
            placement["definition_key"] = "left" if index % 2 == 0 else "right"
        self.verify()
        self.mass["occurrences"][2]["component"] = 4
        self.mass["occurrences"][3]["component"] = 1
        with self.assertRaisesRegex(RuntimeError, "Expected linked placements"):
            self.verify()

    def test_contact_requires_exact_occurrence_pair(self):
        for label, p in zip(("seed", "copy"), self.contract["placements"], strict=True):
            p["label"] = label
        self.contract["contacts"] = [{"placements": ["seed", "copy"], "volume_mm3": 1}]
        self.interference["interferences"] = [{
            "a_part": {"component": "Part", "path_ids": [2]},
            "b_part": {"component": "Part", "path_ids": [3]},
            "volume_mm3": 1,
        }]
        self.verify()
        self.interference["interferences"][0]["b_part"]["path_ids"] = [5]
        with self.assertRaisesRegex(RuntimeError, "Unexpected contact count"):
            self.verify()


class LocalCylinderAxisTests(unittest.TestCase):
    def test_quarter_turn_and_reversed_native_axis(self):
        pose = {"origin": [100, 12, 200], "x": [0, 0, -1],
                "y": [0, 1, 0], "z": [1, 0, 0]}
        expected = [{"axis": "z", "point_mm": [25, 0, 0], "radius_mm": 2.7},
                    {"axis": "x", "point_mm": [0, 0, -43], "radius_mm": 2.7}]
        faces = [{"cylinder": {"origin": [110, 12, 175], "axis": [-1, 0, 0], "radius": 2.7}},
                 {"cylinder": {"origin": [57, 12, 195], "axis": [0, 0, 1], "radius": 2.7}}]
        self.assertEqual(len(verify_local_cylinder_axes(faces, pose, expected, 1e-4)), 2)
        faces[0]["cylinder"]["origin"][2] += 1
        with self.assertRaisesRegex(RuntimeError, "Expected local cylinder axis"):
            verify_local_cylinder_axes(faces, pose, expected, 1e-4)
