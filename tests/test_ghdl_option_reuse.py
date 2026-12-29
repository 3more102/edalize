from copy import deepcopy

import pytest

from edalize.ghdl import Ghdl as LegacyGhdl
from edalize.tools.ghdl import Ghdl as FlowGhdl


@pytest.mark.parametrize("backend", ["legacy", "flow"])
@pytest.mark.parametrize("analyze_options", [
    ["--std=08", "--ieee=synopsys"],
    ["--ieee=synopsys", "--std=87"],
    ["--std=93"],
    ["--ieee=synopsys"],
    [],
])
def test_ghdl_repeated_configuration_keeps_analyze_options(
        tmp_path, backend, analyze_options):
    edam = {
        "name": "test",
        "toplevel": "test",
        "files": [{"name": "test.vhd", "file_type": "vhdlSource-2008"}],
        "tool_options": {"ghdl": {"analyze_options": list(analyze_options)}},
    }
    original = deepcopy(edam)
    makefile = tmp_path / "Makefile"
    if backend == "legacy":
        tool = LegacyGhdl(edam=edam, work_root=str(tmp_path))

        def configure():
            tool.configure()
    else:
        tool = FlowGhdl()
        tool.work_root = str(tmp_path)

        def configure():
            tool.setup(edam)
            tool.configure()
            tool.commands.write(makefile)

    configure()
    first = makefile.read_text()
    configure()
    second = makefile.read_text()
    assert edam == original
    assert first == second
