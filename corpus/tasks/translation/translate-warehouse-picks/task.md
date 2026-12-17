Translate this Lua program to Runlet. Input contains bins (a list of location names) and picks (a list of one-based integer bin numbers). Ignore invalid numbers. Return a map of location names to pick counts, omitting unused locations.

```lua
local counts = {}
for _, index in ipairs(input.picks) do
    local name = input.bins[index]
    if name ~= nil then
        counts[name] = (counts[name] or 0) + 1
    end
end
return counts
```
