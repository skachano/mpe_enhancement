"""Fast, deterministic Paradox Clausewitz script parser for CK3 1.21.x files.

Supports:
- UTF-8 with or without BOM
- Line comments (# ...)
- Quoted strings with escaped quotes
- Operators: =, ==, !=, <=, >=, <, >, ?=
- Tagged blocks (e.g. `color = hsv { 0.1 0.2 0.3 }`, `sea_zones = RANGE { 1 10 }`)
- Duplicate keys (preserved in insertion order via Block.entries)
- Scripted variables (@var = value)
- Accurate 1-based line numbers for actionable syntax error reporting
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator, Union

OPERATORS = frozenset({"=", "==", "!=", "<=", ">=", "<", ">", "?="})


class ParadoxParseError(ValueError):
    """Raised when a Paradox script file has malformed syntax or unbalanced braces."""

    def __init__(self, message: str, line: int = 0, source: str = "<string>") -> None:
        self.line = line
        self.source = source
        super().__init__(f"{source}:{line}: {message}" if line else f"{source}: {message}")


@dataclass(frozen=True)
class Token:
    kind: str  # "IDENT", "STRING", "OP", "LBRACE", "RBRACE"
    value: str
    line: int


@dataclass
class Entry:
    """A single statement inside a Paradox block: either `key op value` or a bare value."""

    key: str | None
    op: str | None
    value: "Value"
    line: int


@dataclass
class Block:
    """A Paradox `{ ... }` block (or the implicit root block of a file)."""

    entries: list[Entry] = field(default_factory=list)
    tag: str | None = None
    line: int = 1

    def items(self) -> Iterator[tuple[str, "Value"]]:
        for entry in self.entries:
            if entry.key is not None:
                yield entry.key, entry.value

    def values(self) -> list["Value"]:
        """Return bare (keyless) values in order."""
        return [entry.value for entry in self.entries if entry.key is None]

    def get(self, key: str, default: "Value | None" = None) -> "Value | None":
        """Return the last value assigned to `key`, or `default`."""
        result = default
        for entry in self.entries:
            if entry.key == key:
                result = entry.value
        return result

    def get_all(self, key: str) -> list["Value"]:
        """Return all values assigned to `key` in order."""
        return [entry.value for entry in self.entries if entry.key == key]

    def has(self, key: str) -> bool:
        return any(entry.key == key for entry in self.entries)


Value = Union[str, Block]


def tokenize(text: str, source: str = "<string>") -> list[Token]:
    """Tokenize a Paradox script string into a flat list of Tokens."""
    if text.startswith("\ufeff"):
        text = text[1:]

    tokens: list[Token] = []
    n = len(text)
    i = 0
    line = 1

    while i < n:
        ch = text[i]

        if ch == "\n":
            line += 1
            i += 1
            continue
        if ch in " \t\r":
            i += 1
            continue
        if ch == "#":
            nl = text.find("\n", i)
            if nl == -1:
                break
            i = nl + 1
            line += 1
            continue
        if ch == "{":
            tokens.append(Token("LBRACE", "{", line))
            i += 1
            continue
        if ch == "}":
            tokens.append(Token("RBRACE", "}", line))
            i += 1
            continue
        if ch == '"':
            start_line = line
            i += 1
            buf: list[str] = []
            closed = False
            while i < n:
                c = text[i]
                if c == "\\" and i + 1 < n and text[i + 1] in ('"', "\\"):
                    buf.append(text[i + 1])
                    i += 2
                    continue
                if c == '"':
                    closed = True
                    i += 1
                    break
                if c == "\n":
                    line += 1
                buf.append(c)
                i += 1
            if not closed:
                raise ParadoxParseError("Unterminated string literal", start_line, source)
            tokens.append(Token("STRING", "".join(buf), start_line))
            continue

        # Two-char operators
        if i + 1 < n and text[i : i + 2] in OPERATORS:
            tokens.append(Token("OP", text[i : i + 2], line))
            i += 2
            continue
        # Single-char operators
        if ch in ("=", "<", ">"):
            tokens.append(Token("OP", ch, line))
            i += 1
            continue

        # Bare identifier / number / date / variable / color tag
        start = i
        while i < n and text[i] not in ' \t\r\n#{}="<>':
            if text[i] in ("!", "?") and i + 1 < n and text[i + 1] == "=":
                break
            i += 1
        word = text[start:i]
        if not word:
            raise ParadoxParseError(f"Unexpected character {ch!r}", line, source)
        tokens.append(Token("IDENT", word, line))

    return tokens


def parse_text(text: str, source: str = "<string>") -> Block:
    """Parse a Paradox script string into a root Block."""
    tokens = tokenize(text, source=source)
    n = len(tokens)
    pos = 0

    def parse_block(is_root: bool, open_line: int, tag: str | None = None) -> Block:
        nonlocal pos
        block = Block(tag=tag, line=open_line)
        while pos < n:
            tok = tokens[pos]
            if tok.kind == "RBRACE":
                if is_root:
                    raise ParadoxParseError("Unexpected closing brace '}'", tok.line, source)
                pos += 1
                return block

            if tok.kind == "LBRACE":
                pos += 1
                sub = parse_block(is_root=False, open_line=tok.line)
                block.entries.append(Entry(key=None, op=None, value=sub, line=tok.line))
                continue

            if tok.kind in ("IDENT", "STRING"):
                # Look ahead for an operator (`key = value`)
                if pos + 1 < n and tokens[pos + 1].kind == "OP":
                    key = tok.value
                    op = tokens[pos + 1].value
                    entry_line = tok.line
                    pos += 2
                    if pos >= n:
                        raise ParadoxParseError(
                            f"Expected value after '{key} {op}'", entry_line, source
                        )
                    val_tok = tokens[pos]
                    if val_tok.kind == "LBRACE":
                        pos += 1
                        val: Value = parse_block(is_root=False, open_line=val_tok.line)
                    elif (
                        val_tok.kind == "IDENT"
                        and pos + 1 < n
                        and tokens[pos + 1].kind == "LBRACE"
                    ):
                        # Tagged block, e.g., `hsv { ... }`, `RANGE { ... }`, `LIST { ... }`
                        tag_name = val_tok.value
                        brace_line = tokens[pos + 1].line
                        pos += 2
                        val = parse_block(is_root=False, open_line=brace_line, tag=tag_name)
                    elif val_tok.kind in ("IDENT", "STRING"):
                        val = val_tok.value
                        pos += 1
                    else:
                        raise ParadoxParseError(
                            f"Unexpected token {val_tok.value!r} after '{key} {op}'",
                            val_tok.line,
                            source,
                        )
                    block.entries.append(Entry(key=key, op=op, value=val, line=entry_line))
                else:
                    # Bare value inside a list block (e.g., `{ 120 80 40 }`)
                    block.entries.append(Entry(key=None, op=None, value=tok.value, line=tok.line))
                    pos += 1
                continue

            raise ParadoxParseError(f"Unexpected token {tok.value!r}", tok.line, source)

        if not is_root:
            raise ParadoxParseError("Unclosed '{' block", open_line, source)
        return block

    return parse_block(is_root=True, open_line=1)


def parse_file(path: Path | str) -> Block:
    """Read and parse a Paradox script file from disk."""
    p = Path(path)
    text = p.read_text(encoding="utf-8-sig", errors="replace")
    return parse_text(text, source=str(p))


def load_definition_csv(path: Path | str) -> dict[int, tuple[int, int, int, str]]:
    """Parse CK3 map_data/definition.csv -> {province_id: (r, g, b, name)}."""
    provinces: dict[int, tuple[int, int, int, str]] = {}
    with Path(path).open("r", encoding="utf-8-sig", errors="replace") as fh:
        for raw_line in fh:
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split(";")
            if len(parts) < 5:
                continue
            try:
                pid = int(parts[0])
                r, g, b = int(parts[1]), int(parts[2]), int(parts[3])
            except ValueError:
                continue
            if pid == 0:
                continue
            provinces[pid] = (r, g, b, parts[4].strip())
    return provinces


def load_non_landable_provinces(default_map_path: Path | str) -> set[int]:
    """Extract sea_zones, river_provinces, lakes, impassable_seas, impassable_mountains from default.map."""
    non_landable_keys = {
        "sea_zones",
        "river_provinces",
        "lakes",
        "impassable_seas",
        "impassable_mountains",
        "wasteland",
    }
    root = parse_file(default_map_path)
    excluded: set[int] = set()
    for key, val in root.items():
        if key not in non_landable_keys or not isinstance(val, Block):
            continue
        nums: list[int] = []
        for item in val.values():
            if isinstance(item, str):
                try:
                    nums.append(int(item))
                except ValueError:
                    pass
        if val.tag == "RANGE" and len(nums) >= 2:
            excluded.update(range(nums[0], nums[1] + 1))
        else:
            excluded.update(nums)
    return excluded
