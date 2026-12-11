
import os
import shutil
import subprocess
import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

DATABASE = BASE_DIR / "data" / "packshift.rl"

RELATE = (
    os.getenv("RELATE_BIN")
    or shutil.which("relate")
    or str(Path.home() / ".local/bin/relate")
)


def run_query(
    query: str,
    params: dict | None = None
) -> list[dict]:

    command = [
        str(RELATE),
        "--database",
        str(DATABASE),
        "--read-only",
        "--mode",
        "jsonl"
    ]

    for key, value in (params or {}).items():

        command.extend([
            "--param",
            f"{key}={json.dumps(value)}"
        ])

    command.append(query)

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True,
        timeout=30
    )

    return [
        json.loads(line)
        for line in result.stdout.splitlines()
        if line.strip()
    ]


if __name__ == "__main__":

    rows = run_query(
        """
        MATCH (s:Supplier)
        RETURN s.id AS id, s.name AS name
        """
    )

    print(json.dumps(rows, indent=2))
