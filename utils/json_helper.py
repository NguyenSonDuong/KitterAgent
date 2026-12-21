import json
from pathlib import Path
from typing import Any, Dict


def read_json_file(file_path: Path) -> Dict[str, Any]:
    """
    Reads and parses a JSON file into a dictionary.

    Args:
        file_path: Path to the JSON file to read.

    Returns:
        A dictionary parsed from the JSON file content.
    """
    content = file_path.read_text(encoding="utf-8")
    return json.loads(content)


def write_json_file(file_path: Path, data: Dict[str, Any]) -> None:
    """
    Serializes a dictionary to formatted JSON and writes it to disk.

    Args:
        file_path: Target path for the JSON file.
        data: Dictionary payload to serialize.

    Returns:
        None.
    """
    file_path.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(data, indent=2, ensure_ascii=False)
    file_path.write_text(serialized, encoding="utf-8")
