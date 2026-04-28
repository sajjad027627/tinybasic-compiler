# gui_midterm.py (Run this for your 50% demo tomorrow)
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from lexer import tokenize
from parser import Parser, Block
import pprint

class MidTermGUI:
    def __init__(self, root):
        self.root = root
        root.title('Compiler Construction Project - Mid Term Demo (Lexer & Parser)')
        root.geometry('1000x650')

        # Top toolbar (Only 50% features kept)
        toolbar = tk.Frame(root)
        toolbar.pack(side='top', fill='x')

        tokens_btn = tk.Button(toolbar, text='1. Generate Tokens (Lexical Analyzer)', command=self.show_tokens, bg='lightblue', font=('Arial', 10, 'bold'))
        tokens_btn.pack(side='left', padx=10, pady=10)
        
        ast_btn = tk.Button(toolbar, text='2. Generate AST (Top-Down Parser)', command=self.show_ast, bg='lightgreen', font=('Arial', 10, 'bold'))
        ast_btn.pack(side='left', padx=10, pady=10)

        # Main panes
        main = tk.PanedWindow(root, sashrelief='raised', orient='horizontal')
        main.pack(fill='both', expand=True)

        # Editor
        editor_frame = tk.Frame(main)
        self.editor = scrolledtext.ScrolledText(editor_frame, wrap='none', font=('Consolas',14))
        self.editor.pack(fill='both', expand=True)
        main.add(editor_frame, minsize=400)

        # Right-side panes for Output
        right = tk.PanedWindow(main, orient='vertical', sashrelief='raised')
        main.add(right, minsize=450)

        # Tokens pane
        tok_frame = tk.Frame(right)
        tk.Label(tok_frame, text='Lexical Analyzer Output (Tokens):', font=('Arial', 10, 'bold')).pack(anchor='w')
        self.tokens_view = scrolledtext.ScrolledText(tok_frame, height=10, state='disabled', font=('Consolas',11))
        self.tokens_view.pack(fill='both', expand=True)
        right.add(tok_frame, minsize=200)

        # AST pane
        ast_frame = tk.Frame(right)
        tk.Label(ast_frame, text='Top-Down Parser Output (Abstract Syntax Tree):', font=('Arial', 10, 'bold')).pack(anchor='w')
        self.ast_view = scrolledtext.ScrolledText(ast_frame, height=15, state='disabled', font=('Consolas',11))
        self.ast_view.pack(fill='both', expand=True)
        right.add(ast_frame, minsize=250)

        # Simple Demo text for Mid-Term
        demo = 'LET x = 10\nLET y = 20\nIF x < y THEN\n  PRINT "Working!"\nEND'
        self.editor.insert('1.0', demo)

    def update_tokens_view(self, tokens):
        self.tokens_view.configure(state='normal')
        self.tokens_view.delete('1.0','end')
        for t in tokens:
            self.tokens_view.insert('end', repr(t) + '\n')
        self.tokens_view.configure(state='disabled')

    def update_ast_view(self, ast_node):
        self.ast_view.configure(state='normal')
        self.ast_view.delete('1.0','end')
        try:
            self.ast_view.insert('end', pprint.pformat(self._ast_to_dict(ast_node)))
        except Exception:
            self.ast_view.insert('end', repr(ast_node))
        self.ast_view.configure(state='disabled')

    def _ast_to_dict(self, node):
        if node is None: return None
        t = type(node).__name__
        if isinstance(node, Block):
            return {'Block': [self._ast_to_dict(s) for s in node.stmts]}
        d = {'type': t}
        for k, val in node.__dict__.items():
            if isinstance(val, (int, float, str)):
                d[k] = val
            elif isinstance(val, list):
                d[k] = [self._ast_to_dict(x) for x in val]
            else:
                d[k] = self._ast_to_dict(val)
        return d

    def show_tokens(self):
        try:
            # Uses your original lexer.py
            tokens = list(tokenize(self.editor.get('1.0','end')))
            self.update_tokens_view(tokens)
            messagebox.showinfo('Success', 'Lexical Analysis Complete! Tokens Generated.')
        except Exception as e:
            messagebox.showerror('Lexer Error', str(e))

    def show_ast(self):
        try:
            tokens = list(tokenize(self.editor.get('1.0','end')))
            self.update_tokens_view(tokens)
            # Uses your original parser.py
            parser = Parser(tokens)
            ast = parser.parse()
            self.update_ast_view(ast)
            messagebox.showinfo('Success', 'Parsing Complete! AST Generated.')
        except Exception as e:
            messagebox.showerror('Parser Error', f"Syntax Error: {str(e)}")


if __name__ == '__main__':
    root = tk.Tk()
    app = MidTermGUI(root)
    root.mainloop()