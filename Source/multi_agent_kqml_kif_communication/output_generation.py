"""Write textual and structured artefacts for the agent dialogue."""

from __future__ import annotations

import json
from pathlib import Path

from .dialogue import KQMLMessage


def write_dialogue_outputs(
    output_directory: Path,
    dialogue_messages: tuple[KQMLMessage, ...],
) -> tuple[Path, Path]:
    """Write the plain-text transcript and structured JSON record."""
    output_directory.mkdir(parents=True, exist_ok=True)
    transcript_path = output_directory / "MultiAgentKQMLKIFDialogue.txt"
    json_path = output_directory / "MultiAgentKQMLKIFDialogue.json"
    _write_transcript(transcript_path, dialogue_messages)
    _write_json_record(json_path, dialogue_messages)
    return transcript_path, json_path


def _write_transcript(
    transcript_path: Path,
    dialogue_messages: tuple[KQMLMessage, ...],
) -> None:
    """Write a numbered plain-text transcript of the dialogue."""
    transcript_sections = [
        "WAREHOUSE INVENTORY AGENT DIALOGUE",
        "KQML envelope with KIF content",
        "",
    ]
    for message_number, dialogue_message in enumerate(dialogue_messages, start=1):
        transcript_sections.extend(
            [
                f"MESSAGE {message_number}: "
                f"{dialogue_message.sender} -> {dialogue_message.receiver}",
                dialogue_message.to_kqml(),
                "",
            ]
        )
    transcript_path.write_text("\n".join(transcript_sections), encoding="utf-8")


def _write_json_record(
    json_path: Path,
    dialogue_messages: tuple[KQMLMessage, ...],
) -> None:
    """Write the dialogue as a structured JSON record."""
    dialogue_record = {
        "exercise": "Creating Agent Dialogues",
        "domain": "multi-agent systems",
        "scenario": "warehouse inventory procurement",
        "content_language": "KIF",
        "message_language": "KQML",
        "messages": [
            dialogue_message.to_dictionary()
            for dialogue_message in dialogue_messages
        ],
    }
    json_path.write_text(
        json.dumps(dialogue_record, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
