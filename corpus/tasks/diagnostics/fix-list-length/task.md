Repair this Runlet program. The compiler reports `RL2103`. The input is a list of invoice amounts in cents. Return the number of negative entries. Zero is not negative.

```runlet
credits = for amount in input {
    skip if amount >= 0
    return amount
}
return credits.length
```
