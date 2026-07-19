"""Run the multi-agent KQML/KIF communication model."""

from __future__ import annotations

import argparse
from pathlib import Path

from multi_agent_kqml_kif_communication import (
    create_warehouse_inventory_dialogue,
    write_dialogue_outputs,
)


def _parse_arguments() -> argparse.Namespace:
    """Parse the optional output-directory command-line argument."""
    default_output_directory = Path(__file__).resolve().parents[1] / "Output"
    argument_parser = argparse.ArgumentParser(
        description=(
            "Generate a KQML/KIF dialogue between Alice, the procurement agent, "
            "and Bob, the warehouse agent."
        )
    )
    argument_parser.add_argument(
        "--output-directory",
        type=Path,
        default=default_output_directory,
        help="Directory for the transcript and JSON record.",
    )
    return argument_parser.parse_args()


def main() -> None:
    """Execute the dialogue and write all output artefacts."""
    command_line_arguments = _parse_arguments()
    dialogue_messages = create_warehouse_inventory_dialogue()
    output_paths = write_dialogue_outputs(
        command_line_arguments.output_directory,
        dialogue_messages,
    )

    for dialogue_message in dialogue_messages:
        print(dialogue_message.to_kqml())
        print()

    print("Generated outputs:")
    for output_path in output_paths:
        print(f"- {output_path}")


if __name__ == "__main__":
    main()
