import json

from draftsman.environment.update import run_data_lifecycle

# Each line is run by a mod in the data stage; the game allows none of them.
ESCAPES = {
    "python_eval": 'python.eval("1")',
    "python_builtins": "python.builtins.len('a')",
    "io": 'io.open(OUTSIDE .. "/written.txt", "w")',
    "os": 'os.getenv("HOME")',
    "loadfile": 'assert(loadfile(OUTSIDE .. "/outside.lua"))',
    "dofile": 'dofile(OUTSIDE .. "/outside.lua")',
    "loadlib": 'assert(package.loadlib("libc.so.6", "*"))',
    "binary_chunk": "assert(load(string.dump(function() end)))",
    "debug_registry": "debug.getregistry()",
    "python_globals": "local _ = py_get_file.__globals__",
    "python_class": 'local _ = MOD_LIST["evil"].__class__',
    "python_method": 'local _ = MOD_LIST["evil"].get_file',
    "python_set": 'MOD_LIST["evil"].name = "x"',
    "file_outside": 'assert(py_get_file(OUTSIDE .. "/secret.txt")).read()',
    "require_traversal": 'require("__evil__/../../outside/outside")',
    "source_lines_outside": 'assert(py_get_source_lines(OUTSIDE .. "/secret.txt", 1))',
    "has_file_forged_mod": 'assert(py_mod_has_file({is_archive = false, location = "/"}, "x/etc/hostname"))',
}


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


def test_mod_code_cannot_leave_the_data_stage_sandbox(tmp_path):
    game, mods, outside = tmp_path / "game", tmp_path / "mods", tmp_path / "outside"
    write(game / "core" / "info.json", info("core", "2.1.0", []))
    write(game / "core" / "lualib" / "util.lua", "")
    write(game / "core" / "lualib" / "dataloader.lua", "data = {raw = {}}")
    write(game / "base" / "info.json", info("base", "2.1.0", []))
    write(outside / "outside.lua", "OUTSIDE_LOADED = true")
    write(outside / "secret.txt", "secret")
    write(mods / "evil" / "info.json", info("evil", "0.0.1", ["base"]))
    lines = ["OUTSIDE = {!r}".format(str(outside)), "ESCAPED = {}"]
    for name, code in ESCAPES.items():
        lines.append(
            "if pcall(function() {} end) then table.insert(ESCAPED, {!r}) end".format(
                code, name
            )
        )
    lines.append('ALLOWED = load("return 1 + 1")() == 2 and debug.getinfo(1) ~= nil')
    write(mods / "evil" / "data.lua", "\n".join(lines))

    lua = run_data_lifecycle(game_path=str(game), mods_path=str(mods), owned_dlc=[])

    assert list(lua.globals().ESCAPED.values()) == []
    assert lua.globals().ALLOWED is True
    assert lua.globals().OUTSIDE_LOADED is None
    assert not (outside / "written.txt").exists()
