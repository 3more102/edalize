from __future__ import annotations

import pytest


def test_tool_xcelium(tool_fixture):

    tool_options = {
        "32bit": True,
        "timescale": "1ns/1ps",
        "xrun_options": ["some", "xrun", "options"],
    }

    tf = tool_fixture("xcelium", tool_options=tool_options)

    tf.tool.configure()
    tf.compare_config_files(
        [
            "xrun.f",
        ]
    )

    cmd, args, _ = tf.tool.run()
    assert cmd == "xrun"
    assert "-R" in args
    assert "-input" in args
    assert args[args.index("-input") + 1] == "tcl_file.tcl"
    assert "-sv_lib" in args
    assert args[args.index("-sv_lib") + 1] == "libdpi.so"


def test_tool_xcelium_minimal(tool_fixture):
    tf = tool_fixture("xcelium", tool_options={}, paramtypes=[], ref_subdir="minimal")

    tf.tool.configure()
    tf.compare_config_files(
        [
            "xrun.f",
        ]
    )

    cmd, args, _ = tf.tool.run()
    assert cmd == "xrun"
    assert "-R" in args
    assert "-input" in args
    assert args[args.index("-input") + 1] == "tcl_file.tcl"
    assert "-sv_lib" in args
    assert args[args.index("-sv_lib") + 1] == "libdpi.so"


@pytest.mark.parametrize("gui", (None, False, True))
def test_tool_xcelium_gui(tool_fixture, gui: bool | None) -> None:
    """Test if the Xcelium backend will add the ``-gui`` option."""
    tool_options = {}

    if gui is not None:
        tool_options["gui"] = gui

    tf = tool_fixture("xcelium", tool_options=tool_options, paramtypes=[])

    tf.tool.configure()
    command, args, _ = tf.tool.run()

    assert command == "xrun"

    if gui:
        assert "-gui" in args
    else:
        assert "-gui" not in args


@pytest.mark.parametrize("timescale", (None, "", "1ns/1ps", "10ps/1ps"))
def test_tool_xcelium_timescale(tool_fixture, tmp_path, timescale):
    options = {"timescale": timescale} if timescale is not None else {}
    tf = tool_fixture("xcelium", tool_options=options, has_makefile=False)
    tf.tool.configure()

    args = (tmp_path / "xrun.f").read_text().splitlines()
    assert args.count("-timescale") == int(bool(timescale))
    if timescale:
        assert args[args.index("-timescale") + 1] == timescale
