Translate this Python program to Runlet. Input has a list of string headers and a list of rows of scalar values. Pair headers and values up to the shorter length. A later occurrence of the same header replaces the earlier value.

```python
def solve(data):
    return [dict(zip(data['headers'], row)) for row in data['rows']]
```
