Repair this Runlet program. The compiler reports `RL2316`. The input is a string. Return true only if it is exactly six ASCII digits and contains at least one nonzero digit. The regex engine does not support lookahead.

```runlet
return regex.test(input, "^(?!000000)[0-9]{6}$")
```
