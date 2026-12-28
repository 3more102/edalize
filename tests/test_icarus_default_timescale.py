import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from edalize.icarus import Icarus as LegacyIcarus
from edalize.tools.icarus import Icarus as FlowIcarus

def configure(kind, directory, scale, source_names):
    options={} if scale is None else {"timescale":scale}
    edam={"name":"design","toplevel":"top","tool_options":{"icarus":options},
          "files":[{"name":p,"file_type":"verilogSource"} for p in source_names]}
    if kind=="legacy":
        backend=LegacyIcarus(edam=edam,work_root=str(directory))
    else:
        backend=FlowIcarus(); backend.work_root=str(directory); backend.setup(edam)
    backend.configure()
    return (directory/"design.scr").read_text().splitlines()

class TimescaleTests(unittest.TestCase):
    def test_fallback_command_file_both_backends(self):
        for kind in ("legacy","flow"):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as d:
                p=Path(d)
                self.assertEqual(configure(kind,p,"1ns/1ps",["dep.v","top.v"]),
                                 ["+timescale+1ns/1ps","dep.v","top.v"])
                self.assertFalse((p/"timescale.v").exists())
    def test_no_option_unchanged_both_backends(self):
        for kind in ("legacy","flow"):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as d:
                p=Path(d)
                self.assertEqual(configure(kind,p,None,["dep.v","top.v"]),["dep.v","top.v"])
                self.assertFalse((p/"timescale.v").exists())
    def test_source_named_timescale_untouched(self):
        for kind in ("legacy","flow"):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as d:
                p=Path(d)
                original=b"module user_source; endmodule\n"
                (p/"timescale.v").write_bytes(original)
                self.assertEqual(configure(kind,p,"10ns/1ps",["timescale.v","top.v"]),
                                 ["+timescale+10ns/1ps","timescale.v","top.v"])
                self.assertEqual((p/"timescale.v").read_bytes(),original)
    @unittest.skipUnless(shutil.which("iverilog") and shutil.which("vvp"),"real Icarus unavailable")
    def test_real_compiler_resetall_and_local_override(self):
        for kind in ("legacy","flow"):
            for local,expected in (("", "7 ns"),("`timescale 10ns/1ns\n","70 ns")):
                with self.subTest(kind=kind,local=local), tempfile.TemporaryDirectory() as d:
                    p=Path(d)
                    (p/"dep.v").write_text("module dep; endmodule\n`resetall\n")
                    (p/"top.v").write_text(local+'module top; initial begin $timeformat(-9,0," ns",0); #7 $display("%0t",$realtime); $finish; end endmodule\n')
                    configure(kind,p,"1ns/1ps",["dep.v","top.v"])
                    subprocess.run(["iverilog","-stop","-c","design.scr","-o","design"],cwd=d,check=True,timeout=10,capture_output=True)
                    result=subprocess.run(["vvp","design"],cwd=d,check=True,timeout=10,capture_output=True,text=True)
                    self.assertEqual(result.stdout.strip().splitlines()[0],expected)
if __name__=="__main__": unittest.main(verbosity=2)
