"""Temporary diagnostic hook, never merge."""
import argparse
import importlib.util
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
    verify_display(args.plan.parent,records,source.parent,full=True)

if __name__=="__main__":
    main()
