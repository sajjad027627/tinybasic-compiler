# gui.py
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, simpledialog
from lexer import tokenize
from parser import Parser, Block
from interpreter import Interpreter, DebugInterpreter
import traceback
import ast as pyast
import pprint

class TinyBasicGUI:
    def __init__(self, root):
        self.root = root
        root.title('TinyBasic IDE (with Step Debugger)')
        root.geometry('1100x700')

        # Top toolbar
        toolbar = tk.Frame(root)
        toolbar.pack(side='top', fill='x')

        run_btn = tk.Button(toolbar, text='Run', command=self.run_code)
        run_btn.pack(side='left')
        step_btn = tk.Button(toolbar, text='Step', command=self.step_code)
        step_btn.pack(side='left')
        reset_btn = tk.Button(toolbar, text='Reset', command=self.reset_debugger)
        reset_btn.pack(side='left')

        tokens_btn = tk.Button(toolbar, text='Show Tokens', command=self.show_tokens)
        tokens_btn.pack(side='left')
        ast_btn = tk.Button(toolbar, text='Show AST', command=self.show_ast)
        ast_btn.pack(side='left')

        save_btn = tk.Button(toolbar, text='Save', command=self.save_file)
        save_btn.pack(side='right')
        load_btn = tk.Button(toolbar, text='Load', command=self.load_file)
        load_btn.pack(side='right')

        # Main panes: editor on left, right side split into output / tokens / ast / env
        main = tk.PanedWindow(root, sashrelief='raised', orient='horizontal')
        main.pack(fill='both', expand=True)

        # Editor
        editor_frame = tk.Frame(main)
        self.editor = scrolledtext.ScrolledText(editor_frame, wrap='none', font=('Consolas',12))
        self.editor.pack(fill='both', expand=True)
        main.add(editor_frame, minsize=500)

        # Right-side notebook-like stack (simple)
        right = tk.PanedWindow(main, orient='vertical', sashrelief='raised')
        main.add(right, minsize=350)

        # Output pane
        out_frame = tk.Frame(right)
        out_label = tk.Label(out_frame, text='Output:')
        out_label.pack(anchor='w')
        self.output = scrolledtext.ScrolledText(out_frame, height=12, state='disabled', font=('Consolas',12))
        self.output.pack(fill='both', expand=True)
        right.add(out_frame, minsize=150)

        # Tokens pane
        tok_frame = tk.Frame(right)
        tk.Label(tok_frame, text='Tokens:').pack(anchor='w')
        self.tokens_view = scrolledtext.ScrolledText(tok_frame, height=8, state='disabled', font=('Consolas',10))
        self.tokens_view.pack(fill='both', expand=True)
        right.add(tok_frame, minsize=120)

        # AST pane
        ast_frame = tk.Frame(right)
        tk.Label(ast_frame, text='AST (repr):').pack(anchor='w')
        self.ast_view = scrolledtext.ScrolledText(ast_frame, height=8, state='disabled', font=('Consolas',10))
        self.ast_view.pack(fill='both', expand=True)
        right.add(ast_frame, minsize=120)

        # Environment pane
        env_frame = tk.Frame(right)
        tk.Label(env_frame, text='Environment:').pack(anchor='w')
        self.env_view = scrolledtext.ScrolledText(env_frame, height=6, state='disabled', font=('Consolas',10))
        self.env_view.pack(fill='both', expand=True)
        right.add(env_frame, minsize=80)

        # Debugger state
        self._debug_interp = None
        self._last_tokens = []
        self._last_ast = None

        # Demo text
        demo = '''LET x = 0
WHILE x < 5 DO
  PRINT "x = "
  PRINT x
  LET x = x + 1
END
'''
        self.editor.insert('1.0', demo)

    # Helper utilities
    def write_output(self, text):
        self.output.configure(state='normal')
        self.output.insert('end', str(text) + '\n')
        self.output.see('end')
        self.output.configure(state='disabled')

    def clear_output(self):
        self.output.configure(state='normal')
        self.output.delete('1.0','end')
        self.output.configure(state='disabled')

    def update_tokens_view(self, tokens):
        self.tokens_view.configure(state='normal')
        self.tokens_view.delete('1.0','end')
        for t in tokens:
            self.tokens_view.insert('end', repr(t) + '\n')
        self.tokens_view.configure(state='disabled')

    def update_ast_view(self, ast_node):
        self.ast_view.configure(state='normal')
        self.ast_view.delete('1.0','end')
        # pretty print AST structure (parser AST classes)
        try:
            self.ast_view.insert('end', pprint.pformat(self._ast_to_dict(ast_node)))
        except Exception:
            self.ast_view.insert('end', repr(ast_node))
        self.ast_view.configure(state='disabled')

    def update_env_view(self):
        self.env_view.configure(state='normal')
        self.env_view.delete('1.0','end')
        env = {}
        if self._debug_interp:
            env = self._debug_interp.env
        for k,v in env.items():
            self.env_view.insert('end', f"{k} = {v}\n")
        self.env_view.configure(state='disabled')

    def _ast_to_dict(self, node):
        # Convert small AST to nested dicts for nicer display
        if node is None: return None
        t = type(node).__name__
        if isinstance(node, Block):
            return {'Block': [self._ast_to_dict(s) for s in node.stmts]}
        # generic walker for our AST node types
        d = {'type': t}
        for k, val in node.__dict__.items():
            if isinstance(val, (int, float, str)):
                d[k] = val
            elif isinstance(val, list):
                d[k] = [self._ast_to_dict(x) for x in val]
            else:
                d[k] = self._ast_to_dict(val)
        return d

    # Actions
    def run_code(self):
        code = self.editor.get('1.0','end')
        self.clear_output()
        try:
            tokens = list(tokenize(code))
            parser = Parser(tokens)
            ast = parser.parse()
            interp = Interpreter(input_fn=self._input_prompt, output_fn=self.write_output)
            interp.run(ast)
            # update tokens/ast/env views to reflect last run
            self._last_tokens = tokens
            self._last_ast = ast
            self.update_tokens_view(tokens)
            self.update_ast_view(ast)
            self._debug_interp = None
            self.update_env_view()
        except Exception as e:
            tb = traceback.format_exc()
            messagebox.showerror('Error', f"{e}\\n\\n{tb}")

    def prepare_debugger(self):
        """
        Tokenize/parse and initialize the DebugInterpreter if not already.
        """
        if self._debug_interp is not None:
            return  # already prepared
        code = self.editor.get('1.0','end')
        tokens = list(tokenize(code))
        parser = Parser(tokens)
        ast = parser.parse()
        self._last_tokens = tokens
        self._last_ast = ast
        self._debug_interp = DebugInterpreter(ast, input_fn=self._input_prompt, output_fn=self.write_output)
        self.update_tokens_view(tokens)
        self.update_ast_view(ast)
        self.update_env_view()

    def step_code(self):
        try:
            self.prepare_debugger()
            if self._debug_interp.finished:
                messagebox.showinfo('Info', 'Program already finished. Reset to run again.')
                return
            status = self._debug_interp.step()
            # refresh env and output
            self.update_env_view()
            if status == "Finished":
                messagebox.showinfo('Info', 'Program finished.')
        except Exception as e:
            tb = traceback.format_exc()
            messagebox.showerror('Error', f"{e}\\n\\n{tb}")

    def reset_debugger(self):
        # re-prepare fresh debugger
        self._debug_interp = None
        self.clear_output()
        self.update_env_view()
        # also update tokens/ast from current editor
        try:
            tokens = list(tokenize(self.editor.get('1.0','end')))
            parser = Parser(tokens)
            ast = parser.parse()
            self._last_tokens = tokens
            self._last_ast = ast
            self.update_tokens_view(tokens)
            self.update_ast_view(ast)
        except Exception:
            # ignore parse errors on reset
            pass
        messagebox.showinfo('Info', 'Debugger reset.')

    def show_tokens(self):
        try:
            tokens = list(tokenize(self.editor.get('1.0','end')))
            self.update_tokens_view(tokens)
            messagebox.showinfo('Info', f'{len(tokens)} tokens shown in the Tokens pane.')
        except Exception as e:
            messagebox.showerror('Error', str(e))

    def show_ast(self):
        try:
            tokens = list(tokenize(self.editor.get('1.0','end')))
            parser = Parser(tokens)
            ast = parser.parse()
            self.update_ast_view(ast)
            messagebox.showinfo('Info', 'AST shown in the AST pane.')
        except Exception as e:
            messagebox.showerror('Error', str(e))

    def _input_prompt(self, prompt):
        return simpledialog.askstring('Input', prompt, parent=self.root)

    def save_file(self):
        path = filedialog.asksaveasfilename(defaultextension='.tb', filetypes=[('TinyBasic','*.tb'),('All','*.*')])
        if not path: return
        with open(path,'w', encoding='utf-8') as f:
            f.write(self.editor.get('1.0','end'))
        messagebox.showinfo('Saved', f'Saved to {path}')

    def load_file(self):
        path = filedialog.askopenfilename(filetypes=[('TinyBasic','*.tb'),('All','*.*')])
        if not path: return
        with open(path,'r', encoding='utf-8') as f:
            self.editor.delete('1.0','end')
            self.editor.insert('1.0', f.read())
        # reset debugger state
        self._debug_interp = None
        self.clear_output()
        self.update_tokens_view([])
        self.update_ast_view(None)
        self.update_env_view()


# If run as standalone gui.py (for testing):
if __name__ == '__main__':
    root = tk.Tk()
    app = TinyBasicGUI(root)
    root.mainloop()
