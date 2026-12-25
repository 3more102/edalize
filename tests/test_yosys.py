def test_symbiyosys(make_edalize_test):
    output_names = {
        "default_output_name": {
            "arch": "ice40",
        },
        "custom_output_name": {"arch": "ice40", "output_name": "test.json"},
    }

    for test_name, tool_options in output_names.items():
        tf = make_edalize_test(
            "yosys",
            param_types=["vlogdefine", "vlogparam"],
            tool_options=tool_options,
            ref_dir=test_name,
        )

        tf.backend.configure()
        tf.compare_files(["Makefile"])


def test_yosys_retains_untyped_files_for_following_tools(tmp_path):
    from edalize.edatool import get_edatool

    files = [
        {"name": "top.v", "file_type": "verilogSource"},
        {"name": "helper.sv", "file_type": "systemVerilogSource"},
        {"name": "custom.tcl", "file_type": "tclSource"},
        {"name": "untyped.txt", "core": "test:core:1"},
        {"name": "explicitly_unused.txt", "file_type": "user"},
    ]
    edam = {
        "name": "design",
        "toplevel": "top",
        "files": files,
        "tool_options": {"yosys": {"arch": "ice40"}},
    }
    backend = get_edatool("yosys")(edam=edam, work_root=str(tmp_path))
    backend.configure()

    script = (tmp_path / "edalize_yosys_procs.tcl").read_text()
    assert "read_verilog {top.v}" in script
    assert "read_verilog -sv {helper.sv}" in script
    assert "source {custom.tcl}" in script
    assert "untyped.txt" not in script
    assert "explicitly_unused.txt" not in script
    assert backend.edam["files"] == files[3:] + [
        {"name": "design.blif", "file_type": "blif"}
    ]
