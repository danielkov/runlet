Translate this Python program to Runlet. The input contains freight quotes (each with a carrier name and integer price in cents) and a nonnegative limit. Return the cheapest carrier names, keeping input order for equal prices.

```python
def solve(data):
    ranked = sorted(data['quotes'], key=lambda quote: quote['cents'])
    return [quote['carrier'] for quote in ranked[:data['limit']]]
```
