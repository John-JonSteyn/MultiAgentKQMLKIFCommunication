"""Implement multi-agent communication using KQML and KIF."""

from .dialogue import (
    InventoryRecord,
    KIFExpression,
    KQMLMessage,
    ProcurementAgent,
    WarehouseAgent,
    WarehouseInventory,
    create_warehouse_inventory_dialogue,
    validate_dialogue_sequence,
)
from .output_generation import write_dialogue_outputs

__all__ = [
    "InventoryRecord",
    "KIFExpression",
    "KQMLMessage",
    "ProcurementAgent",
    "WarehouseAgent",
    "WarehouseInventory",
    "create_warehouse_inventory_dialogue",
    "validate_dialogue_sequence",
    "write_dialogue_outputs",
]
