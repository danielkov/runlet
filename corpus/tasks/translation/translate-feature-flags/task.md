Translate this Lua program to Runlet. Input contains an ordered list of feature names, a boolean default_enabled and a map of boolean overrides. Return enabled names joined with commas. An explicit false overrides a true default.

```lua
local enabled = {}
for _, name in ipairs(input.names) do
    local flag = input.overrides[name]
    if flag == nil then
        flag = input.default_enabled
    end
    if flag then
        table.insert(enabled, name)
    end
end
return table.concat(enabled, ",")
```
