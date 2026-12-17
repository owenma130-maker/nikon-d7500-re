import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.app.cmd.disassemble.DisassembleCommand;
import ghidra.app.cmd.function.CreateFunctionCmd;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Function;
import java.io.FileWriter;
import java.io.PrintWriter;

public class DecompileAt2 extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        String out = args[0];
        PrintWriter w = new PrintWriter(new FileWriter(out));
        DecompInterface d = new DecompInterface();
        d.openProgram(currentProgram);
        for (int i = 1; i < args.length; i++) {
            long a = Long.decode(args[i]);
            Address addr = currentProgram.getAddressFactory().getDefaultAddressSpace().getAddress(a);
            Function f = currentProgram.getFunctionManager().getFunctionAt(addr);
            if (f == null) {
                w.println("// ---- " + args[i] + " : creating function ----");
                DisassembleCommand dc = new DisassembleCommand(addr, null, true);
                dc.applyTo(currentProgram, monitor);
                CreateFunctionCmd cf = new CreateFunctionCmd(addr);
                cf.applyTo(currentProgram, monitor);
                f = currentProgram.getFunctionManager().getFunctionAt(addr);
            }
            w.println("// ---- requested " + args[i] + " ----");
            if (f == null) {
                w.println("// still no function");
                continue;
            }
            DecompileResults r = d.decompileFunction(f, 90, monitor);
            w.println(r.getDecompiledFunction() != null ? r.getDecompiledFunction().getC() : "// decompile failed");
        }
        w.close();
        println("DECOMPILED2 done -> " + out);
    }
}
