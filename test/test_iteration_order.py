import json

from draftsman.environment.update import convert_table_to_dict, run_data_lifecycle

DATALOADER = """
data = {raw = {}}
function data.extend(self, prototypes)
    for _, p in ipairs(prototypes) do
        data.raw[p.type] = data.raw[p.type] or {}
        data.raw[p.type][p.name] = p
    end
end
"""

MOD = """
local names = {"zinc", "amber", "mica", "beryl", "quartz", "flint"}
for _, name in ipairs(names) do
    data:extend({{type = "recipe", name = name}})
end
data.raw.recipe.mica = nil
data:extend({{type = "recipe", name = "mica"}})

local function walk(t)
    local seen = {}
    for k in pairs(t) do
        seen[#seen + 1] = tostring(k)
    end
    return table.concat(seen, " ")
end

PROTOTYPES = walk(data.raw.recipe)
PLAIN = walk({zinc = 1, amber = 1, mica = 1, [2] = 1, [1] = 1})
OWN = walk(setmetatable({}, {__pairs = function() return next, {own = 1}, nil end}))

local cleared = {a = 1, b = 1, c = 1}
local visited = 0
for _ in pairs(cleared) do
    visited = visited + 1
    cleared.b, cleared.c = nil, nil
end
VISITED = visited

-- What `table.deepcopy` leaves behind
local copy = setmetatable({}, getmetatable(data.raw.recipe))
copy.zinc, copy.amber = 1, 1
COPY = walk(copy)
"""


def info(name, version, dependencies):
    return json.dumps(
        {
            "name": name,
            "version": version,
            "title": name,
            "author": "-",
            "factorio_version": "2.1",
            "dependencies": dependencies,
        }
    )


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def test_tables_are_walked_in_a_stable_order(tmp_path):
    game, mods = tmp_path / "game", tmp_path / "mods"
    write(game / "core" / "info.json", info("core", "2.1.0", []))
    write(game / "core" / "lualib" / "util.lua", "")
    write(game / "core" / "lualib" / "dataloader.lua", DATALOADER)
    write(game / "base" / "info.json", info("base", "2.1.0", []))
    write(mods / "order" / "info.json", info("order", "0.0.1", ["base"]))
    write(mods / "order" / "data.lua", MOD)

    lua = run_data_lifecycle(game_path=str(game), mods_path=str(mods), owned_dlc=[])
    g = lua.globals()

    # Prototypes come in the order they were added, as in the game
    assert g.PROTOTYPES == "zinc amber beryl quartz flint mica"
    assert g.PLAIN == "1 2 amber mica zinc"
    assert g.OWN == "own"
    assert g.VISITED == 1
    assert g.COPY == "amber zinc"
    assert list(convert_table_to_dict(g.data.raw.recipe)) == sorted(
        ["zinc", "amber", "mica", "beryl", "quartz", "flint"]
    )
