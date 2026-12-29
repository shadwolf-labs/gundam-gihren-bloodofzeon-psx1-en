-- Test of the smooth dialogue text (tools/wipe.py): like press.lua, with a picture and a line of numbers for every YM_EVERY frames from YM_FROM on.
-- YM_B = address of the state block; YM_PATCH = "file@address,file@address" copied into memory at the start; YM_POKES = "frame:address:value:size,..."
local ffi = require("ffi")
local p = dofile(os.getenv("YM_ROOT") .. "/tools/redux/plans/press.lua")
local from, every, e = tonumber(os.getenv("YM_FROM") or "1"), tonumber(os.getenv("YM_EVERY")), tonumber(os.getenv("YM_END"))
for i = #p, 1, -1 do if p[i].shot and p[i].frame < from then table.remove(p, i) end end
for f, a in (os.getenv("YM_PATCH") or ""):gmatch("([^@,]+)@(%w+)") do p[#p+1] = { frame = 1, load = f, addr = tonumber(a) } end
for f, a, v, s in (os.getenv("YM_POKES") or ""):gmatch("(%d+):(%w+):(%w+):(%d)") do p[#p+1] = { frame = tonumber(f), poke = tonumber(a), value = tonumber(v), size = tonumber(s) } end
table.sort(p, function(a, b) return a.frame < b.frame end)
local B, GP, n, top = tonumber(os.getenv("YM_B")), tonumber(os.getenv("YM_GP")), 0, 0
ym_wipe = PCSX.Events.createEventListener("GPU::Vsync", function()
    n = n + 1; if n < 3 then return end
    local m = ffi.cast("uint8_t*", PCSX.getMemPtr())
    local function r(a, s) a = bit.band(a, 0x1FFFFF); return s == 2 and m[a] + 256 * m[a+1] or m[a] + 256 * m[a+1] + 65536 * m[a+2] + 16777216 * m[a+3] end
    local s = r(GP + 0xC8, 4); local u, c = r(s + 4, 4), r(s + 8, 4); if u > top and u <= c then top = u end
    if n >= from then print(string.format("YMW %d time %d first %d shown %d lines %d state %d wait %d all %d used %d top %d of %d", n, r(B,4), r(B+4,2), r(B+6,2), r(B+8,2), r(B+10,2), r(B-0x2C,2), r(B-0x2A,2), u, top, c)) end
end)
return p
