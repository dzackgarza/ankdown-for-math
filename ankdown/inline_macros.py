"""Define, inside each formula, the macros that the formula uses.

Anki hides a card until its own MathJax is ready, and its clients differ in when
they run template scripts. A card that carries its definitions needs no script,
no network access and no particular MathJax version.
"""

import html
import re
from collections.abc import Mapping

Macro = str | tuple[str, int] | tuple[str, int, str]

COMMAND = re.compile(r"\\([A-Za-z]+)")
# Code is matched first so that TeX quoted in it stays as written. In a formula,
# a backslash always takes the next character with it, so "\\)" does not close.
MATH = re.compile(
    r"<(?P<code>code|pre)\b.*?</(?P=code)>"
    r"|(?P<open>\\\()(?P<inline>(?:[^\\]|\\[^)])*)\\\)"
    r"|(?P<display>\\\[)(?P<block>(?:[^\\]|\\[^\]])*)\\\]",
    re.DOTALL,
)
# Commands of the stmaryrd package and of MathJax 4 that MathJax 3 lacks.
FALLBACKS: dict[str, Macro] = {
    "llbracket": r"\mathopen{[\mkern-4mu[}",
    "rrbracket": r"\mathclose{]\mkern-4mu]}",
    "lightning": r"\mathord{↯}",
    "mapsfrom": r"\mathrel{↤}",
    "vcentercolon": r"\mathrel{\vcenter{:}}",
}
# A sized delimiter must be a delimiter, which a macro cannot be.
SIZED_BRACKET = re.compile(
    r"(\\(?:left|right|middle|[bB]igg?[lrm]?))\s*\\(ll|rr)bracket(?![A-Za-z])"
)


def _portable(tex: str) -> str:
    def double(match: re.Match[str]) -> str:
        sized = match[1] + ("[" if match[2] == "ll" else "]")
        return sized + r"\mkern-4mu" + sized

    return SIZED_BRACKET.sub(double, tex)


def _definitions(tex: str, macros: Mapping[str, Macro]) -> str:
    """The definitions that `tex` needs, each after those it depends on."""
    seen: set[str] = set()
    ordered: list[str] = []

    def visit(name: str) -> None:
        if name in seen or name not in macros:
            return
        seen.add(name)
        macro = macros[name]
        body, *signature = (macro,) if isinstance(macro, str) else macro
        body = _portable(body)
        for used in COMMAND.findall(body):
            visit(used)
        arguments = "".join(f"[{part}]" for part in signature)
        ordered.append(rf"\newcommand{{\{name}}}{arguments}{{{body}}}")

    for name in COMMAND.findall(tex):
        visit(name)
    return "".join(ordered)


def inline_macros(field: str, macros: Mapping[str, Macro]) -> str:
    """Return a card's HTML with each formula made independent of the template."""
    available = FALLBACKS | dict(macros)

    def rewrite(match: re.Match[str]) -> str:
        if match["code"]:
            return match[0]
        start = match["open"] or match["display"]
        body = match["inline"] if match["open"] else match["block"]
        tex = _portable(html.unescape(body))
        definitions = _definitions(tex, available)
        if not definitions and tex == html.unescape(body):
            return match[0]
        prelude = html.escape(definitions, quote=False) + " " if definitions else ""
        return start + prelude + _portable(body) + (r"\)" if match["open"] else r"\]")

    return MATH.sub(rewrite, field)
