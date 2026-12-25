def test_tool_ghdl(tool_fixture):
    tool_options = {
        "analyze_options": ["some", "analyze_options"],
        "run_options": ["a", "few", "run_options"],
    }

    tf = tool_fixture("ghdl", tool_options=tool_options)

    tf.tool.configure()

    tf.tool.run()


def test_tool_ghdl_std_override(tool_fixture):
    tool_options = {
        "analyze_options": ["--std=93", "--ieee=synopsys"],
    }

    tf = tool_fixture("ghdl", tool_options=tool_options, ref_subdir="stdoverride")

    tf.tool.configure()


def test_tool_ghdl_verilog(tool_fixture):
    tool_options = {"mode": "verilog"}

    tf = tool_fixture("ghdl", tool_options=tool_options, ref_subdir="verilog")

    tf.tool.configure()


def test_tool_ghdl_toplevel_library(tool_fixture):
    tf = tool_fixture("ghdl", toplevel="libx.vhdl_lfile", ref_subdir="toplib")

    tf.tool.configure()


def test_tool_ghdl_make_only_options(tool_fixture):
    coverage = ["-Wc,-fprofile-arcs", "-Wc,-ftest-coverage", "-Wl,-lgcov"]
    tf = tool_fixture(
        "ghdl",
        tool_options={"analyze_options": ["--ieee=synopsys"], "make_options": coverage},
        has_makefile=False,
    )
    recipes = (tf.tool.work_root / "Makefile").read_text().splitlines()
    import_lines = [line for line in recipes if "ghdl -i " in line]
    make_lines = [line for line in recipes if "ghdl -m " in line]
    run_lines = [line for line in recipes if "ghdl -r " in line]
    assert import_lines and make_lines and run_lines
    for option in coverage:
        assert all(option in line for line in make_lines)
        assert all(option not in line for line in import_lines + run_lines)
    assert all("--ieee=synopsys" in line for line in import_lines + make_lines)
