import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from uuid import uuid4
import zipfile

from ankdown.cli import DeckInput, fetch_macros, fetch_stmaryrd


def test_card_ids_preserve_package_identity(tmp_path: Path) -> None:
    """Authored IDs survive export while package identity remains content-based."""
    assets = tmp_path / "renderer.json"
    assets.write_text(
        json.dumps({"macros": json.loads(fetch_macros()), "stmaryrd": fetch_stmaryrd()})
    )
    fronts = []
    backs = []
    guids = []
    for index, card_id in enumerate((None, uuid4().hex, uuid4().hex)):
        attribute = f'{{.front card-id="{card_id}"}}' if card_id else "{.front}"
        source = (
            f"---\ntitle: Identity test\n---\n\n-   ::: {attribute}\n"
            "    The question.\n"
            "    :::\n\n"
            "    - The answer.\n"
            "    - tags: identity\n"
        )
        rendered = subprocess.run(
            ["pandoc", "--from", "markdown", "--lua-filter", "ankdown/ankdown.lua", "-t", "plain"],
            input=source,
            text=True,
            capture_output=True,
            check=True,
        ).stdout
        card = json.loads(rendered)["cards"][0]
        assert card.get("id") == card_id
        parsed = DeckInput.model_validate_json(rendered)
        assert parsed.cards[0].model_dump().get("id") == card_id
        fronts.append(card["front"])
        backs.append(card["back"])
        assert card["tags"] == ["identity"]
        assert "card-id" not in card["front"]
        output = tmp_path / f"{index}.apkg"
        subprocess.run(
            [
                sys.executable,
                "ankdown/cli.py",
                "compile",
                "--output",
                str(output),
                "--renderer-assets",
                str(assets),
            ],
            input=rendered,
            text=True,
            capture_output=True,
            check=True,
        )
        database = tmp_path / str(index)
        with zipfile.ZipFile(output) as archive:
            archive.extract("collection.anki2", database)
        connection = sqlite3.connect(database / "collection.anki2")
        try:
            rows = connection.execute("SELECT guid, flds, tags FROM notes").fetchall()
        finally:
            connection.close()
        expected_guid = str(
            int(hashlib.md5((card["front"] + card["back"]).encode()).hexdigest(), 16)
            % (1 << 31)
        )
        assert rows == [(expected_guid, "\x1f".join([card["front"], card["back"], expected_guid]), " identity ")]
        guids.append(rows[0][0])
    assert fronts[0] == fronts[1] == fronts[2]
    assert backs[0] == backs[1] == backs[2]
    assert guids[0] == guids[1] == guids[2]
