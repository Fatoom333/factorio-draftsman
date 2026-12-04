import os
import types

import lupa.lua52 as lupa

from draftsman.environment import update

INTERFACE = os.path.join(
    os.path.dirname(update.__file__), "..", "compatibility", "interface.lua"
)


def test_one_file_required_from_different_folders_is_one_module(tmp_path):
    """
    ``require("lib.shared")`` means the file at the mod's root wherever it is
    written, so every requirer has to get the same table.
    """
    files = {
        "data.lua": 'require("lib.first")',
        "lib/shared.lua": "return {}",
        "lib/first.lua": 'require("lib.shared").seen = true\n'
        'require("lib.deeper")',
        "lib/deeper.lua": 'result_seen = require("lib.shared").seen',
    }
    for name, text in files.items():
        (tmp_path / name).parent.mkdir(exist_ok=True)
        (tmp_path / name).write_text(text)
    mod = types.SimpleNamespace(name="m", location=str(tmp_path), is_archive=False)

    lua = lupa.LuaRuntime(unpack_returned_tuples=True)
    lua.globals().py_get_file = lambda p: open(p) if os.path.isfile(p) else (None, p)
    lua.globals().py_search_archive = update.py_search_archive
    lua.globals().py_mod_has_file = update.py_mod_has_file
    with open(INTERFACE) as interface:
        lua.execute(interface.read())
    lua.globals().MOD_LIST = {"m": mod}
    lua.globals().lua_push_mod(mod)
    lua.globals().REQUIRE_STACK = lua.eval('{"__m__/data.lua"}')
    lua.globals().lua_add_path(str(tmp_path) + "/?.lua")

    lua.execute(files["data.lua"])

    assert lua.globals().result_seen is True
