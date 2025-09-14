# PyRetroBAS Language Guide

A compact, BASIC-flavored language with Python-powered expressions. This guide explains every supported feature with examples.

- Interpreter entry point: `pyretrobas.py`
- Samples and golden outputs: `sample/`
- Test runner (5s timeout per program): `pyretrobas_test.py`

## Quick Start

Run a program:

```
python pyretrobas.py sample\hello.bas
```

Run all samples and verify outputs:

```
python pyretrobas_test.py
```

## Program Structure

- Each statement is prefixed with a line number.
- Programs execute in ascending line-number order, unless control flow changes `pc`.
- Blank lines and full-line comments are ignored.

Example:
```
10 LET A = 1
20 PRINT A + 2
30 END
```

## Expressions (Python-powered)

Anywhere an expression is accepted (LET, PRINT, IF, FOR), you can use Python literals and operations:
- Numbers, booleans, strings (including f-strings)
- Lists, dicts (maps), sets
- Indexing/slicing, attribute/method calls on values (e.g., `S.add(4)`, `M['k']`)

Notes:
- Expressions are evaluated with your program variables as the environment; Python builtins are not implicitly imported.
- Method calls on values (like list/set/dict methods) work.
- Use f-strings for formatted output: `PRINT f"answer={A}"`.

## Statements

### 1) LET — assignment
```
10 LET A = 5
20 LET L = [1, 2, 3]
30 LET M = {'x': 1, 'y': 2}
40 LET S = {1, 2, 3}
```
- Right-hand side can be any Python expression.
- Multiple/complex assignments are supported (Python exec):
```
10 LET X, Y = 1, 2
```

### 2) PRINT — output
Two forms are supported:
```
10 PRINT 1 + 2
20 PRINT("sum=", 3 + 4)   ' prints a Python tuple representation
30 PRINT f"sum={3 + 4}"     ' recommended for readable formatting
```
- The `PRINT(expr)` variant is normalized by stripping the outer parentheses and evaluating the inner expression.
- If you pass multiple comma-separated values inside parentheses, Python evaluates to a tuple which is printed as a tuple.

### 3) IF ... THEN — conditional jump
```
10 IF A > 10 THEN 50
20 PRINT "A <= 10"
30 GOTO 60
50 PRINT "A > 10"
60 END
```
- Condition is a Python expression.
- THEN target must be a line number.
- ELSE is not built-in; emulate with a GOTO (see example above).

### 4) GOTO — unconditional jump
```
10 GOTO 100
20 PRINT "never printed"
100 PRINT "jumped"
110 END
```

### 5) GOSUB ... RETURN — subroutines (line-numbered)
```
10 GOSUB 200
20 PRINT "back"
30 END
200 PRINT "inside sub"
210 RETURN
```
- GOSUB pushes a return address; RETURN without an expression returns to the statement after the GOSUB.

### 6) FOR ... TO ... / NEXT — counted loops
```
10 FOR I = 1 TO 3
20 PRINT I
30 NEXT I
40 END
```
- Start and end can be Python expressions and are converted to integers.
- Loop increments by +1 each time (STEP is not yet supported).
- End is inclusive (runs while `I <= end`).
- Nested loops are supported.

### 7) DEF ... ENDDEF — functions (user-defined)
Define functions callable from expressions. Function bodies support the full BASIC subset: LET/PRINT/IF/GOTO/FOR/NEXT/RETURN.

Simple function:
```
10 DEF square(x)
20 RETURN x * x
30 ENDDEF
40 PRINT square(5)
50 END
```

Multiline function with control flow and data structures:
```
10 DEF long_func(n)
20 LET L = []
30 LET M = {'sum_evens': 0, 'sum_odds': 0}
40 FOR I = 1 TO n
50 IF I % 2 == 0 THEN 80
60 LET M['sum_odds'] = M['sum_odds'] + I
70 GOTO 90
80 LET M['sum_evens'] = M['sum_evens'] + I
90 LET L.append(I * I)
100 NEXT I
110 LET result = {'sum_evens': M['sum_evens'], 'sum_odds': M['sum_odds'], 'values': L}
120 RETURN result
130 ENDDEF
140 LET R = long_func(6)
150 PRINT R['sum_evens']
160 PRINT R['sum_odds']
170 PRINT R['values']
180 END
```

Return semantics inside functions:
- `RETURN <expr>` returns the expression value to the caller.
- `RETURN` (no expression) returns `None` to the caller.

Scope model:
- Functions run with a local variable dict seeded from a shallow copy of the outer variables.
- Assignments inside a function do not affect outer scalars, but mutating shared objects (like lists/dicts/sets) will reflect outside.

Recursion example:
```
10 DEF fact(n)
20 RETURN 1 if n <= 1 else n * fact(n - 1)
30 ENDDEF
40 PRINT fact(5)
50 END
```

### 8) RETURN — function value or subroutine return
- With an expression: returns from a function.
- Without an expression: returns to the most recent GOSUB return address (if any). If used inside a function without a GOSUB, it returns `None`.

### 9) Comments — REM and apostrophe
- Full-line comments at the statement position are ignored both at top level and inside functions:
```
10 REM initialize
20 ' still a comment
30 LET A = 1
```
Notes:
- Inline trailing comments after a statement are not yet supported.
- Entire lines starting with a single quote (apostrophe) are also treated as comments.

## Data Structures

Lists:
```
10 LET A = [10, 20, 30]
20 PRINT A[0]
30 PRINT A[2]
40 END
```

Dicts (maps):
```
10 LET M = {'foo': 123, 'bar': 456}
20 PRINT M['foo']
30 PRINT M['bar']
40 END
```

Sets:
```
10 LET S = {1, 2, 3}
20 PRINT S
30 LET S.add(4)
40 PRINT S
50 END
```
Set printing order may vary.

## Subroutines vs Functions
- Subroutines use line numbers: `GOSUB <line>` … `RETURN` (no expression).
- Functions use names and parentheses: `DEF name(args)` … `ENDDEF`, called as `name(values)`, and return values with `RETURN <expr>`.

## Samples and Testing

Sample programs with expected outputs live in `sample/`. To run all and verify outputs:
```
python pyretrobas_test.py
```
Each `<name>.bas` has a `<name>.bas.expected`. Timeouts (>5s) are reported as potential infinite loops.

## Troubleshooting
- Program doesn’t end: ensure there’s an `END` reachable or that loops terminate.
- Unexpected tuple output with PRINT: prefer f-strings instead of `PRINT("a", b)`.
- Missing ELSE: emulate with `GOTO` after the first branch.
- Function changed an outer list/dict: mutations reflect due to shallow copy of scope.

## Roadmap (Possible Next Features)
- ELSE / ELSEIF for IF
- FOR STEP (custom increments)
- WHILE / DO...LOOP
- SELECT CASE
- INPUT / file I/O
- Inline trailing comments
- Safer expression evaluator (replace or restrict eval/exec)

## Appendix: Language Summary

- Variables: dynamically typed; created on first assignment.
- Expressions: Python syntax; environment is your program variables.
- Statements:
  - `LET name = expr`
  - `PRINT expr` or `PRINT(expr)`
  - `IF cond THEN line`
  - `GOTO line`
  - `GOSUB line` … `RETURN`
  - `FOR i = start TO end` … `NEXT i` (inclusive, step +1)
  - `DEF name(args)` … BASIC statements … `ENDDEF` (use `RETURN [expr]` to exit)
  - `END`
- Comments: `REM ...` or `' ...` as full-line statements.

