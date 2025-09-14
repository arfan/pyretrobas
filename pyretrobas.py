# basic_interpreter.py
import sys

class ReturnException(Exception):
    def __init__(self, value=None):
        self.value = value

class BasicInterpreter:
    def __init__(self, program_lines):
        self.program = {}
        self.vars = {}
        self.pc = None
        self.stack = []
        self.functions = {}  # Store function definitions metadata (start, end)
        self.func_defs = {}  # name -> {'args': [...], 'body': {line: stmt}}
        self.gosub_stack = []  # call return addresses for GOSUB/RETURN

        # Parse program and function blocks
        in_func = False
        func_body = {}
        func_lines = []  # deprecated, kept for comments
        func_name = None
        func_args = None
        func_start_line = None
        for line in program_lines:
            line = line.strip()
            if not line or line.startswith("'"):
                continue
            num, stmt = line.split(" ", 1)
            num = int(num)
            # Skip comments like: 10 REM ... or 10 ' ...
            if stmt.startswith("'") or stmt.upper().startswith("REM"):
                continue
            if stmt.startswith("DEF "):
                in_func = True
                func_start_line = num
                def_part = stmt[4:].strip()
                func_name, args = def_part.split("(", 1)
                func_name = func_name.strip()
                func_args = args.strip(") ")
                func_body = {}
                continue
            if in_func:
                if stmt.startswith("ENDDEF"):
                    # Build function definition record
                    args_list = [] if func_args == '' else [a.strip() for a in func_args.split(',') if a.strip()]
                    # Exclude the DEF/ENDDEF lines themselves from body
                    body_program = dict(sorted(func_body.items()))

                    # Create a Python wrapper that executes the BASIC body with local scope
                    def make_func(args_list, body_program):
                        def _fn(*call_args):
                            # Save outer state
                            outer_program = self.program
                            outer_pc = self.pc
                            outer_stack = self.stack
                            outer_vars = self.vars
                            try:
                                # Local scope
                                local_vars = dict(outer_vars)
                                for i, arg_name in enumerate(args_list):
                                    local_vars[arg_name] = call_args[i] if i < len(call_args) else None
                                # Install function body and fresh control state
                                self.program = body_program
                                self.pc = min(self.program.keys()) if self.program else None
                                self.stack = []
                                self.vars = local_vars
                                # Run until RETURN or exhaustion
                                ret_val = None
                                while self.pc in self.program:
                                    stmt = self.program[self.pc]
                                    old_pc = self.pc
                                    try:
                                        self.execute(stmt)
                                    except ReturnException as rex:
                                        ret_val = rex.value
                                        break
                                    if stmt.startswith("END"):
                                        break
                                    if self.pc == old_pc:
                                        next_lines = sorted([n for n in self.program if n > self.pc])
                                        self.pc = next_lines[0] if next_lines else None
                                return ret_val
                            finally:
                                # Restore outer state
                                self.program = outer_program
                                self.pc = outer_pc
                                self.stack = outer_stack
                                self.vars = outer_vars
                        return _fn

                    fn = make_func(args_list, body_program)
                    self.vars[func_name] = fn
                    self.functions[func_name] = (func_start_line, num)
                    self.func_defs[func_name] = {
                        'args': args_list,
                        'body': body_program,
                    }
                    # Ensure function lines aren't in top-level program
                    for lnum in range(func_start_line, num + 1):
                        if lnum in self.program:
                            del self.program[lnum]
                    in_func = False
                    func_body = {}
                    func_name = None
                    func_args = None
                    func_start_line = None
                    continue
                else:
                    # Collect function body statement with its line number (skip comments)
                    if not (stmt.startswith("'") or stmt.upper().startswith("REM")):
                        func_body[num] = stmt.strip()
                    continue
            self.program[num] = stmt.strip()
        self.pc = min(self.program.keys())

    def run(self):
        while self.pc in self.program:
            stmt = self.program[self.pc]
            old_pc = self.pc
            self.execute(stmt)
            if stmt.startswith("END"):
                self.pc = None
                break
            # Only advance to next line if self.pc was not changed by GOTO/IF
            if self.pc == old_pc:
                next_lines = sorted([n for n in self.program if n > self.pc])
                self.pc = next_lines[0] if next_lines else None

    def execute(self, stmt):
        if stmt.startswith("LET"):
            # LET supports any Python expression or data structure
            # Example: LET A = [1,2,3] or LET M = {'x':1}
            _, expr = stmt.split(" ", 1)
            exec(expr, {}, self.vars)

        elif stmt.startswith("PRINT"):
            # PRINT supports any Python expression; allow both PRINT expr and PRINT(expr)
            expr = stmt[5:].strip()
            if expr.startswith("(") and expr.endswith(")"):
                expr = expr[1:-1].strip()
            if expr:
                print(eval(expr, {}, self.vars))
            else:
                print()

        elif stmt.startswith("IF"):
            # IF supports any Python expression as condition
            parts = stmt[3:].split("THEN")
            condition = parts[0].strip()
            target = int(parts[1].strip())
            if eval(condition, {}, self.vars):
                self.pc = target

        elif stmt.startswith("GOTO"):
            _, target = stmt.split(" ", 1)
            self.pc = int(target.strip())

        elif stmt.startswith("GOSUB"):
            # Subroutine call: push next-line return address, then jump
            _, target = stmt.split(" ", 1)
            # compute the next line after this statement
            next_lines = sorted([n for n in self.program if n > self.pc])
            return_line = next_lines[0] if next_lines else None
            self.gosub_stack.append(return_line)
            self.pc = int(target.strip())

        elif stmt.startswith("FOR"):
            # FOR supports Python expressions for start/end
            for_stmt = stmt[4:].strip()
            var, rest = for_stmt.split("=", 1)
            var = var.strip()
            start, rest = rest.split("TO", 1)
            start = int(eval(start.strip(), {}, self.vars))
            end = int(eval(rest.strip(), {}, self.vars))
            self.vars[var] = start
            # compute the line after the FOR statement to start loop body
            next_lines = sorted([n for n in self.program if n > self.pc])
            after_for = next_lines[0] if next_lines else None
            self.stack.append({
                'var': var,
                'end': end,
                'after': after_for
            })

        elif stmt.startswith("NEXT"):
            var = stmt[5:].strip()
            if self.stack and self.stack[-1]['var'] == var:
                self.vars[var] += 1
                if self.vars[var] <= self.stack[-1]['end']:
                    # jump back to the first statement after FOR
                    self.pc = self.stack[-1]['after']
                else:
                    self.stack.pop()

        elif stmt.startswith("RETURN"):
            # RETURN from function (with expression) or GOSUB (no expression)
            tail = stmt[6:].strip()
            if tail:
                # Function return with value
                value = eval(tail, {}, self.vars)
                raise ReturnException(value)
            # No expression: treat as subroutine return if possible
            if self.gosub_stack:
                ret = self.gosub_stack.pop()
                self.pc = ret
            else:
                # Fallback: function return with None (if inside DEF)
                raise ReturnException(None)

        elif stmt.startswith("END"):
            pass  # Do not print anything for END

        else:
            print(f"Unknown statement: {stmt}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python basic_interpreter.py program.bas")
        sys.exit(1)

    filename = sys.argv[1]
    with open(filename) as f:
        lines = f.readlines()

    interpreter = BasicInterpreter(lines)
    interpreter.run()
