-- paperdesk lua console 0.4
--
-- The console runs one Lua expression per connection inside a sandbox that has
-- had the dangerous globals removed. Removal is done by clearing the keys on
-- the sandbox table itself.
local BAN = { "os", "io", "debug", "package", "require", "load", "loadfile",
              "dofile", "execute", "popen", "flag", "cat",
              "setmetatable", "getmetatable", "rawset", "rawget", "string.dump" }

local env = setmetatable({}, { __index = _G })
for _, k in ipairs({ "os", "io", "debug", "package", "require", "load",
                     "loadfile", "dofile", "collectgarbage" }) do
  env[k] = nil
end

io.write(string.format("paperdesk lua console 0.4 (%s)\nOne expression per line.\n> ", _VERSION))
io.flush()

local line = io.read("l")
if not line then return end

for _, word in ipairs(BAN) do
  if string.find(line, word, 1, true) then
    io.write("blocked: " .. word .. " is not allowed\n")
    return
  end
end
if #line > 600 then
  io.write("blocked: too long\n")
  return
end

local chunk, err = load(line, "console", "t", env)
if not chunk then
  io.write("error: " .. tostring(err) .. "\n")
  return
end

local ok, result = pcall(chunk)
if not ok then
  io.write("error: " .. tostring(result) .. "\n")
elseif result ~= nil then
  io.write(tostring(result) .. "\n")
end
