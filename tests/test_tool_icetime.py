import pytest


def test_tool_icetime(tool_fixture):
    from .edalize_tool_common import FILES

    files = FILES.copy()
    files.append({"name": "asc_file.asc", "file_type": "iceboxAscii"})

    tf = tool_fixture("icetime", files=files)

    tf.tool.configure()

    # The timing report is added to the output EDAM
    assert {"name": "asc_file.tim", "file_type": "report"} in tf.tool.edam["files"]


def test_tool_icetime_no_input(tool_fixture):
    with pytest.raises(RuntimeError) as e:
        tool_fixture("icetime", files=[])
    assert "No input file specified for icetime" in str(e.value)


def test_tool_icetime_multiple_inputs(tool_fixture):
    from .edalize_tool_common import FILES

    files = FILES.copy()
    files.append({"name": "asc_file.asc", "file_type": "iceboxAscii"})
    files.append({"name": "another_asc_file.asc", "file_type": "iceboxAscii"})

    with pytest.raises(RuntimeError) as e:
        tool_fixture("icetime", files=files)
    assert (
        "Icetime only supports one input file. Found asc_file.asc and another_asc_file.asc"
        in str(e.value)
    )


def test_tool_icetime_preserves_input_edam(tmp_path):
    from copy import deepcopy

    from edalize.tools.icepack import Icepack
    from edalize.tools.icetime import Icetime

    from .edalize_tool_common import get_edam

    asc = {"name": "routed.asc", "file_type": "iceboxAscii"}
    other = {"name": "constraints.pcf", "file_type": "PCF"}
    edam = get_edam("icetime", files=[asc, other])
    original = deepcopy(edam)
    for _ in range(2):
        timing = Icetime()
        timing.work_root = tmp_path
        timing.setup(edam)
        assert timing.edam["files"] == [
            other,
            {"name": "routed.tim", "file_type": "report"},
        ]
        assert edam == original

    packer = Icepack()
    packer.work_root = tmp_path
    packer.setup(edam)
    assert packer.edam["files"] == [
        other,
        {"name": "routed.bin", "file_type": "binary"},
    ]
    assert edam == original
