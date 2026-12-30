import hashlib
import json
import sqlite3
import subprocess
import sys
import zipfile
from pathlib import Path

from ankdown.inline_macros import inline_macros

MACROS = {
    "ZZ": "{\\mathbf{Z}}",
    "abs": ["{\\left\\lvert #1 \\right\\rvert}", 1],
    "units": "{\\ZZ^\\times}",
    "opt": ["#1+#2", 2, "x"],
    "fps": ["{\\left\\llbracket #1 \\right\\rrbracket}", 1],
}


def test_only_used_macros_are_defined_in_dependency_order() -> None:
    assert inline_macros(r"<p>\(\units\) and \(x\)</p>", MACROS) == (
        r"<p>\(\newcommand{\ZZ}{{\mathbf{Z}}}\newcommand{\units}{{\ZZ^\times}} \units\)"
        r" and \(x\)</p>"
    )


def test_arguments_and_defaults_are_declared() -> None:
    assert r"\newcommand{\abs}[1]{" in inline_macros(r"\[\abs{G}\]", MACROS)
    assert r"\newcommand{\opt}[2][x]{#1+#2}" in inline_macros(r"\(\opt{y}\)", MACROS)


def test_text_code_and_longer_command_names_are_unchanged() -> None:
    for field in (r"\ZZ outside", r"<code>\(\ZZ\)</code>", r"\(\ZZZ\)", r"\(a &lt; b\)"):
        assert inline_macros(field, MACROS) == field


def test_a_row_break_before_a_bracket_does_not_end_the_formula() -> None:
    result = inline_macros(r"\[a \\[2pt] b \\] \ZZ\]", MACROS)
    assert result == r"\[\newcommand{\ZZ}{{\mathbf{Z}}} a \\[2pt] b \\] \ZZ\]"


def test_definitions_are_escaped_as_html() -> None:
    assert inline_macros(r"\(\lt\)", {"lt": "a<b&c"}) == (
        r"\(\newcommand{\lt}{a&lt;b&amp;c} \lt\)"
    )


def test_double_brackets_need_no_stmaryrd_package() -> None:
    result = inline_macros(r"\(\fps{t} \bigl\llbracket x \bigr\rrbracket\)", MACROS)
    assert "llbracket" not in result and "rrbracket" not in result
    assert r"\left[\mkern-4mu\left[ #1 \right]\mkern-4mu\right]" in result


def compile_note(tmp_path: Path, card: dict[str, str]) -> tuple[str, list[str], str]:
    assets = tmp_path / "renderer.json"
    assets.write_text(json.dumps({"macros": MACROS, "stmaryrd": "// package"}))
    output = tmp_path / "deck.apkg"
    subprocess.run(
        [
            sys.executable,
            "-m",
            "ankdown.cli",
            "compile",
            "--output",
            str(output),
            "--renderer-assets",
            str(assets),
        ],
        input=json.dumps({"meta": {}, "cards": [card]}),
        text=True,
        check=True,
    )
    with zipfile.ZipFile(output) as archive:
        archive.extract("collection.anki2", tmp_path)
    connection = sqlite3.connect(tmp_path / "collection.anki2")
    try:
        [(guid, fields)] = connection.execute("SELECT guid, flds FROM notes")
        [(models,)] = connection.execute("SELECT models FROM col")
    finally:
        connection.close()
    return guid, fields.split("\x1f"), models


def test_package_needs_no_template_script(tmp_path: Path) -> None:
    card = {"front": "Q", "back": r"\(\ZZ\)"}
    guid, fields, models = compile_note(tmp_path, card)
    assert "<script" not in models
    assert fields[1] == r"\(\newcommand{\ZZ}{{\mathbf{Z}}} \ZZ\)"
    content = hashlib.md5((card["front"] + card["back"]).encode()).hexdigest()
    assert guid == fields[2] == str(int(content, 16) % (1 << 31))


def test_a_supplied_guid_survives_an_edit(tmp_path: Path) -> None:
    for back in ("A", "A, edited"):
        card = {"front": "Q", "back": back, "guid": "923198731"}
        guid, fields, _ = compile_note(tmp_path, card)
        assert guid == fields[2] == "923198731"
