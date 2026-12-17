Translate this Python program to Runlet. Input is a list of log lines. Mask each case-sensitive occurrence of acct= followed by one or more ASCII digits. Return the redacted lines, including those with no matches.

```python
import re

def solve(lines):
    return [re.sub(r'acct=[0-9]+', 'acct=***', line) for line in lines]
```
