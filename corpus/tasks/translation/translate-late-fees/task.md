Translate this Lua program to Runlet. The input has a list of nonnegative integer days late, a grace period in days, and a charge in cents for every week or partial week beyond the grace period. Return the total fee in cents.

```lua
local total = 0
for _, days in ipairs(input.days_late) do
    if days > input.grace then
        local weeks = math.ceil((days - input.grace) / 7)
        total = total + weeks * input.cents_per_week
    end
end
return total
```
