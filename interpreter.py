# interpreter.py
from parser import *
import collections

class RuntimeError_(Exception): pass

class Interpreter:
    """
    Simple full-run interpreter (same behavior as before).
    """
    def __init__(self, input_fn=input, output_fn=print):
        self.env = {}
        self.input_fn = input_fn
        self.output_fn = output_fn

    def run(self, block: Block):
        for stmt in block.stmts:
            self.exec(stmt)

    def exec(self, node):
        if isinstance(node, Assignment):
            val = self.eval(node.expr)
            self.env[node.name] = val
            return None
        if isinstance(node, Print):
            v = self.eval(node.expr)
            self.output_fn(v)
            return None
        if isinstance(node, Input):
            val = self.input_fn(f"? ")
            try:
                if '.' in val:
                    parsed = float(val)
                else:
                    parsed = int(val)
            except Exception:
                parsed = val
            self.env[node.name] = parsed
            return None
        if isinstance(node, If):
            cond = self.eval(node.cond)
            if cond:
                for s in node.then_block.stmts:
                    self.exec(s)
            elif node.else_block:
                for s in node.else_block.stmts:
                    self.exec(s)
            return None
        if isinstance(node, While):
            while self.eval(node.cond):
                for s in node.block.stmts:
                    self.exec(s)
            return None
        raise RuntimeError_(f'Unknown exec node {node}')

    def eval(self, node):
        if isinstance(node, Number):
            return node.value
        if isinstance(node, String):
            return node.value
        if isinstance(node, Var):
            return self.env.get(node.name, 0)
        if isinstance(node, BinOp):
            l = self.eval(node.left)
            r = self.eval(node.right)
            op = node.op
            if op == '+': return l + r
            if op == '-': return l - r
            if op == '*': return l * r
            if op == '/': return l / r
            if op == '<': return l < r
            if op == '>': return l > r
            if op == '<=': return l <= r
            if op == '>=': return l >= r
            if op == '==': return l == r
            if op == '!=': return l != r
            if op == '=': return r
            raise RuntimeError_(f'Unknown operator {op}')
        raise RuntimeError_(f'Unknown eval node {node}')



class DebugInterpreter:
    """
    Very small stepper that can execute one top-level statement at a time.
    It preserves environment between steps and supports nested control flow
    by managing a simple execution stack of frames.

    Note: This stepper executes statements in a straightforward way and
    will run whole blocks for control-flow constructs encountered during a step.
    It's intended for simple educational stepping (one top-level statement per step).
    """
    Frame = collections.namedtuple('Frame', ['node', 'state', 'iter'])  # simple frame type

    def __init__(self, ast_block: Block, input_fn=input, output_fn=print):
        self.ast = ast_block
        self.env = {}
        self.input_fn = input_fn
        self.output_fn = output_fn
        self.pc = 0  # program counter pointing into ast.stmts
        self.finished = False

    def step(self):
        """
        Execute the next top-level statement (if any).
        Returns a short status string.
        """
        if self.finished:
            return "Finished"

        if self.pc >= len(self.ast.stmts):
            self.finished = True
            return "Finished"

        stmt = self.ast.stmts[self.pc]
        # For stepping simplicity: execute the statement fully (including its inner block)
        # and then advance pc by one.
        try:
            self._exec_stmt(stmt)
        except Exception as e:
            # propagate runtime exception to GUI
            raise
        self.pc += 1
        if self.pc >= len(self.ast.stmts):
            self.finished = True
            return "Finished"
        return f"Stepped to statement {self.pc}"

    def reset(self):
        self.env = {}
        self.pc = 0
        self.finished = False

    # internal helpers reuse logic from Interpreter (but operate on self.env)
    def _exec_stmt(self, node):
        if isinstance(node, Assignment):
            val = self._eval(node.expr)
            self.env[node.name] = val
            return None
        if isinstance(node, Print):
            v = self._eval(node.expr)
            self.output_fn(v)
            return None
        if isinstance(node, Input):
            val = self.input_fn(f"? ")
            try:
                if '.' in val:
                    parsed = float(val)
                else:
                    parsed = int(val)
            except Exception:
                parsed = val
            self.env[node.name] = parsed
            return None
        if isinstance(node, If):
            cond = self._eval(node.cond)
            if cond:
                for s in node.then_block.stmts:
                    self._exec_stmt(s)
            elif node.else_block:
                for s in node.else_block.stmts:
                    self._exec_stmt(s)
            return None
        if isinstance(node, While):
            # A single step executes the whole while loop until its condition becomes false.
            # This keeps stepping semantics simple. You could expand this to make the loop itself step-by-step.
            while self._eval(node.cond):
                for s in node.block.stmts:
                    self._exec_stmt(s)
            return None
        raise RuntimeError_(f'Unknown exec node {node}')

    def _eval(self, node):
        if isinstance(node, Number):
            return node.value
        if isinstance(node, String):
            return node.value
        if isinstance(node, Var):
            return self.env.get(node.name, 0)
        if isinstance(node, BinOp):
            l = self._eval(node.left)
            r = self._eval(node.right)
            op = node.op
            if op == '+': return l + r
            if op == '-': return l - r
            if op == '*': return l * r
            if op == '/': return l / r
            if op == '<': return l < r
            if op == '>': return l > r
            if op == '<=': return l <= r
            if op == '>=': return l >= r
            if op == '==': return l == r
            if op == '!=': return l != r
            if op == '=': return r
            raise RuntimeError_(f'Unknown operator {op}')
        raise RuntimeError_(f'Unknown eval node {node}')
