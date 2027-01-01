import sys
import os
import asyncio

# Ensure we can import the module
_here = os.path.abspath(os.path.dirname(__file__))
_project_root = os.path.abspath(os.path.join(_here, os.pardir))
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

# Add ComfyUI root to path to find 'comfy' and 'comfy_api' packages
_comfy_root = os.path.abspath(os.path.join(_here, "../../.."))
if _comfy_root not in sys.path:
    sys.path.insert(0, _comfy_root)

from more_math.nodes import MoreMathExtension


def _schemas():
    node_list = MoreMathExtension().get_node_list()
    if asyncio.iscoroutine(node_list):
        node_list = asyncio.run(node_list)
    return [cls.define_schema() for cls in node_list]


def test_node_ids_are_unique():
    ids = [s.node_id for s in _schemas()]
    assert ids
    assert len(ids) == len(set(ids)), f"duplicated node ids: {ids}"


def test_every_node_has_a_description():
    # io.Schema defaults description to "", which shows up as an empty tooltip
    missing = [s.node_id for s in _schemas() if not (s.description or "").strip()]
    assert missing == []


def test_every_node_is_categorized_under_more_math():
    # io.Schema defaults category to "sd", which hides the node in the SD menu
    misplaced = [s.node_id for s in _schemas() if not (s.category or "").startswith("More math")]
    assert misplaced == []
