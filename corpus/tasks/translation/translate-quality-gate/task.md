Translate this Lua program to Runlet. Input is a list of inspection records, each with a boolean passed flag and a string code. Return the first failed inspection and its one-based position. Return position zero and code OK if all passed.

```lua
for index, check in ipairs(input) do
    if not check.passed then
        return {position = index, code = check.code}
    end
end
return {position = 0, code = "OK"}
```
