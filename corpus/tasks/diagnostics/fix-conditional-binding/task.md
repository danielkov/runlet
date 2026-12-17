Repair this Runlet program. The compiler reports `RL1014`. The input is a request latency in milliseconds. Return an object with the original latency and a status of "slow" for latencies above 500 ms or "ok" otherwise.

```runlet
if input > 500 {
    return "slow"
} else {
    return "ok"
}
return { ms: input, status }
```
