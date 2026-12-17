Repair this Runlet program. The compiler reports `RL1017`. The input is a list of integers representing file sizes in bytes. Return a list of objects with the original size and a flag indicating whether it exceeds 1024 bytes. Preserve the input order.

```runlet
files = for size in input {
    { bytes: size, large: size > 1024 }
}
return files
```
