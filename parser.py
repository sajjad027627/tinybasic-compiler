# parser.py
from lexer import tokenize, Token

# --- AST node classes ---
class ASTNode: pass

class Number(ASTNode):
    def __init__(self, value): self.value = value
    def __repr__(self): return f"Number({self.value!r})"

class String(ASTNode):
    def __init__(self, value): self.value = value
    def __repr__(self): return f"String({self.value!r})"

class Var(ASTNode):
    def __init__(self, name): self.name = name
    def __repr__(self): return f"Var({self.name})"

class BinOp(ASTNode):
    def __init__(self, left, op, right):
        self.left = left; self.op = op; self.right = right
    def __repr__(self): return f"BinOp({self.left!r} {self.op} {self.right!r})"

class Assignment(ASTNode):
    def __init__(self, name, expr): self.name = name; self.expr = expr
    def __repr__(self): return f"Assignment({self.name} = {self.expr!r})"

class Print(ASTNode):
    def __init__(self, expr): self.expr = expr
    def __repr__(self): return f"Print({self.expr!r})"

class Input(ASTNode):
    def __init__(self, name): self.name = name
    def __repr__(self): return f"Input({self.name})"

class If(ASTNode):
    def __init__(self, cond, then_block, else_block=None):
        self.cond = cond; self.then_block = then_block; self.else_block = else_block
    def __repr__(self): return f"If({self.cond!r}, then={self.then_block!r}, else={self.else_block!r})"

class While(ASTNode):
    def __init__(self, cond, block):
        self.cond = cond; self.block = block
    def __repr__(self): return f"While({self.cond!r}, {self.block!r})"

class Block(ASTNode):
    def __init__(self, stmts):
        self.stmts = stmts
    def __repr__(self): return f"Block({self.stmts!r})"


# --- Parser implementation ---
class Parser:
    def __init__(self, tokens):
        # Remove NEWLINE tokens for simplicity (we treat statements by keywords/structure)
        self.tokens = [t for t in tokens if t.type != 'NEWLINE']
        self.pos = 0

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return Token('EOF', '', -1, -1)

    def advance(self):
        tok = self.peek()
        self.pos += 1
        return tok

    def parse(self):
        stmts = []
        while self.peek().type != 'EOF':
            stmts.append(self.statement())
        return Block(stmts)

    def statement(self):
        tok = self.peek()
        if tok.type in ('LET', 'ID'):
            return self.assignment()
        if tok.type == 'PRINT':
            self.advance()
            expr = self.expr()
            return Print(expr)
        if tok.type == 'INPUT':
            self.advance()
            name_tok = self.expect('ID')
            return Input(name_tok.value)
        if tok.type == 'IF':
            return self.if_statement()
        if tok.type == 'WHILE':
            return self.while_statement()

        raise SyntaxError(f"Unexpected token in statement: {tok}")

    def assignment(self):
        # optional LET
        if self.peek().type == 'LET':
            self.advance()
        name_tok = self.expect('ID')
        # Expect '=' as an OP token with value '='
        op_tok = self.expect('OP')
        if op_tok.value != '=':
            raise SyntaxError(f"Expected '=' in assignment, got {op_tok.value!r}")
        expr = self.expr()
        return Assignment(name_tok.value, expr)

    def if_statement(self):
        self.expect('IF')
        cond = self.expr()
        self.expect('THEN')
        then_stmts = []
        while self.peek().type not in ('ELSE', 'END', 'EOF'):
            then_stmts.append(self.statement())
        else_block = None
        if self.peek().type == 'ELSE':
            self.advance()
            else_stmts = []
            while self.peek().type not in ('END', 'EOF'):
                else_stmts.append(self.statement())
            else_block = Block(else_stmts)
        self.expect('END')
        return If(cond, Block(then_stmts), else_block)

    def while_statement(self):
        self.expect('WHILE')
        cond = self.expr()
        self.expect('DO')
        body = []
        # Accept either END or ENDWHILE as terminator
        while self.peek().type not in ('END', 'ENDWHILE', 'EOF'):
            body.append(self.statement())
        if self.peek().type in ('END', 'ENDWHILE'):
            self.advance()
        return While(cond, Block(body))

    # Expression parsing using a simple precedence climbing algorithm
    def expr(self, min_prec=0):
        node = self.primary()
        while True:
            tok = self.peek()
            if tok.type == 'OP':
                prec = self._prec(tok.value)
                if prec < min_prec:
                    break
                op = tok.value
                self.advance()
                # right-associative handling isn't required for these ops; use prec+1
                rhs = self.expr(prec + 1)
                node = BinOp(node, op, rhs)
            else:
                break
        return node

    def primary(self):
        tok = self.advance()
        if tok.type == 'NUMBER':
            return Number(tok.value)
        if tok.type == 'STRING':
            return String(tok.value)
        if tok.type == 'ID':
            return Var(tok.value)
        if tok.type == 'LPAREN':
            node = self.expr()
            self.expect('RPAREN')
            return node
        raise SyntaxError(f"Unexpected primary token: {tok}")

    def expect(self, type_, value=None):
        tok = self.advance()
        if tok.type != type_:
            raise SyntaxError(f"Expected token type {type_} but got {tok.type} at {tok.lineno}:{tok.col}")
        if value is not None and tok.value != value:
            raise SyntaxError(f"Expected token value {value!r} but got {tok.value!r}")
        return tok

    def _prec(self, op):
        # lower number = lower precedence (we'll use larger numbers for tighter binding)
        # comparisons
        if op in ('==', '!=', '<', '>', '<=', '>='):
            return 10
        # add/sub
        if op in ('+', '-'):
            return 20
        # mul/div
        if op in ('*', '/'):
            return 30
        # assignment operator '=' handled at statement-level; if seen treat low
        if op == '=':
            return 5
        return 0
