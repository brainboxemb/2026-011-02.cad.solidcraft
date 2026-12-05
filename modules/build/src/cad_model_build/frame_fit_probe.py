"""Focused S97 nested mirror ownership investigation; never merge."""
import argparse
import importlib.util
import json
from pathlib import Path
from .runtime import run

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--plan",type=Path,required=True)
    args=parser.parse_args()
    run(args.plan)
    source=Path("/workspace/models/subassemblies/hub75_display_frame_2panel/forge/reference-fit-probe.py")
    out=args.plan.parent/"frame-fit-oracle"
    out.mkdir(exist_ok=True)
    from .name_scope_verify import verify_nested_mirror_owner
    try:
        minimal=verify_nested_mirror_owner(args.plan.parent,source.parent)
    except Exception as exc:
        minimal=False
        print("MINIMAL OWNER DIAGNOSTIC "+json.dumps({"type":type(exc).__name__,"error":str(exc)}),flush=True)
    spec=importlib.util.spec_from_file_location("frame_fit_source",source)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    from .display_partial_verify import verify as verify_display
    failures=[]
    for patterned in (True,False):
        records=module.generate(out if patterned else out/"plain-reference",patterned=patterned)
        for family in records:
            try:
                verify_display(args.plan.parent,{family:records[family]},source.parent,full=True,patterned=patterned)
            except Exception as exc:
                failures.append({"family":family,"patterned":patterned,"type":type(exc).__name__,"error":str(exc)})
                print("FULL DISPLAY OWNER DIAGNOSTIC "+json.dumps(failures[-1]),flush=True)
    print("S97 MIRROR OWNER MATRIX "+json.dumps({"minimal":minimal,"full_failures":failures}),flush=True)
    assert minimal and not failures, "Strict owner/geometry qualification remains incomplete"

if __name__=="__main__":
    main()
