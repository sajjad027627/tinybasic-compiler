# lexer.py
import re

# Token specification: order matters (longer patterns first)
TOKEN_SPEC = [
    ('NUMBER',   r"\d+(?:\.\d+)?"),
    ('ID',       r"[A-Za-z_][A-Za-z0-9_]*"),
    # Operators (>=, <=, ==, != must come before single-char ops)
    ('OP',       r"<=|>=|==|!=|[+\-*/<>]=?|="),
    ('NEWLINE',  r"\n"),
    ('SKIP',     r"[ \t]+"),
    ('LPAREN',   r"\("),
    ('RPAREN',   r"\)"),
    ('SEMICOL',  r";"),
    ('STRING',   r'"[^"\\]*(?:\\.[^"\\]*)*"'),
    ('MISMATCH', r"."),
]

TOKEN_RE = re.compile('|'.join('(?P<%s>%s)' % pair for pair in TOKEN_SPEC))

# Language keywords (uppercase)
KEYWORDS = {'LET', 'IF', 'THEN', 'ELSE', 'END', 'WHILE', 'DO', 'PRINT', 'INPUT', 'ENDWHILE'}

class Token:
    def __init__(self, type_, value, lineno, col):
        self.type = type_
        self.value = value
        self.lineno = lineno
        self.col = col

    def __repr__(self):
        return f"Token({self.type},{self.value!r},{self.lineno}:{self.col})"

def tokenize(code):
    """
    Yield Token objects from source code.
    NOTE: NEWLINE tokens are produced (parser may filter them).
    """
    lineno = 1
    line_start = 0
    for mo in TOKEN_RE.finditer(code):
        kind = mo.lastgroup
        value = mo.group()
        col = mo.start() - line_start + 1

        if kind == 'NUMBER':
            # Distinguish ints and floats
            if '.' in value:
                val = float(value)
            else:
                val = int(value)
            yield Token('NUMBER', val, lineno, col)

        elif kind == 'ID':
            uval = value.upper()
            if uval in KEYWORDS:
                yield Token(uval, uval, lineno, col)  # keyword token type same as value
            else:
                yield Token('ID', value, lineno, col)

        elif kind == 'OP':
            yield Token('OP', value, lineno, col)

        elif kind == 'STRING':
            # Strip surrounding quotes and decode common escapes
            raw = value[1:-1]
            try:
                s = bytes(raw, "utf-8").decode("unicode_escape")
            except Exception:
                s = raw
            yield Token('STRING', s, lineno, col)

        elif kind == 'NEWLINE':
            lineno += 1
            line_start = mo.end()
            yield Token('NEWLINE', '\n', lineno-1, col)

        elif kind == 'SKIP':
            continue

        elif kind == 'LPAREN':
            yield Token('LPAREN', '(', lineno, col)

        elif kind == 'RPAREN':
            yield Token('RPAREN', ')', lineno, col)

        elif kind == 'SEMICOL':
            yield Token('SEMICOL', ';', lineno, col)

        elif kind == 'MISMATCH':
            raise SyntaxError(f"Unexpected character {value!r} at {lineno}:{col}")
