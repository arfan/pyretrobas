10 DEF inc(x)
20 RETURN x + 1
30 ENDDEF
40 DEF twice_inc(y)
50 RETURN inc(inc(y))
60 ENDDEF
70 PRINT twice_inc(5)
80 END

