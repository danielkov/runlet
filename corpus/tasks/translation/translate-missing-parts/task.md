Translate this Python program to Runlet. Input has required and delivered lists of part numbers (strings). Each delivered part covers one requirement. Return outstanding part numbers in order, matching the earliest requirements first.

```python
from collections import Counter

def solve(data):
    stock = Counter(data['delivered'])
    missing = []
    for part in data['required']:
        if stock[part] > 0:
            stock[part] -= 1
        else:
            missing.append(part)
    return missing
```
