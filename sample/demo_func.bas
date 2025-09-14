10 DEF square(x)
20 RETURN x * x
30 ENDDEF

40 FOR i = 1 TO 3
50 PRINT f"square={square(i)}"
60 GOSUB 200
70 NEXT i
80 END

200 PRINT f"inside subroutine, i = {i}"
210 RETURN

