# PyRetroBAS

A compact, BASIC-flavored interpreter with Python-powered expressions.

- Interpreter: `pyretrobas.py`
- Samples: `sample/` (each has a matching `.expected`)
- Test runner (5s timeout per program): `pyretrobas_test.py`
- Full language guide: `manual/manual_pyretrobas.md` (PDF: `manual/manual_pyretrobas.pdf`)

## Features
- Line-numbered programs, sequential execution
- Python expressions everywhere (numbers, strings, lists, dicts, sets, f-strings, indexing, method calls)
- LET assignment, PRINT (both `PRINT expr` and `PRINT(expr)`)
- IF ... THEN (jump to line)
- GOTO, GOSUB/RETURN (line-numbered subroutines)
- FOR ... TO ... / NEXT (inclusive, step +1)
- DEF ... ENDDEF functions (multiline bodies; use LET/PRINT/IF/GOTO/FOR/NEXT/RETURN inside)
- RETURN with/without value (function return or subroutine return)
- Full-line comments: `REM ...` and `' ...`

## Requirements
- Python 3.8+ (no external dependencies)

## Quick Start
Run a sample:

```bash
python pyretrobas.py sample\hello.bas
```

Run all samples with golden outputs and a 5s timeout per script:

```bash
python pyretrobas_test.py
```

## Write a Program
Create a `.bas` file with line numbers and an END:

```
10 LET A = 5
20 PRINT f"A={A}"
30 END
```

## Functions and Subroutines
Functions (multiline, return values):
```
10 DEF square(x)
20 RETURN x * x
30 ENDDEF
40 PRINT square(5)
50 END
```

Subroutines (line-numbered):
```
10 GOSUB 200
20 PRINT "back"
30 END
200 PRINT "inside sub"
210 RETURN
```

## Add New Samples
- Put programs in `sample/<name>.bas`
- Add expected output in `sample/<name>.bas.expected`
- Validate with `python pyretrobas_test.py`

## Docs and PDF
- Read the full language guide at `manual/manual_pyretrobas.md`
- A prebuilt PDF is included at `manual/manual_pyretrobas.pdf`
- To generate your own PDF, consider Pandoc + LaTeX or VS Code "Markdown PDF" extension

## Roadmap (next ideas)
- ELSE / ELSEIF, FOR STEP, WHILE/DO...LOOP, SELECT CASE
- INPUT and file I/O
- Inline trailing comments
- Safer expression evaluator (less reliance on eval/exec)

