import json
from pathlib import Path


def ensure_output_dir(output_dir: str = "output") -> Path:
    path = Path(output_dir)
    path.mkdir(parents=True, exist_ok=True)
    return path


def write_json_output(data: dict, filename: str, output_dir: str = "output") -> Path:
    output_path = ensure_output_dir(output_dir) / filename

    with output_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    return output_path


def write_text_output(text: str, filename: str, output_dir: str = "output") -> Path:
    output_path = ensure_output_dir(output_dir) / filename

    with output_path.open("w", encoding="utf-8") as f:
        f.write(text)

    return output_path