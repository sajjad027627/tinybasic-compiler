# TinyBasic Interpreter & IDE

Educational TinyBasic interpreter with GUI IDE, step debugger, and AST visualization.

## Features
- Complete interpreter for TinyBasic language
- GUI IDE with code editor
- Step-by-step debugger
- Token and AST visualization
- Variable environment inspector

## How to Run
```bash
python main.py
```

## Example Code
```basic
LET x = 0
WHILE x < 5 DO
  PRINT "x = "
  PRINT x
  LET x = x + 1
END
```

## Files
- `main.py` - Entry point
- `gui.py` - GUI interface
- `lexer.py` - Tokenizer
- `parser.py` - Parser and AST
- `interpreter.py` - Interpreter engine



