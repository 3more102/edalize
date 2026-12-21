# Licensed under the 2-Clause BSD License, see LICENSE for details.
# SPDX-License-Identifier: BSD-2-Clause

import pytest

from edalize.flows.sim import Sim


@pytest.mark.parametrize("tops", [["top1", "top2"], "  top1\t  top2  ", "top1 top2"])
def test_icarus_flow_multitop_configuration(tmp_path, tops):
    edam = {
        "name": "design",
        "toplevel": tops,
        "parameters": {
            "WIDTH": {"datatype": "int", "paramtype": "vlogparam", "default": 9}
        },
        "flow_options": {"tool": "icarus"},
    }
    Sim(edam, str(tmp_path)).configure()
    assert (tmp_path / "design.scr").read_text().splitlines() == [
        "+parameter+top1.WIDTH=9",
        "+parameter+top2.WIDTH=9",
    ]
    assert "iverilog -stop1 -stop2 -c design.scr" in (tmp_path / "Makefile").read_text()
