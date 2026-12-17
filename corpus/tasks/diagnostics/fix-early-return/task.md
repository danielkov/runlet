Repair this Runlet program. The compiler reports `RL1012`. The input is a list of timestamps expressed as integers. Return an object containing both the earliest and the latest timestamp. Return null for an empty list.

```runlet
ordered = list.sort(input)
return null
return { earliest: ordered[0], latest: ordered[-1] }
```
