import subprocess
import pytest
from edalize.tools.verilator import Verilator


@pytest.mark.parametrize("mode", ["none", "cc", "binary", "lint-only"])
def test_flow_verilator_compilation_mode(tmp_path, mode):
    edam = {"name": "design", "toplevel": "top",
            "files": [{"name": "top.sv", "file_type": "systemVerilogSource"}],
            "tool_options": {"verilator": {"mode": mode}}}
    tool = Verilator()
    tool.work_root = str(tmp_path)
    tool.setup(edam)
    tool.commands.write(tmp_path / "Makefile")
    tool.configure()
    (tmp_path / "top.sv").write_text("module top; endmodule\n")
    generated = (tmp_path / "design.vc").read_text()
    makefile = (tmp_path / "Makefile").read_text()
    if mode == "none":
        assert "--none" not in generated
        assert "verilator -f" not in makefile
        result = subprocess.run(["make", "-n"], cwd=tmp_path, text=True,
                                capture_output=True, check=True)
        assert "verilator -f" not in result.stdout
        assert tool.run()[0] == "./Vtop"
    else:
        assert f"--{mode}\n" in generated
        assert "verilator -f design.vc" in makefile
