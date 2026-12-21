def test_tool_sv2v(tool_fixture):
    tool_options = {
        "sv2v_options": ["some", "sv2v", "options"],
    }

    tf = tool_fixture("sv2v", tool_options=tool_options)

    tf.tool.configure()

    # The converted file is added to the output EDAM
    assert {"name": "design.v", "file_type": "verilogSource"} in tf.tool.edam["files"]


def test_tool_sv2v_minimal(tool_fixture):
    tf = tool_fixture("sv2v", ref_subdir="minimal")

    tf.tool.configure()


def test_sv2v_tracks_header_as_make_dependency(tmp_path):
    from edalize.tools.sv2v import Sv2v

    tool = Sv2v()
    tool.work_root = tmp_path
    tool.setup(
        {
            "name": "design",
            "files": [
                {"name": "logic.sv", "file_type": "systemVerilogSource"},
                {
                    "name": "include/constants.svh",
                    "file_type": "systemVerilogSource",
                    "is_include_file": True,
                },
                {"name": "preserve.v", "file_type": "verilogSource"},
            ],
        }
    )
    rule = tool.commands.commands[0]
    assert "include/constants.svh" in rule.depends
    assert "-Iinclude" in rule.commands[0]
    assert "include/constants.svh" not in rule.commands[0]
    assert tool.edam["files"] == [
        {"name": "preserve.v", "file_type": "verilogSource"},
        {"name": "design.v", "file_type": "verilogSource"},
    ]


def test_sv2v_rebuilds_when_only_header_changes(tmp_path):
    import os
    import shutil
    import subprocess
    import time

    import pytest

    from edalize.tools.sv2v import Sv2v

    if not shutil.which("make") or not shutil.which("sv2v"):
        pytest.skip("native sv2v and make are required")
    (tmp_path / "include").mkdir()
    header = tmp_path / "include" / "constants.svh"
    (tmp_path / "logic.sv").write_text(
        '`include "constants.svh"\n'
        'module uut(output logic [7:0] dout);\n'
        'assign dout = `TEST_VALUE;\n'
        'endmodule\n'
    )
    header.write_text("`define TEST_VALUE 8'h5a\n")
    initial_time = time.time() - 10
    os.utime(header, (initial_time,) * 2)
    os.utime(tmp_path / "logic.sv", (initial_time,) * 2)
    tool = Sv2v()
    tool.work_root = tmp_path
    tool.setup(
        {
            "name": "design",
            "files": [
                {"name": "logic.sv", "file_type": "systemVerilogSource"},
                {
                    "name": "include/constants.svh",
                    "file_type": "systemVerilogSource",
                    "is_include_file": True,
                },
            ],
        }
    )
    tool.commands.write(tmp_path / "Makefile")
    subprocess.run(["make"], cwd=tmp_path, check=True, capture_output=True)
    output = tmp_path / "design.v"
    before = output.read_text()
    assert "8'h5a" in before.lower()
    header.write_text("`define TEST_VALUE 8'ha5\n")
    # Make the edit visible even on filesystems with coarse timestamp resolution.
    os.utime(output, (time.time() - 4,) * 2)
    subprocess.run(["make"], cwd=tmp_path, check=True, capture_output=True)
    after = output.read_text().lower()
    assert "8'ha5" in after
    assert "8'h5a" not in after
