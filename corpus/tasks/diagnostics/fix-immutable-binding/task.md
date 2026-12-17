Repair this Runlet program. The compiler reports `RL2106`. The input is a product code. Return it in lowercase with surrounding whitespace removed. Keep internal spaces.

```runlet
code = text.trim(input)
code = text.lower(code)
return code
```
