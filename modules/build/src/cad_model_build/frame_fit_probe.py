"""Temporary diagnostic hook, never merge."""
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
    spec=importlib.util.spec_from_file_location("frame_fit_source",source)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    records=module.generate(args.plan.parent/"frame-fit-oracle")
    from .frame_native_verify import verify
    verify(args.plan.parent, records, source.parent, module.classify)
    from .display_partial_verify import verify as verify_display
    verify_display(args.plan.parent,records,source.parent)
    from .name_scope_verify import verify as verify_names
    verify_names(args.plan.parent,source.parent)
    from .name_scope_verify import verify_explicit_body_scope
    body_scope_ok=verify_explicit_body_scope(args.plan.parent,source.parent)
    assert body_scope_ok, "S97 #473 local body-name regression"
    print("FULL DISPLAY S97: named assemblies, exact original local body names",flush=True)
    verify_display(args.plan.parent,records,source.parent,full=True)
    out=args.plan.parent/"frame-fit-oracle"
    plain=module.generate(out/"plain-reference",patterned=False)
    verify_display(args.plan.parent,plain,source.parent,patterned=False)
    # A full plain display is not implied by the successful partial control.
    # Run both complete interfaces independently against the plain oracle;
    # all 33 native bodies must be observed on S97.
    verify_display(args.plan.parent,plain,source.parent,full=True,patterned=False)
    comparison={}
    for family in records:
        before=json.loads((out/f"{family}-display-partial-performance.json").read_text())
        after=json.loads((out/f"{family}-display-partial-plain-performance.json").read_text())
        assert before["patterned"] and not after["patterned"]
        assert after["total"]<before["total"],(before,after)
        comparison[family]={"patterned":before,"plain":after,
            "commands_removed":before["total"]-after["total"]}
    (out/"pattern-option-comparison.json").write_text(json.dumps(comparison,indent=2)+"\n")
    print("DISPLAY PATTERN OPTION COMPARISON "+json.dumps(comparison),flush=True)

if __name__=="__main__":
    main()
