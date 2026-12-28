import os
import shutil
import subprocess

import pytest


def test_tool_nextpnr_noarch(tool_fixture):
    with pytest.raises(RuntimeError) as e:
        tool_fixture("nextpnr")
    assert "nextpnr requires tool option 'arch'" in str(e.value)


def test_tool_nextpnr_wrongarch(tool_fixture):
    tool_options = {"arch": "wrong"}
    with pytest.raises(RuntimeError) as e:
        tool_fixture("nextpnr", tool_options=tool_options)
    assert "Invalid arch. Allowed options are " in str(e.value)


def test_tool_nextpnr_minimal(tool_fixture):
    tool_options = {"arch": "ice40"}

    tf = tool_fixture("nextpnr", tool_options=tool_options, ref_subdir="minimal")

    tf.tool.configure()


def test_tool_nextpnr_ecp5(tool_fixture):
    tool_options = {"arch": "ecp5"}
    tf = tool_fixture("nextpnr", tool_options=tool_options, ref_subdir="ecp5")
    tf.tool.configure()


def test_tool_nextpnr_gowin(tool_fixture):
    tool_options = {"arch": "gowin", "device": "GW1N-LV1QN48C6/I5"}
    tf = tool_fixture("nextpnr", tool_options=tool_options, ref_subdir="himbaechel")
    tf.tool.configure()


def test_tool_nextpnr_gowin_family(tool_fixture):
    tool_options = {
        "arch": "gowin",
        "device": "GW1NR-LV9QN88PC6/I5",
        "device_family": "GW1N-9C",
    }
    tf = tool_fixture(
        "nextpnr", tool_options=tool_options, ref_subdir="himbaechel-family"
    )
    tf.tool.configure()


@pytest.mark.parametrize(
    "arch,device,tool,target,constraints",
    [
        ("ice40", None, "ice40", "design.asc", [("pins/main.pcf", "PCF")]),
        ("ecp5", None, "ecp5", "design.config", [("pins/main.lpf", "LPF")]),
        ("gowin", "GW1N-LV1QN48C6/I5", "himbaechel", "design.routed.json",
         [("pins/main.cst", "CST"), ("timing/main.sdc", "SDC")]),
        ("xilinx", None, "xilinx", "design.fasm",
         [("chips/db.bin", "chipdb"), ("pins/a.xdc", "xdc"), ("pins/b.xdc", "xdc")]),
    ],
)
def test_tool_nextpnr_incremental_constraints(
    tool_fixture, tmp_path, arch, device, tool, target, constraints
):
    """A changed constraint must trigger the actual generated Make rule."""
    if shutil.which("make") is None:
        pytest.skip("GNU make is required")

    files = [("design.json", "jsonNetlist"), ("note.txt", "user")] + constraints
    for name, _ in files:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("synthetic input\n")
        os.utime(path, (10, 10))

    options = {"arch": arch}
    if device:
        options["device"] = device
    tool_fixture(
        "nextpnr", tool_options=options,
        files=[{"name": name, "file_type": kind} for name, kind in files],
        has_makefile=False,
    )

    # Stub only the external nextpnr process. The Makefile is generated and
    # evaluated by the real Edalize tool and GNU make, respectively.
    mock_bin = tmp_path / "bin"
    mock_bin.mkdir()
    stub = mock_bin / ("nextpnr-" + tool)
    stub.write_text("#!/bin/sh\nprintf 'invoked\\n' >> calls.log\ntouch " + target + "\n")
    stub.chmod(0o755)
    env = dict(os.environ)
    env["PATH"] = str(mock_bin) + os.pathsep + env["PATH"]
    calls = tmp_path / "calls.log"

    def make():
        subprocess.run(["make", target], cwd=tmp_path, env=env, check=True, capture_output=True)
        return len(calls.read_text().splitlines())

    assert make() == 1
    assert make() == 1  # unchanged inputs
    os.utime(tmp_path / target, (20, 20))
    os.utime(tmp_path / "note.txt", (21, 21))
    assert make() == 1  # unrelated input
    count = 1
    for name in ["design.json"] + [name for name, _ in constraints]:
        # Normalize mtimes between builds; avoid clock-resolution sleeps.
        for name2, _ in files:
            os.utime(tmp_path / name2, (10, 10))
        os.utime(tmp_path / target, (20, 20))
        os.utime(tmp_path / name, (21, 21))
        count += 1
        assert make() == count, name
        assert make() == count
