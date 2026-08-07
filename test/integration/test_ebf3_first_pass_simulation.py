from pathlib import Path
from types import SimpleNamespace

import pytest

from scripts.analysis.ebf3_first_pass_simulation import EBF3PlanBuilder
from src.paths import KB_ROOT


REPO_ROOT = Path(__file__).resolve().parents[2]


def test_ebf3_assembly_without_recipe_is_a_hard_error() -> None:
    builder = object.__new__(EBF3PlanBuilder)
    builder.errors = []
    builder.kb = SimpleNamespace(get_bom=lambda _item_id: {"components": []})
    builder._canonical_unit = lambda _item_id: "unit"
    builder._mass_kg = lambda _item_id, _qty, _unit: 1.0

    node = builder._assembly_fallback("ebf3_unroutable_assembly", {})

    assert node.action == "assembly_fallback_import"
    assert builder.errors == [
        {
            "type": "ebf3_assembly_without_recipe",
            "item_id": "ebf3_unroutable_assembly",
            "reason": "BOM owner has children but no active assembly recipe",
        }
    ]


def test_current_ebf3_plan_has_closed_assembly_routes_and_mass() -> None:
    builder = EBF3PlanBuilder(KB_ROOT, "ebf3_3d_printer", "test_ebf3_plan")
    _plan, report = builder.build()

    assert report["assembly_fallbacks"] == []
    assert not [
        error
        for error in report["errors"]
        if error.get("type") == "ebf3_assembly_without_recipe"
    ]
    assert report["bom_recipe_audit"]["structure_counts"].get("missing_recipe", 0) == 0
    assert report["bom_recipe_audit"]["mass_counts"].get("parent_heavier_than_children", 0) == 0
    assert report["bom_recipe_audit"]["mass_counts"].get("children_heavier_than_parent", 0) == 0
    assert report["bom_leaf_accounting"]["leaf_mass_kg"] == pytest.approx(394.74)
