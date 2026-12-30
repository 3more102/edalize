def test_tool_vivado(tool_fixture):
    tf = tool_fixture("vivado")

    name = "design"

    tf.tool.configure()
    tf.compare_config_files(
        [
            name + ".tcl",
            name + "_netlist.tcl",
            name + "_run.tcl",
            name + "_synth.tcl",
            name + "_pgm.tcl",
        ]
    )


def test_tool_vivado_tags(tool_fixture):
    from .edalize_tool_common import FILES

    files = FILES.copy()
    files.append(
        {"name": "testbench.v", "file_type": "verilogSource", "tags": "simulation"}
    )

    tf = tool_fixture("vivado", files=files, ref_subdir="tags")

    name = "design"

    tf.tool.configure()
    tf.compare_config_files(
        [
            name + ".tcl",
            name + "_netlist.tcl",
            name + "_run.tcl",
            name + "_synth.tcl",
            name + "_pgm.tcl",
        ]
    )


def test_setup_preserves_input_file_paths(tmp_path):
    from copy import deepcopy

    from edalize.tools.vivado import Vivado

    files = [
        {"name": "./rtl/./design.v", "file_type": "verilogSource"},
        {
            "name": "./rtl/./header.vh",
            "file_type": "verilogSource",
            "is_include_file": True,
        },
        {"name": "./sim/./tb.v", "file_type": "verilogSource", "tags": ["simulation"]},
        {"name": "./extras/./notes.txt", "file_type": "user"},
    ]
    edam = {"name": "design", "toplevel": "top", "files": files}
    before = deepcopy(edam)
    snapshots = []
    for name in ("first", "second"):
        directory = tmp_path / name
        directory.mkdir()
        tool = Vivado()
        tool.work_root = directory
        tool.setup(edam)
        tool.configure()
        tcl = (directory / "design.tcl").read_text()
        assert "read_verilog {rtl/design.v}" in tcl
        assert "read_verilog {sim/tb.v}" in tcl
        assert tool.edam["files"] == [
            {"name": "sim/tb.v", "file_type": "verilogSource", "tags": ["simulation"]},
            {"name": "extras/notes.txt", "file_type": "user"},
            {"name": "design.v", "file_type": "verilogSource"},
        ]
        assert edam == before
        snapshots.append(tcl)
    assert snapshots[0] == snapshots[1]
