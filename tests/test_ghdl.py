import os


def test_ghdl_01(make_edalize_test):
    tf = make_edalize_test(
        "ghdl",
        ref_dir="test01",
        param_types=["generic"],
        tool_options={
            "analyze_options": ["some", "analyze_options"],
            "run_options": ["a", "few", "run_options"],
        },
    )

    for vhdl_file in ["vhdl_file.vhd", "vhdl_lfile", "vhdl2008_file"]:
        with open(os.path.join(tf.work_root, vhdl_file), "a"):
            os.utime(os.path.join(tf.work_root, vhdl_file), None)

    tf.backend.configure()

    tf.compare_files(["Makefile"])

    tf.backend.build()
    tf.compare_files(["analyze.cmd"])

    tf.backend.run()
    tf.compare_files(["elab-run.cmd"])


LOCAL_FILES = [
    {"name": "vhdl_file.vhd", "file_type": "vhdlSource"},
    {"name": "vhdl_lfile", "file_type": "vhdlSource", "logical_name": "libx"},
]


# Test 02 - no vhdl version specified
def test_ghdl_02(make_edalize_test):
    tf = make_edalize_test(
        "ghdl",
        ref_dir="test02",
        test_name="test_ghdl_02",
        param_types=["generic"],
        files=LOCAL_FILES,
        tool_options={
            "analyze_options": ["some", "analyze_options"],
            "run_options": ["a", "few", "run_options"],
        },
    )

    for vhdl_file in ["vhdl_file.vhd", "vhdl_lfile", "vhdl2008_file"]:
        with open(os.path.join(tf.work_root, vhdl_file), "a"):
            os.utime(os.path.join(tf.work_root, vhdl_file), None)

    tf.backend.configure()

    tf.compare_files(["Makefile"])

    tf.backend.build()
    tf.compare_files(["analyze.cmd"])

    tf.backend.run()
    tf.compare_files(["elab-run.cmd"])


# Test 03 - vhdl Version override
def test_ghdl_03(make_edalize_test):
    tf = make_edalize_test(
        "ghdl",
        ref_dir="test03",
        test_name="test_ghdl_03",
        param_types=["generic"],
        files=LOCAL_FILES,
        tool_options={
            "analyze_options": ["--std=08", "--ieee=synopsys"],
            "run_options": ["a", "few", "run_options"],
        },
    )

    for vhdl_file in ["vhdl_file.vhd", "vhdl_lfile", "vhdl2008_file"]:
        with open(os.path.join(tf.work_root, vhdl_file), "a"):
            os.utime(os.path.join(tf.work_root, vhdl_file), None)

    tf.backend.configure()

    tf.compare_files(["Makefile"])

    tf.backend.build()
    tf.compare_files(["analyze.cmd"])

    tf.backend.run()
    tf.compare_files(["elab-run.cmd"])


# Test 04 - Top level includes library
def test_ghdl_04(make_edalize_test):
    tf = make_edalize_test(
        "ghdl",
        ref_dir="test04",
        param_types=["generic"],
        tool_options={
            "analyze_options": ["some", "analyze_options"],
            "run_options": ["a", "few", "run_options"],
        },
        toplevel="libx.vhdl_lfile",
    )

    for vhdl_file in ["vhdl_file.vhd", "vhdl_lfile", "vhdl2008_file"]:
        with open(os.path.join(tf.work_root, vhdl_file), "a"):
            os.utime(os.path.join(tf.work_root, vhdl_file), None)

    tf.backend.configure()

    tf.compare_files(["Makefile"])

    tf.backend.build()
    tf.compare_files(["analyze.cmd"])

    tf.backend.run()
    tf.compare_files(["elab-run.cmd"])


def test_ghdl_make_only_options(make_edalize_test):
    coverage = ["-Wc,-fprofile-arcs", "-Wc,-ftest-coverage", "-Wl,-lgcov"]
    tf = make_edalize_test(
        "ghdl",
        ref_dir="test01",
        files=LOCAL_FILES,
        tool_options={"analyze_options": ["--ieee=synopsys"], "make_options": coverage},
    )
    for source in LOCAL_FILES:
        with open(os.path.join(tf.work_root, source["name"]), "a"):
            pass
    tf.backend.configure()
    tf.backend.build()
    tf.backend.run()
    with open(os.path.join(tf.work_root, "analyze.cmd")) as f:
        imports = f.read()
    with open(os.path.join(tf.work_root, "elab-run.cmd")) as f:
        commands = f.read().splitlines()
    make_lines = [line for line in commands if line.startswith("-m ")]
    run_lines = [line for line in commands if line.startswith("-r ")]
    assert make_lines and run_lines
    for option in coverage:
        assert option not in imports
        assert all(option in line for line in make_lines)
        assert all(option not in line for line in run_lines)
    assert "--ieee=synopsys" in imports
    assert all("--ieee=synopsys" in line for line in make_lines)
