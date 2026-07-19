"""Validate the warehouse inventory agent dialogue and generated artefacts."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path


SOURCE_DIRECTORY = Path(__file__).resolve().parents[1] / "Source"
sys.path.insert(0, str(SOURCE_DIRECTORY))

from multi_agent_kqml_kif_communication import (  # noqa: E402
    InventoryRecord,
    KIFExpression,
    KQMLMessage,
    WarehouseAgent,
    WarehouseInventory,
    create_warehouse_inventory_dialogue,
    validate_dialogue_sequence,
    write_dialogue_outputs,
)


class WarehouseInventoryDialogueTests(unittest.TestCase):
    """Verify successful dialogue behaviour and controlled failure responses."""

    def test_dialogue_contains_correlated_stock_and_hdmi_exchanges(self) -> None:
        """Confirm that Alice's two queries receive correlated tell responses."""
        dialogue_messages = create_warehouse_inventory_dialogue()
        validate_dialogue_sequence(dialogue_messages)

        self.assertEqual(4, len(dialogue_messages))
        self.assertEqual("24", dialogue_messages[1].content.arguments[1])
        self.assertEqual("3", dialogue_messages[3].content.arguments[1])
        self.assertEqual(
            dialogue_messages[0].reply_with,
            dialogue_messages[1].in_reply_to,
        )
        self.assertEqual(
            dialogue_messages[2].reply_with,
            dialogue_messages[3].in_reply_to,
        )

    def test_unknown_product_returns_a_correlated_error(self) -> None:
        """Confirm that Bob reports an unknown product without inventing stock."""
        warehouse_inventory = WarehouseInventory(
            inventory_records=(
                InventoryRecord("television-50-inch", 24, 3),
            )
        )
        bob_warehouse_agent = WarehouseAgent(warehouse_inventory)
        unknown_product_query = KQMLMessage(
            performative="ask-one",
            sender="Alice",
            receiver="Bob",
            reply_with="stock-query-unknown",
            content=KIFExpression(
                predicate="available-stock",
                arguments=("television-55-inch", "?quantity"),
            ),
        )

        error_response = bob_warehouse_agent.handle_query(unknown_product_query)

        self.assertEqual("error", error_response.performative)
        self.assertEqual("stock-query-unknown", error_response.in_reply_to)
        self.assertEqual("unknown-product", error_response.content.arguments[1])

    def test_output_generation_writes_transcript_and_json(self) -> None:
        """Confirm that one execution writes the transcript and JSON record."""
        dialogue_messages = create_warehouse_inventory_dialogue()
        with tempfile.TemporaryDirectory() as temporary_directory:
            output_paths = write_dialogue_outputs(
                Path(temporary_directory),
                dialogue_messages,
            )
            self.assertTrue(all(output_path.exists() for output_path in output_paths))
            json_record = json.loads(output_paths[1].read_text(encoding="utf-8"))
            self.assertEqual(4, len(json_record["messages"]))


if __name__ == "__main__":
    unittest.main()
