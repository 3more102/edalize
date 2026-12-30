import pytest
from edalize.ghdl import Ghdl as Legacy
from edalize.tools.ghdl import Ghdl as Flow


@pytest.mark.parametrize("flow", [False, True])
@pytest.mark.parametrize("standard,object_version", [("93c", "93"), ("93", "93"), ("08", "08")])
def test_standard_override_preserves_suffix(tmp_path, flow, standard, object_version):
    arg = "--std=" + standard
    edam = {"name": "design", "toplevel": "top",
            "files": [{"name": "top.vhd", "file_type": "vhdlSource-2008"}],
            "tool_options": {"ghdl": {"analyze_options": [arg, "--ieee=synopsys"]}}}
    if flow:
        tool = Flow()
        tool.work_root = str(tmp_path)
        tool.setup(edam)
        tool.commands.write(tmp_path / "Makefile")
    else:
        Legacy(edam=edam, work_root=str(tmp_path)).configure()
    makefile = (tmp_path / "Makefile").read_text()
    assert f"obj{object_version}.cf" in makefile
    if flow:
        lines = [line for line in makefile.splitlines() if " ghdl " in line]
        assert len(lines) == 3
        assert all(arg in line.split() for line in lines)
    else:
        assert f"STD = {arg}\n" in makefile
