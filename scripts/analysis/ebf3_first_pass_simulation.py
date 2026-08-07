#!/usr/bin/env python3
"""Build and optionally run the policy-aware EBF3 first-pass simulation."""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from collections import Counter, defaultdict, deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable


REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.analysis.simplan import SimPlan
from scripts.analysis.simplan_runner import execute_plan
from src.kb_core.kb_loader import KBLoader
from src.kb_core.unit_converter import UnitConverter
from src.paths import KB_ROOT, SIMULATIONS_ROOT


DEFAULT_TARGET = "ebf3_3d_printer"
DEFAULT_SIM_ID = "ebf3_first_pass_v0"
LOCAL_POLICIES = {"local_nominal", "sensitivity_flag"}
IMPORT_POLICIES = {"import_nominal", "import_until_gap_resolved"}
IMPORT_REASONS = {
    "complex_import",
    "process_chain_not_closed",
    "performance_not_verified",
}


def _as_dict(value: Any) -> dict[str, Any]:
    if value is None:
        return {}
    if isinstance(value, dict):
        return value
    if hasattr(value, "model_dump"):
        return value.model_dump()
    if hasattr(value, "dict"):
        return value.dict()
    return {}


def _quantity(entry: dict[str, Any]) -> float:
    value = entry.get("qty")
    if value is None:
        value = entry.get("quantity")
    return float(value or 0.0)


def _recipe_inputs(recipe: dict[str, Any]) -> list[dict[str, Any]]:
    inputs = list(recipe.get("inputs") or [])
    if inputs:
        return inputs
    merged: list[dict[str, Any]] = []
    for step in recipe.get("steps") or []:
        merged.extend(step.get("inputs") or [])
    return merged


def _recipe_outputs(recipe: dict[str, Any]) -> list[dict[str, Any]]:
    outputs = list(recipe.get("outputs") or [])
    if outputs:
        return outputs
    merged: list[dict[str, Any]] = []
    for step in recipe.get("steps") or []:
        merged.extend(step.get("outputs") or [])
    return merged


@dataclass
class RouteNode:
    item_id: str
    action: str
    unit: str
    recipe_id: str | None = None
    policy: str | None = None
    import_reason: str | None = None
    inputs: list[str] = field(default_factory=list)
    fallback_detail: dict[str, Any] | None = None


class EBF3PlanBuilder:
    def __init__(self, kb_root: Path, target_item_id: str, sim_id: str) -> None:
        self.kb_root = kb_root
        self.target_item_id = target_item_id
        self.sim_id = sim_id
        self.kb = KBLoader(kb_root, use_validated_models=False)
        self.kb.load_all()
        self.converter = UnitConverter(self.kb)
        self.nodes: dict[str, RouteNode] = {}
        self.errors: list[dict[str, Any]] = []
        self.warnings: list[dict[str, Any]] = []
        self.recipe_runs: dict[str, int] = {}
        self.item_demands: dict[str, dict[str, Any]] = {}
        self.terminal_rows: list[dict[str, Any]] = []
        self.support_rows: list[dict[str, Any]] = []
        self.recipe_subsystems: dict[str, set[str]] = defaultdict(set)

    def _item(self, item_id: str) -> dict[str, Any]:
        return _as_dict(self.kb.get_item(item_id))

    def _recipe(self, recipe_id: str) -> dict[str, Any]:
        return _as_dict(self.kb.get_recipe(recipe_id))

    def _canonical_unit(self, item_id: str, fallback: str = "unit") -> str:
        return str(self._item(item_id).get("unit") or fallback)

    def _mass_kg(self, item_id: str, qty: float, unit: str) -> float | None:
        try:
            converted = self.converter.convert(qty, unit, "kg", item_id)
        except Exception:
            converted = None
        return float(converted) if converted is not None else None

    def _review(self, item: dict[str, Any]) -> dict[str, Any]:
        review = item.get("ebf3_route_review")
        return review if isinstance(review, dict) else {}

    def _assembly_fallback(self, item_id: str, item: dict[str, Any]) -> RouteNode:
        if item_id.startswith("ebf3_"):
            self.errors.append(
                {
                    "type": "ebf3_assembly_without_recipe",
                    "item_id": item_id,
                    "reason": "BOM owner has children but no active assembly recipe",
                }
            )
        bom = self.kb.get_bom(item_id) or {}
        child_mass = 0.0
        child_rows: list[dict[str, Any]] = []
        for component in bom.get("components") or []:
            child_id = component.get("item_id") or component.get("id")
            if not child_id:
                continue
            qty = _quantity(component)
            unit = str(component.get("unit") or self._canonical_unit(child_id))
            mass = self._mass_kg(child_id, qty, unit)
            if mass is not None:
                child_mass += mass
            child_rows.append(
                {
                    "item_id": child_id,
                    "qty": qty,
                    "unit": unit,
                    "mass_kg": mass,
                }
            )
        parent_mass = self._mass_kg(item_id, 1.0, self._canonical_unit(item_id))
        detail = {
            "reason": "assembly_mass_not_closed",
            "parent_mass_kg": parent_mass,
            "child_bom_mass_kg": child_mass,
            "mass_gap_kg": (parent_mass - child_mass) if parent_mass is not None else None,
            "children": child_rows,
        }
        return RouteNode(
            item_id=item_id,
            action="assembly_fallback_import",
            unit=self._canonical_unit(item_id),
            import_reason="assembly_mass_not_closed",
            fallback_detail=detail,
        )

    def _select_node(self, item_id: str) -> RouteNode:
        item = self._item(item_id)
        if not item:
            return RouteNode(
                item_id=item_id,
                action="unresolved_import",
                unit="unit",
                import_reason="missing_item",
            )

        unit = str(item.get("unit") or "unit")
        review = self._review(item)
        policy = str(review.get("simulation_import_mass_policy") or "")
        import_reason = str(review.get("import_reason") or "")
        if policy == "import_nominal" and not import_reason:
            import_reason = "complex_import"

        if policy in IMPORT_POLICIES:
            if import_reason not in IMPORT_REASONS:
                self.errors.append(
                    {
                        "type": "invalid_import_reason",
                        "item_id": item_id,
                        "policy": policy,
                        "import_reason": import_reason,
                    }
                )
            return RouteNode(
                item_id=item_id,
                action="policy_import",
                unit=unit,
                policy=policy,
                import_reason=import_reason or "unclassified_import",
            )

        recipe_id = item.get("recipe") if isinstance(item.get("recipe"), str) else None
        if policy in LOCAL_POLICIES:
            if not recipe_id:
                self.errors.append(
                    {
                        "type": "local_policy_without_recipe",
                        "item_id": item_id,
                        "policy": policy,
                    }
                )
                return RouteNode(
                    item_id=item_id,
                    action="unresolved_import",
                    unit=unit,
                    policy=policy,
                    import_reason="local_policy_without_recipe",
                )
            recipe = self._recipe(recipe_id)
            if not recipe:
                self.errors.append(
                    {
                        "type": "missing_recipe",
                        "item_id": item_id,
                        "recipe_id": recipe_id,
                    }
                )
                return RouteNode(
                    item_id=item_id,
                    action="unresolved_import",
                    unit=unit,
                    policy=policy,
                    import_reason="missing_recipe",
                )
            input_ids = [
                str(entry.get("item_id"))
                for entry in _recipe_inputs(recipe)
                if entry.get("item_id") and _quantity(entry) > 0
            ]
            return RouteNode(
                item_id=item_id,
                action="local_recipe",
                unit=unit,
                recipe_id=recipe_id,
                policy=policy,
                inputs=input_ids,
            )

        if item.get("is_import") is True:
            return RouteNode(
                item_id=item_id,
                action="feedstock_import",
                unit=unit,
                policy=policy or None,
                import_reason="kb_import_item",
            )

        if recipe_id:
            recipe = self._recipe(recipe_id)
            if not recipe:
                self.errors.append(
                    {
                        "type": "missing_recipe",
                        "item_id": item_id,
                        "recipe_id": recipe_id,
                    }
                )
                return RouteNode(
                    item_id=item_id,
                    action="unresolved_import",
                    unit=unit,
                    policy=policy or None,
                    import_reason="missing_recipe",
                )
            input_ids = [
                str(entry.get("item_id"))
                for entry in _recipe_inputs(recipe)
                if entry.get("item_id") and _quantity(entry) > 0
            ]
            return RouteNode(
                item_id=item_id,
                action="local_recipe",
                unit=unit,
                recipe_id=recipe_id,
                policy=policy or None,
                inputs=input_ids,
            )

        bom = self.kb.get_bom(item_id)
        if bom and (bom.get("components") or []):
            return self._assembly_fallback(item_id, item)

        if item_id.startswith("ebf3_"):
            self.errors.append({"type": "ebf3_leaf_without_policy", "item_id": item_id})
            reason = "ebf3_leaf_without_policy"
        else:
            self.warnings.append({"type": "kb_item_without_recipe", "item_id": item_id})
            reason = "kb_item_without_recipe"
        return RouteNode(
            item_id=item_id,
            action="unresolved_import",
            unit=unit,
            import_reason=reason,
        )

    def _discover(self, item_id: str, stack: tuple[str, ...] = ()) -> None:
        if item_id in stack:
            self.errors.append(
                {"type": "recipe_cycle", "cycle": list(stack + (item_id,))}
            )
            return
        if item_id in self.nodes:
            return
        node = self._select_node(item_id)
        self.nodes[item_id] = node
        if node.action != "local_recipe":
            return
        for child_id in node.inputs:
            self._discover(child_id, stack + (item_id,))

    def _topological_order(self) -> list[str]:
        indegree = {item_id: 0 for item_id in self.nodes}
        edges: dict[str, set[str]] = {item_id: set() for item_id in self.nodes}
        for item_id, node in self.nodes.items():
            for child_id in node.inputs:
                if child_id not in self.nodes or child_id in edges[item_id]:
                    continue
                edges[item_id].add(child_id)
                indegree[child_id] += 1
        queue = deque(sorted(item_id for item_id, degree in indegree.items() if degree == 0))
        ordered: list[str] = []
        while queue:
            item_id = queue.popleft()
            ordered.append(item_id)
            for child_id in sorted(edges[item_id]):
                indegree[child_id] -= 1
                if indegree[child_id] == 0:
                    queue.append(child_id)
        if len(ordered) != len(self.nodes):
            remaining = sorted(set(self.nodes) - set(ordered))
            self.errors.append({"type": "topology_cycle", "items": remaining})
        return ordered

    def _add_demand(self, item_id: str, qty: float, unit: str) -> None:
        canonical = self._canonical_unit(item_id, unit)
        converted = qty
        if unit != canonical:
            try:
                value = self.converter.convert(qty, unit, canonical, item_id)
            except Exception:
                value = None
            if value is None:
                self.errors.append(
                    {
                        "type": "demand_unit_conversion_failed",
                        "item_id": item_id,
                        "qty": qty,
                        "unit": unit,
                        "target_unit": canonical,
                    }
                )
                return
            converted = float(value)
        slot = self.item_demands.setdefault(item_id, {"qty": 0.0, "unit": canonical})
        slot["qty"] += float(converted)

    def _recipe_runs_for(self, item_id: str, demand: dict[str, Any], recipe: dict[str, Any]) -> int:
        for output in _recipe_outputs(recipe):
            if output.get("item_id") != item_id:
                continue
            output_qty = _quantity(output)
            output_unit = str(output.get("unit") or demand["unit"])
            if output_qty <= 0:
                continue
            requested = float(demand["qty"])
            if demand["unit"] != output_unit:
                try:
                    converted = self.converter.convert(
                        requested, demand["unit"], output_unit, item_id
                    )
                except Exception:
                    converted = None
                if converted is None:
                    self.errors.append(
                        {
                            "type": "recipe_output_unit_conversion_failed",
                            "item_id": item_id,
                            "recipe_id": recipe.get("id"),
                        }
                    )
                    return 0
                requested = float(converted)
            return max(1, int(math.ceil((requested / output_qty) - 1e-12)))
        self.errors.append(
            {
                "type": "recipe_does_not_output_target",
                "item_id": item_id,
                "recipe_id": recipe.get("id"),
            }
        )
        return 0

    def _terminal_category(self, node: RouteNode) -> str:
        if node.action == "policy_import":
            return "ebf_component_import"
        if node.action == "assembly_fallback_import":
            return "ebf_assembly_fallback_import"
        return "feedstock_or_model_gap_import"

    def _propagate_demands(self, ordered: Iterable[str], plan: SimPlan) -> None:
        self._add_demand(
            self.target_item_id,
            1.0,
            self._canonical_unit(self.target_item_id),
        )
        for item_id in ordered:
            demand = self.item_demands.get(item_id)
            if not demand or demand["qty"] <= 0:
                continue
            node = self.nodes[item_id]
            if node.action != "local_recipe":
                mass = self._mass_kg(item_id, float(demand["qty"]), str(demand["unit"]))
                category = self._terminal_category(node)
                row = {
                    "item_id": item_id,
                    "qty": demand["qty"],
                    "unit": demand["unit"],
                    "mass_kg": mass,
                    "category": category,
                    "policy": node.policy,
                    "reason": node.import_reason,
                }
                if node.fallback_detail:
                    row["fallback_detail"] = node.fallback_detail
                self.terminal_rows.append(row)
                plan.add_import(
                    item_id,
                    float(demand["qty"]),
                    str(demand["unit"]),
                    reason=f"{category}:{node.import_reason}",
                )
                continue

            recipe = self._recipe(str(node.recipe_id))
            runs = self._recipe_runs_for(item_id, demand, recipe)
            if runs <= 0:
                continue
            self.recipe_runs[str(node.recipe_id)] = runs
            if item_id == self.target_item_id:
                plan.target_recipe_id = str(node.recipe_id)
                plan.build_machine = False
            else:
                plan.add_recipe(
                    str(node.recipe_id),
                    runs,
                    reason=f"policy_expand:{item_id}",
                )
            for entry in _recipe_inputs(recipe):
                child_id = entry.get("item_id")
                qty = _quantity(entry)
                if not child_id or qty <= 0:
                    continue
                self._add_demand(
                    str(child_id),
                    qty * runs,
                    str(entry.get("unit") or self._canonical_unit(str(child_id))),
                )

    def _collect_support_requirements(self, plan: SimPlan) -> None:
        requirements: dict[str, dict[str, Any]] = {}
        for recipe_id, runs in sorted(self.recipe_runs.items()):
            recipe = self._recipe(recipe_id)
            for step in recipe.get("steps") or []:
                process_id = step.get("process_id")
                process = _as_dict(self.kb.get_process(process_id)) if process_id else {}
                if not process:
                    self.errors.append(
                        {
                            "type": "missing_process",
                            "recipe_id": recipe_id,
                            "process_id": process_id,
                        }
                    )
                    continue
                for requirement in process.get("resource_requirements") or []:
                    resource_id = requirement.get("machine_id") or requirement.get("resource_type")
                    if not resource_id:
                        continue
                    qty = _quantity(requirement) or 1.0
                    source_unit = str(requirement.get("unit") or "count")
                    unit = self._canonical_unit(str(resource_id), source_unit)
                    if source_unit != unit:
                        if {source_unit, unit} <= {"count", "unit"}:
                            pass
                        else:
                            try:
                                converted = self.converter.convert(
                                    qty, source_unit, unit, str(resource_id)
                                )
                            except Exception:
                                converted = None
                            if converted is None:
                                self.warnings.append(
                                    {
                                        "type": "support_unit_conversion_failed",
                                        "item_id": resource_id,
                                        "unit": source_unit,
                                        "target_unit": unit,
                                    }
                                )
                                unit = source_unit
                            else:
                                qty = float(converted)
                    slot = requirements.setdefault(
                        str(resource_id),
                        {
                            "item_id": str(resource_id),
                            "qty": qty,
                            "unit": unit,
                            "process_ids": set(),
                            "recipe_ids": set(),
                        },
                    )
                    if slot["unit"] == unit:
                        slot["qty"] = max(float(slot["qty"]), qty)
                    else:
                        self.warnings.append(
                            {
                                "type": "support_unit_mismatch",
                                "item_id": resource_id,
                                "units": sorted({str(slot["unit"]), unit}),
                            }
                        )
                    slot["process_ids"].add(str(process_id))
                    slot["recipe_ids"].add(recipe_id)

        audit = self._load_machine_audit()
        for resource_id, slot in sorted(requirements.items()):
            item = self._item(resource_id)
            mass = self._mass_kg(resource_id, float(slot["qty"]), str(slot["unit"]))
            row = {
                "item_id": resource_id,
                "name": item.get("name"),
                "kind": item.get("kind"),
                "qty": slot["qty"],
                "unit": slot["unit"],
                "mass_kg": mass,
                "process_ids": sorted(slot["process_ids"]),
                "recipe_count": len(slot["recipe_ids"]),
                "audit_tags": audit.get(resource_id, {}).get("audit_tags", ""),
            }
            self.support_rows.append(row)
            plan.add_import(
                resource_id,
                float(slot["qty"]),
                str(slot["unit"]),
                reason="support_equipment",
            )

    def _load_machine_audit(self) -> dict[str, dict[str, str]]:
        path = REPO_ROOT / "out/machine_audit/machine_process_selection_audit.csv"
        if not path.exists():
            return {}
        with path.open(encoding="utf-8", newline="") as handle:
            return {
                str(row.get("id")): row
                for row in csv.DictReader(handle)
                if row.get("id")
            }

    def _assign_subsystems(self) -> None:
        root = self.nodes.get(self.target_item_id)
        if not root or root.action != "local_recipe":
            return

        def walk(item_id: str, subsystem: str, visited: set[tuple[str, str]]) -> None:
            key = (item_id, subsystem)
            if key in visited:
                return
            visited.add(key)
            node = self.nodes.get(item_id)
            if not node or node.action != "local_recipe" or not node.recipe_id:
                return
            self.recipe_subsystems[node.recipe_id].add(subsystem)
            for child_id in node.inputs:
                walk(child_id, subsystem, visited)

        visited: set[tuple[str, str]] = set()
        for subsystem in root.inputs:
            walk(subsystem, subsystem, visited)
        if root.recipe_id:
            self.recipe_subsystems[root.recipe_id].add("final_assembly")

    def _bom_leaf_accounting(self) -> dict[str, Any]:
        demands: dict[str, dict[str, Any]] = {}
        errors: list[dict[str, Any]] = []

        def add_leaf(item_id: str, qty: float, unit: str) -> None:
            canonical = self._canonical_unit(item_id, unit)
            converted = qty
            if unit != canonical:
                try:
                    value = self.converter.convert(qty, unit, canonical, item_id)
                except Exception:
                    value = None
                if value is None:
                    errors.append(
                        {
                            "type": "bom_unit_conversion_failed",
                            "item_id": item_id,
                            "unit": unit,
                            "target_unit": canonical,
                        }
                    )
                    return
                converted = float(value)
            slot = demands.setdefault(item_id, {"qty": 0.0, "unit": canonical})
            slot["qty"] += converted

        def walk(item_id: str, qty: float, unit: str, stack: tuple[str, ...]) -> None:
            if item_id in stack:
                errors.append({"type": "bom_cycle", "cycle": list(stack + (item_id,))})
                return
            bom = self.kb.get_bom(item_id)
            components = (bom or {}).get("components") or []
            if not components:
                add_leaf(item_id, qty, unit)
                return
            if unit not in {"unit", "count"}:
                errors.append(
                    {
                        "type": "bom_parent_non_discrete_unit",
                        "item_id": item_id,
                        "qty": qty,
                        "unit": unit,
                    }
                )
                return
            for component in components:
                child_id = component.get("item_id") or component.get("id")
                child_qty = _quantity(component)
                if not child_id or child_qty <= 0:
                    continue
                walk(
                    str(child_id),
                    qty * child_qty,
                    str(component.get("unit") or self._canonical_unit(str(child_id))),
                    stack + (item_id,),
                )

        walk(self.target_item_id, 1.0, self._canonical_unit(self.target_item_id), ())
        rows: list[dict[str, Any]] = []
        for item_id, demand in sorted(demands.items()):
            item = self._item(item_id)
            review = self._review(item)
            policy = str(review.get("simulation_import_mass_policy") or "")
            reason = str(review.get("import_reason") or "")
            if policy == "import_nominal" and not reason:
                reason = "complex_import"
            mass = self._mass_kg(item_id, float(demand["qty"]), str(demand["unit"]))
            rows.append(
                {
                    "item_id": item_id,
                    "qty": demand["qty"],
                    "unit": demand["unit"],
                    "mass_kg": mass,
                    "policy": policy or None,
                    "import_reason": reason or None,
                }
            )
        policy_counts = Counter(row["policy"] or "missing" for row in rows)
        reason_mass: dict[str, float] = defaultdict(float)
        for row in rows:
            if row["policy"] not in IMPORT_POLICIES or row["mass_kg"] is None:
                continue
            reason_mass[str(row["import_reason"] or "unclassified_import")] += float(row["mass_kg"])
        return {
            "leaf_count": len(rows),
            "leaf_mass_kg": sum(float(row["mass_kg"] or 0.0) for row in rows),
            "policy_counts": dict(sorted(policy_counts.items())),
            "policy_import_mass_kg": sum(reason_mass.values()),
            "policy_import_mass_by_reason_kg": dict(sorted(reason_mass.items())),
            "missing_policy_items": [row["item_id"] for row in rows if not row["policy"]],
            "errors": errors,
        }

    def _fallback_rows(self) -> list[dict[str, Any]]:
        rows: list[dict[str, Any]] = []
        for node in self.nodes.values():
            if node.action != "assembly_fallback_import" or not node.fallback_detail:
                continue
            shadowed = self._bom_subtree_policy_accounting(node.item_id)
            parent_mass = float(node.fallback_detail.get("parent_mass_kg") or 0.0)
            row = {
                "item_id": node.item_id,
                **node.fallback_detail,
                "shadowed_leaf_policy": shadowed,
                "import_uplift_kg": parent_mass - shadowed["policy_import_mass_kg"],
            }
            rows.append(row)
        return sorted(rows, key=lambda row: float(row.get("parent_mass_kg") or 0.0), reverse=True)

    def _bom_recipe_audit(self) -> dict[str, Any]:
        rows: list[dict[str, Any]] = []
        for item_id, item_model in sorted(self.kb.items.items()):
            item = _as_dict(item_model)
            bom = self.kb.get_bom(item_id)
            components = (bom or {}).get("components") or []
            if not item_id.startswith("ebf3_") or not components:
                continue

            bom_inputs = Counter(
                (
                    str(entry.get("item_id") or entry.get("id")),
                    _quantity(entry),
                    str(entry.get("unit") or "unit"),
                )
                for entry in components
                if entry.get("item_id") or entry.get("id")
            )
            recipe_id = item.get("recipe") if isinstance(item.get("recipe"), str) else None
            recipe = self._recipe(recipe_id) if recipe_id else {}
            recipe_inputs = Counter(
                (
                    str(entry.get("item_id")),
                    _quantity(entry),
                    str(entry.get("unit") or "unit"),
                )
                for entry in _recipe_inputs(recipe)
                if entry.get("item_id")
            )
            parent_mass = self._mass_kg(item_id, 1.0, self._canonical_unit(item_id))
            child_mass = 0.0
            for entry in components:
                child_id = entry.get("item_id") or entry.get("id")
                if not child_id:
                    continue
                mass = self._mass_kg(
                    str(child_id),
                    _quantity(entry),
                    str(entry.get("unit") or self._canonical_unit(str(child_id))),
                )
                child_mass += float(mass or 0.0)

            if not recipe_id:
                structure_status = "missing_recipe"
            elif bom_inputs != recipe_inputs:
                structure_status = "input_mismatch"
            else:
                structure_status = "closed"
            mass_delta = (parent_mass - child_mass) if parent_mass is not None else None
            if mass_delta is None or abs(mass_delta) <= 1e-3:
                mass_status = "closed"
            elif mass_delta > 0:
                mass_status = "parent_heavier_than_children"
            else:
                mass_status = "children_heavier_than_parent"
            rows.append(
                {
                    "item_id": item_id,
                    "recipe_id": recipe_id,
                    "structure_status": structure_status,
                    "mass_status": mass_status,
                    "parent_mass_kg": parent_mass,
                    "child_bom_mass_kg": child_mass,
                    "mass_delta_kg": mass_delta,
                    "missing_recipe_inputs": [
                        {"item_id": row[0], "qty": row[1], "unit": row[2]}
                        for row in sorted(bom_inputs - recipe_inputs)
                    ],
                    "extra_recipe_inputs": [
                        {"item_id": row[0], "qty": row[1], "unit": row[2]}
                        for row in sorted(recipe_inputs - bom_inputs)
                    ],
                }
            )

        structure_counts = Counter(row["structure_status"] for row in rows)
        mass_counts = Counter(row["mass_status"] for row in rows)
        issues = [
            row
            for row in rows
            if row["structure_status"] != "closed" or row["mass_status"] != "closed"
        ]
        return {
            "assembly_count": len(rows),
            "structure_counts": dict(sorted(structure_counts.items())),
            "mass_counts": dict(sorted(mass_counts.items())),
            "positive_mass_gap_kg": sum(
                float(row["mass_delta_kg"] or 0.0)
                for row in rows
                if float(row["mass_delta_kg"] or 0.0) > 0
            ),
            "negative_mass_gap_kg": sum(
                float(row["mass_delta_kg"] or 0.0)
                for row in rows
                if float(row["mass_delta_kg"] or 0.0) < 0
            ),
            "issues": issues,
        }

    def _bom_subtree_policy_accounting(self, owner_item_id: str) -> dict[str, Any]:
        rows: list[dict[str, Any]] = []

        def walk(item_id: str, qty: float, unit: str, stack: tuple[str, ...]) -> None:
            if item_id in stack:
                return
            bom = self.kb.get_bom(item_id)
            components = (bom or {}).get("components") or []
            if components:
                for component in components:
                    child_id = component.get("item_id") or component.get("id")
                    child_qty = _quantity(component)
                    if child_id and child_qty > 0:
                        walk(
                            str(child_id),
                            qty * child_qty,
                            str(component.get("unit") or self._canonical_unit(str(child_id))),
                            stack + (item_id,),
                        )
                return
            item = self._item(item_id)
            review = self._review(item)
            policy = str(review.get("simulation_import_mass_policy") or "")
            reason = str(review.get("import_reason") or "")
            if policy == "import_nominal" and not reason:
                reason = "complex_import"
            rows.append(
                {
                    "item_id": item_id,
                    "policy": policy or None,
                    "import_reason": reason or None,
                    "mass_kg": self._mass_kg(item_id, qty, unit),
                }
            )

        bom = self.kb.get_bom(owner_item_id) or {}
        for component in bom.get("components") or []:
            child_id = component.get("item_id") or component.get("id")
            child_qty = _quantity(component)
            if child_id and child_qty > 0:
                walk(
                    str(child_id),
                    child_qty,
                    str(component.get("unit") or self._canonical_unit(str(child_id))),
                    (owner_item_id,),
                )
        import_rows = [row for row in rows if row["policy"] in IMPORT_POLICIES]
        return {
            "leaf_count": len(rows),
            "policy_counts": dict(sorted(Counter(row["policy"] or "missing" for row in rows).items())),
            "leaf_mass_kg": sum(float(row["mass_kg"] or 0.0) for row in rows),
            "policy_import_mass_kg": sum(float(row["mass_kg"] or 0.0) for row in import_rows),
            "policy_import_items": [row["item_id"] for row in import_rows],
        }

    def _coproduct_demand_overlaps(self) -> list[dict[str, Any]]:
        primary_item_by_recipe = {
            str(node.recipe_id): item_id
            for item_id, node in self.nodes.items()
            if node.action == "local_recipe" and node.recipe_id
        }
        rows: list[dict[str, Any]] = []
        for recipe_id, runs in sorted(self.recipe_runs.items()):
            primary_item_id = primary_item_by_recipe.get(recipe_id)
            seen: set[str] = set()
            for output in _recipe_outputs(self._recipe(recipe_id)):
                output_id = str(output.get("item_id") or "")
                if (
                    not output_id
                    or output_id == primary_item_id
                    or output_id in seen
                    or output_id not in self.item_demands
                ):
                    continue
                seen.add(output_id)
                rows.append(
                    {
                        "recipe_id": recipe_id,
                        "primary_item_id": primary_item_id,
                        "coproduct_item_id": output_id,
                        "planned_runs": runs,
                        "coproduct_qty_per_run": _quantity(output),
                        "coproduct_unit": str(output.get("unit") or self._canonical_unit(output_id)),
                        "separately_planned_demand": self.item_demands[output_id],
                    }
                )
        return rows

    def build(self) -> tuple[SimPlan, dict[str, Any]]:
        self._discover(self.target_item_id)
        ordered = self._topological_order()
        plan = SimPlan(sim_id=self.sim_id, target_machine_id=self.target_item_id)
        plan.add_note("EBF3 first-pass plan compiled from canonical leaf route policy.")
        self._propagate_demands(ordered, plan)
        self._collect_support_requirements(plan)
        self._assign_subsystems()

        terminal_counts = Counter(row["category"] for row in self.terminal_rows)
        terminal_mass: dict[str, float] = defaultdict(float)
        reason_mass: dict[str, float] = defaultdict(float)
        for row in self.terminal_rows:
            if row["mass_kg"] is None:
                continue
            terminal_mass[row["category"]] += float(row["mass_kg"])
            if row["category"].startswith("ebf_"):
                reason_mass[str(row["reason"])] += float(row["mass_kg"])

        support_mass = sum(float(row["mass_kg"] or 0.0) for row in self.support_rows)
        bom_accounting = self._bom_leaf_accounting()
        feedstock_mass = terminal_mass["feedstock_or_model_gap_import"]
        ebf_import_mass = sum(reason_mass.values())
        fallback_rows = self._fallback_rows()
        coproduct_overlaps = self._coproduct_demand_overlaps()
        report = {
            "schema_version": 1,
            "status": "compiled_with_fallbacks" if fallback_rows else "compiled",
            "target_item_id": self.target_item_id,
            "sim_id": self.sim_id,
            "assumptions": {
                "leaf_policy_is_authoritative": True,
                "assembly_without_recipe": "hard_error_with_diagnostic_fallback_row",
                "support_equipment": "bootstrap_imported_and_reported_separately",
                "support_equipment_quantity": "maximum requirement for sequential recipe execution",
                "upstream_non_ebf_items": "follow_active_recipe_until_boundary_or_import",
                "coproduct_credit": "not applied across separately selected recipes",
            },
            "bom_leaf_accounting": bom_accounting,
            "bom_recipe_audit": self._bom_recipe_audit(),
            "compiled_route": {
                "graph_items": len(self.nodes),
                "recipes": len(plan.recipes) + (1 if plan.target_recipe_id else 0),
                "terminal_counts": dict(sorted(terminal_counts.items())),
                "terminal_mass_by_category_kg": dict(sorted(terminal_mass.items())),
                "ebf_import_mass_by_reason_kg": dict(sorted(reason_mass.items())),
                "ebf_import_mass_kg": ebf_import_mass,
                "support_equipment_count": len(self.support_rows),
                "support_equipment_mass_kg": support_mass,
                "coproduct_demand_overlap_count": len(coproduct_overlaps),
                "coproduct_demand_overlaps": coproduct_overlaps,
            },
            "earth_import_boundaries": {
                "ebf_components_kg": ebf_import_mass,
                "process_feedstocks_and_consumables_kg": feedstock_mass,
                "non_capital_cargo_kg": ebf_import_mass + feedstock_mass,
                "support_equipment_kg": support_mass,
                "initial_cargo_including_support_equipment_kg": (
                    ebf_import_mass + feedstock_mass + support_mass
                ),
            },
            "assembly_fallbacks": fallback_rows,
            "terminal_imports": sorted(
                self.terminal_rows,
                key=lambda row: float(row.get("mass_kg") or 0.0),
                reverse=True,
            ),
            "required_manufacturing_equipment": self.support_rows,
            "errors": self.errors,
            "warnings": self.warnings,
        }
        plan.metadata = {
            "plan_type": "ebf3_policy_first_pass",
            "assembly_fallback_count": len(report["assembly_fallbacks"]),
            "canonical_policy_import_mass_kg": bom_accounting["policy_import_mass_kg"],
            "compiled_ebf_import_mass_kg": report["compiled_route"]["ebf_import_mass_kg"],
        }
        return plan, report


def _simulation_summary(
    kb_root: Path,
    sim_root: Path,
    sim_id: str,
    recipe_subsystems: dict[str, set[str]],
    result: dict[str, Any],
) -> dict[str, Any]:
    sim_dir = sim_root / sim_id
    snapshot_path = sim_dir / "snapshot.json"
    events_path = sim_dir / "events.jsonl"
    snapshot = json.loads(snapshot_path.read_text(encoding="utf-8")) if snapshot_path.exists() else {}
    state = snapshot.get("state") if isinstance(snapshot.get("state"), dict) else snapshot
    kb = KBLoader(kb_root, use_validated_models=False)
    kb.load_all()
    process_energy: dict[str, float] = defaultdict(float)
    subsystem_energy: dict[str, float] = defaultdict(float)
    phase_energy: dict[str, float] = defaultdict(float)
    process_runs: Counter[str] = Counter()
    process_recipes: dict[str, set[str]] = defaultdict(set)
    if events_path.exists():
        with events_path.open(encoding="utf-8") as handle:
            for line in handle:
                try:
                    event = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if event.get("type") != "process_complete":
                    continue
                process_id = str(event.get("process_id") or "unknown")
                recipe_id = str(event.get("recipe_id") or "")
                energy = float(event.get("energy_kwh") or 0.0)
                process_energy[process_id] += energy
                process_runs[process_id] += 1
                if recipe_id:
                    process_recipes[process_id].add(recipe_id)
                subsystems = recipe_subsystems.get(recipe_id) or set()
                subsystem = next(iter(subsystems)) if len(subsystems) == 1 else "shared_upstream"
                subsystem_energy[subsystem] += energy
                phase = "ebf_manufacturing" if recipe_id.startswith("recipe_ebf3_") else "upstream_materials"
                phase_energy[phase] += energy
    energy_gaps: list[dict[str, Any]] = []
    for process_id, runs in sorted(process_runs.items()):
        if process_energy[process_id] > 0:
            continue
        process = _as_dict(kb.get_process(process_id))
        model = process.get("energy_model") if isinstance(process.get("energy_model"), dict) else {}
        value = model.get("value")
        if not model:
            reason = "missing_energy_model"
        elif value in (None, 0, 0.0):
            reason = "zero_or_placeholder_energy_model"
        else:
            reason = "energy_model_not_resolved_for_recipe_override"
        energy_gaps.append(
            {
                "process_id": process_id,
                "name": process.get("name"),
                "runs": runs,
                "reason": reason,
                "energy_model": model or None,
                "recipe_ids": sorted(process_recipes[process_id]),
            }
        )
    return {
        "success": bool(result.get("success")),
        "runner_result": result,
        "time_hours": float(state.get("current_time_hours") or 0.0),
        "total_energy_kwh": float(state.get("total_energy_kwh") or 0.0),
        "energy_accounting_status": (
            "incomplete_not_bounded" if energy_gaps else "complete_for_selected_route"
        ),
        "energy_gaps": energy_gaps,
        "target_provenance": result.get("isru") or {},
        "energy_by_phase_kwh": dict(sorted(phase_energy.items())),
        "energy_by_subsystem_kwh": dict(
            sorted(subsystem_energy.items(), key=lambda pair: pair[1], reverse=True)
        ),
        "energy_by_process": [
            {
                "process_id": process_id,
                "runs": process_runs[process_id],
                "energy_kwh": energy,
            }
            for process_id, energy in sorted(
                process_energy.items(), key=lambda pair: pair[1], reverse=True
            )
        ],
        "snapshot_path": str(snapshot_path.relative_to(REPO_ROOT)),
        "events_path": str(events_path.relative_to(REPO_ROOT)),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", default=DEFAULT_TARGET, help="Target EBF machine item id")
    parser.add_argument("--sim-id", default=DEFAULT_SIM_ID, help="Simulation id")
    parser.add_argument("--kb-root", type=Path, default=KB_ROOT)
    parser.add_argument("--sim-root", type=Path, default=SIMULATIONS_ROOT)
    parser.add_argument("--out-dir", type=Path, default=REPO_ROOT / "out/ebf3_first_pass")
    parser.add_argument(
        "--simviewer-out",
        type=Path,
        default=REPO_ROOT / "apps/simviewer/public/data/ebf3_first_pass_simulation.json",
        help="SimViewer copy of the report JSON",
    )
    parser.add_argument("--run", action="store_true", help="Execute the generated SimPlan")
    parser.add_argument("--trace", action="store_true", help="Trace simulation execution")
    parser.add_argument(
        "--engine",
        choices=("sim", "sim2"),
        default="sim2",
        help="Simulation engine used with --run (default: sim2)",
    )
    args = parser.parse_args()

    builder = EBF3PlanBuilder(args.kb_root, args.target, args.sim_id)
    plan, report = builder.build()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    plan_path = args.out_dir / "plan.json"
    report_path = args.out_dir / "report.json"
    plan.save(plan_path)

    if args.run and not report["errors"]:
        result = execute_plan(
            plan,
            args.kb_root,
            args.sim_root,
            reset=True,
            trace=args.trace,
            engine_mode=args.engine,
            strategy="sequential",
        )
        report["simulation"] = _simulation_summary(
            args.kb_root,
            args.sim_root,
            args.sim_id,
            builder.recipe_subsystems,
            result,
        )
        if not result.get("success"):
            report["status"] = "simulation_failed"
        elif (
            report["simulation"]["energy_gaps"]
            or report["assembly_fallbacks"]
            or report["compiled_route"]["coproduct_demand_overlaps"]
        ):
            report["status"] = "simulation_complete_with_model_gaps"
        else:
            report["status"] = "simulation_complete"
    elif args.run:
        report["status"] = "compile_failed"
        report["simulation"] = {
            "success": False,
            "error": "compile_errors",
            "detail": "Simulation was not started because the selected route has compile errors.",
        }

    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    args.simviewer_out.parent.mkdir(parents=True, exist_ok=True)
    args.simviewer_out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Plan: {plan_path.relative_to(REPO_ROOT)}")
    print(f"Report: {report_path.relative_to(REPO_ROOT)}")
    print(
        "EBF import mass: "
        f"{report['compiled_route']['ebf_import_mass_kg']:.3f} kg "
        f"(canonical leaf-policy estimate "
        f"{report['bom_leaf_accounting']['policy_import_mass_kg']:.3f} kg)"
    )
    print(
        f"Assembly fallbacks: {len(report['assembly_fallbacks'])}; "
        f"support equipment: {len(report['required_manufacturing_equipment'])}"
    )
    if report["errors"]:
        print(f"Compile errors: {len(report['errors'])}", file=sys.stderr)
        return 1
    if args.run and not report.get("simulation", {}).get("success"):
        print("Simulation failed; see report.json", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
