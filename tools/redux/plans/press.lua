-- Generic: YM_KEYS="FRAME:BUTTON,FRAME:BUTTON..."; screenshots every YM_EVERY frames up to YM_END; YM_SAVE = state name at the end;
-- YM_DUMP=1: memory dump at the end.
local p = {}
for f, b in (os.getenv("YM_KEYS") or ""):gmatch("(%d+):(%u%w*)") do p[#p+1] = { frame = tonumber(f), press = b, hold = tonumber(os.getenv("YM_HOLD") or "6") } end
local e = tonumber(os.getenv("YM_END") or "1200")
for f = tonumber(os.getenv("YM_EVERY") or "60"), e, tonumber(os.getenv("YM_EVERY") or "60") do p[#p+1] = { frame = f, shot = string.format("s%05d", f) } end
if os.getenv("YM_DUMP") then p[#p+1] = { frame = e + 1, dump = "end" } end
if os.getenv("YM_SAVE") then p[#p+1] = { frame = e + 2, state = os.getenv("YM_SAVE") } end
if os.getenv("YM_IDX") then p[#p+1] = { frame = 1, load = os.getenv("YM_IDX"), addr = tonumber(os.getenv("YM_ADDR")) } end   -- newer file index into an older state
p[#p+1] = { frame = e + 5, quit = true }
table.sort(p, function(a,b) return a.frame < b.frame end)
return p
