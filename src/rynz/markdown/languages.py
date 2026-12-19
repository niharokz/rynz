"""Token rules for the class-free highlighter. Each language is ordered regex rules plus word lists.

Token kinds: comment, string, number, keyword, builtin, function, plain.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Lang:
    rules: tuple[tuple[str, str], ...]                 # (kind, regex) tried in order
    keywords: frozenset[str] = frozenset()
    builtins: frozenset[str] = frozenset()
    constants: frozenset[str] = frozenset()
    definers: frozenset[str] = frozenset()             # keywords after which a name is a function/type
    ignore_case: bool = False
    pattern: re.Pattern[str] = field(init=False, compare=False, repr=False)

    def __post_init__(self) -> None:
        parts = [f"(?P<{kind}_{i}>{regex})" for i, (kind, regex) in enumerate(self.rules)]
        parts.append(r"(?P<word>[A-Za-z_]\w*)")
        flags = re.M | (re.I if self.ignore_case else 0)
        object.__setattr__(self, "pattern", re.compile("|".join(parts), flags))


def words(text: str) -> frozenset[str]:
    return frozenset(text.split())


DQ = r'"(?:\\.|[^"\\\n])*"'
SQ = r"'(?:\\.|[^'\\\n])*'"
NUM = r"\b(?:0[xX][0-9a-fA-F_]+|0[bB][01_]+|\d[\d_]*(?:\.\d[\d_]*)?(?:[eE][+-]?\d+)?)\b"

PYTHON = Lang(
    rules=(
        ("comment", r"#[^\n]*"),
        ("string", r'(?i:[rbuf]{0,2})(?:"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\')'),
        ("string", r"(?i:[rbuf]{0,2})(?:" + DQ + "|" + SQ + ")"),
        ("function", r"@[\w.]+"),
        ("number", NUM),
    ),
    keywords=words("and as assert async await break class continue def del elif else except finally for from "
                   "global if import in is lambda nonlocal not or pass raise return try while with yield match "
                   "case"),
    builtins=words("print len range open str int float bool list dict set tuple type isinstance super self cls "
                   "enumerate zip map filter sorted min max sum any all repr object Exception ValueError "
                   "KeyError TypeError OSError Path"),
    constants=words("True False None"),
    definers=words("def class"),
)

BASH = Lang(
    rules=(
        ("comment", r"(?:^|(?<=\s))#[^\n]*"),
        ("string", DQ),
        ("string", r"'[^']*'"),
        ("number", r"\$\{[^}\n]*\}|\$\(|\$[\w@#?$!*-]+"),
        ("number", r"(?<![\w.-])\d+(?![\w.])"),
        ("builtin", r"(?<=\s)--?[\w-]+"),
    ),
    keywords=words("if then else elif fi for while until do done case esac in function return export local "
                   "select break continue readonly declare unset source alias"),
    builtins=words("echo cd ls cat grep sed awk sudo printf read test mkdir rm cp mv chmod chown find git ssh "
                   "scp curl wget tar systemctl docker pip python python3 apt pacman exit set eval exec"),
    constants=words("true false"),
)

YAML = Lang(
    rules=(
        ("comment", r"(?:^|(?<=\s))#[^\n]*"),
        ("keyword", r"(?<!\S)[\w.$/-]+(?=[ \t]*:(?:\s|$))"),
        ("keyword", r"^---$|^\.\.\.$"),
        ("string", DQ),
        ("string", SQ),
        ("builtin", r"[&*][\w-]+|![\w!/.-]+"),
        ("number", r"(?<![\w.-])-?\d+(?:\.\d+)?(?![\w.:-])"),
    ),
    constants=words("true false null yes no on off ~"),
)

JSON = Lang(
    rules=(
        ("keyword", DQ + r"(?=\s*:)"),
        ("string", DQ),
        ("number", r"-?\b\d+(?:\.\d+)?(?:[eE][+-]?\d+)?\b"),
    ),
    constants=words("true false null"),
)

HTML = Lang(
    rules=(
        ("comment", r"<!--[\s\S]*?-->"),
        ("keyword", r"<!DOCTYPE[^>]*>"),
        ("keyword", r"</?[A-Za-z][\w:-]*|/?>"),
        ("builtin", r"(?<=\s)[\w:@.-]+(?=\s*=)"),
        ("string", DQ),
        ("string", SQ),
        ("number", r"&[#\w]+;"),
    ),
)

CSS = Lang(
    rules=(
        ("comment", r"/\*[\s\S]*?\*/"),
        ("string", DQ),
        ("string", SQ),
        ("keyword", r"@[\w-]+"),
        ("builtin", r"--[\w-]+|[\w-]+(?=\s*:[^:{;]*[;}\n])"),
        ("number", r"#[0-9a-fA-F]{3,8}\b|-?\b\d*\.?\d+(?:%|[a-zA-Z]+)?\b"),
        ("function", r"[\w-]+(?=\()"),
    ),
    keywords=words("!important"),
)

GO = Lang(
    rules=(
        ("comment", r"//[^\n]*|/\*[\s\S]*?\*/"),
        ("string", DQ),
        ("string", r"`[^`]*`"),
        ("string", r"'(?:\\.|[^'\\])'"),
        ("number", NUM),
    ),
    keywords=words("break case chan const continue default defer else fallthrough for func go goto if import "
                   "interface map package range return select struct switch type var"),
    builtins=words("append cap close complex copy delete imag len make new panic print println real recover any "
                   "bool byte comparable complex64 complex128 error float32 float64 int int8 int16 int32 int64 "
                   "rune string uint uint8 uint16 uint32 uint64 uintptr min max clear"),
    constants=words("true false nil iota"),
    definers=words("func type"),
)

SQL = Lang(
    rules=(
        ("comment", r"--[^\n]*|/\*[\s\S]*?\*/"),
        ("string", r"'(?:''|[^'])*'"),
        ("number", NUM),
    ),
    keywords=words("select from where and or not insert into values update set delete create table view index "
                   "drop alter add column primary key foreign references join left right inner outer full on as "
                   "group by order having limit offset distinct union all case when then else end is null like "
                   "in between exists begin commit rollback declare procedure function return returns trigger "
                   "with asc desc default constraint unique check grant revoke truncate merge using"),
    builtins=words("count sum avg min max coalesce nvl substr upper lower trim length cast convert to_date "
                   "to_char sysdate now date varchar varchar2 char int integer number decimal numeric text "
                   "boolean timestamp"),
    ignore_case=True,
)

LANGS: dict[str, Lang] = {
    "python": PYTHON, "py": PYTHON,
    "bash": BASH, "sh": BASH, "shell": BASH, "zsh": BASH, "console": BASH, "shell-session": BASH,
    "yaml": YAML, "yml": YAML,
    "json": JSON, "jsonc": JSON,
    "html": HTML, "xml": HTML, "svg": HTML, "jinja": HTML, "rss": HTML,
    "css": CSS,
    "go": GO, "golang": GO,
    "sql": SQL, "plsql": SQL,
}
