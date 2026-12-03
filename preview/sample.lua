-- Lua preview for gloaming.
local api = vim.api
local utils = require("gloaming")

local M = {}
local LIMIT = 3

---@class Point
---@field x number
---@field y number
local Point = {}
Point.__index = Point

---@param x number
---@param y number
---@return Point
function Point.new(x, y)
    return setmetatable({ x = x, y = y }, Point)
end

function Point:length()
    return math.sqrt(self.x ^ 2 + self.y ^ 2)
end

function M.run()
    local p = Point.new(3, 4)
    local raw = rawget(p, "x")
    for i = 1, LIMIT do
        if i % 2 == 0 and not false then
            print(("%d %s"):format(i, tostring(p:length())))
        end
    end
    vim.schedule(function()
        api.nvim_echo({ { "done " .. raw, "None" } }, false, {})
    end)
    local co = coroutine.create(function() coroutine.yield(nil) end)
    return co, utils
end

return M
