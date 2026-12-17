Repair this Runlet program. The compiler reports `RL2305`. The input is a display name. Trim it and return the result, falling back to "Guest" if it is empty.

```runlet
name = text.trim(input)
return name if name else "Guest"
```
