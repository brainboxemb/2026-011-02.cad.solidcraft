"""Independent fixed cabinet panel grid geometry, presentation, and save/reopen."""
from dataclasses import asdict
import hashlib
import json
import math
from pathlib import Path
from .snapshot_batch import SnapshotBatch, query, reset_document

BASE=Path("/workspace")
SOURCES={
    "models/components/hub75_panel/basic/scpf/model.py":"21d32246eae97d5bd67afed871748fd2e00ab130",
    "models/assemblies/hub75_wood_frame/scpf/assemblies/hub75_panels.py":"6cb0ff0e51e8f79f306b9f3bc22ca5bc923a55a9",
    "models/assemblies/hub75-display2/scpf/assemblies/hub75_panels.py":"6cb0ff0e51e8f79f306b9f3bc22ca5bc923a55a9",
    "models/assemblies/hub75_wood_frame/scpf/model.py":"dd374c317ad12aac7a9ee991e318f6b25f65c3d0",
    "models/assemblies/hub75-display2/scpf/model.py":"19623f0587d89e9227ca43b46623c247e83d09c6",
}


def near(a,b,tol=1e-7):
    return math.isclose(a,b,abs_tol=tol,rel_tol=0)


def verify(root,source):
    out=root/"panel-detail-oracle"
    for path,blob in SOURCES.items():
        raw=(BASE/path).read_bytes()
        assert hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()==blob,path
    # Derived directly from pinned source default dimensions, not model imports.
    volume=159.7*14.5*319.71
    with SnapshotBatch(root) as batch:
        engine,backend=batch.session("build")
        for version,z in (("v1",33.145),("v2",115.145)):
            reset_document(engine,backend)
            result=engine.execute(engine.load_file_model(source.with_name(f"cabinet_{version}_probe.py")))
            assert not result.simulated
            assert len([c for c in result.created_components if c.bodies])==1
            assert len(result.created_occurrences)==4
            def check(stage):
                mass=query(backend,"assembly.mass_properties",{"every_placement":True})
                rows=[o for o in mass["occurrences"] if o["bodies"]]
                bodies=sorted(engine.measure(),key=lambda b:b.minimum)
                assert len(rows)==len(bodies)==5 and len({o["component"] for o in rows})==1
                for x,b in zip((-320,-160,0,160,320),bodies,strict=True):
                    assert b.closed and near(b.volume_mm3,volume,.05)
                    assert all(near(a,c,.0001) for a,c in zip(b.minimum,(x-79.85,25,z),strict=True)),b
                    assert all(near(a,c,.0001) for a,c in zip(b.maximum,(x+79.85,39.5,z+319.71),strict=True)),b
                for o in rows:
                    (b,)=o["bodies"]
                    assert b["closed"] and near(b["volume_mm3"],volume,.05)
                    assert b["material"]=="LED panel envelope" and near(b["density_g_cm3"],1.2)
                    assert near(b["mass_kg"],volume*1.2/1e6)
                material=query(backend,"material.inspect",{"material":"LED panel envelope"})
                assert material["appearance"]["color"].upper()=="#242B32",material
                (out/f"cabinet-{version}-{stage}.json").write_text(json.dumps({
                    "mass":mass,"bodies":[asdict(b) for b in bodies],"material":material,
                    "source_git_blobs":SOURCES},indent=2)+"\n")
                return sorted(json.dumps({k:o.get(k) for k in ("occurrence","component","name","path","frame")},
                                         sort_keys=True) for o in rows)
            before=check("before")
            saved=out/f"cabinet-{version}-panel-envelope.sc"
            engine.save(saved)
            reset_document(engine,backend)
            query(backend,"doc.open",{"path":str(saved.resolve())})
            assert check("reopened")==before
            params=query(backend,"parameters.list",{"filter":"user"})
            assert not params["parameters"] and not params["cycles"],params
            interference=query(backend,"inspect.interference",{"budget_s":120})
            assert not interference["unchecked"] and not interference["budget_exceeded"] and not interference["interferences"]
            (out/f"cabinet-{version}-interference.json").write_text(json.dumps(interference,indent=2)+"\n")
            query(backend,"file.export_step",{"path":str((out/f"cabinet-{version}-panel-envelope.step").resolve())})
            batch.snapshot(out/f"cabinet-{version}-panel-envelope.png",
                {"target":[0,32.25,z+159.855],"yaw":-.4,"pitch":.2,"distance":920,"fov":0})
            print("CABINET PANEL ENVELOPE QUALIFIED "+json.dumps({"version":version,"placements":5,
                "definitions":1,"volume_mm3":volume,"mass_kg":volume*1.2/1e6,
                "bounds":[[-399.85,25,z],[399.85,39.5,z+319.71]],
                "unchecked":interference["unchecked"]}),flush=True)
