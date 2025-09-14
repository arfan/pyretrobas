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

