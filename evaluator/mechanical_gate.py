"""Execute a locked USD mechanical gate through the isolated Isaac Lab MJWarp worker."""
import argparse
import json
import re
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from pxr import Usd, UsdPhysics
from scipy.spatial import ConvexHull
from exp51_geometry import ROOT, save_json
from exp51_overlap import check_sweep
from exp51_spec import first_wall, runtime_audit
from exp52_compile import inspect
from exp52_specs import digest, locked_spec
from run_exp51 import ENV, ISAAC_PY

CODES = {
    "COLLISION_BORE_SHRINK": "BORE_COLLISION_SHRINKAGE",
    "COLLISION_SLOT_SHRINK": "SLOT_COLLISION_SHRINKAGE",
    "SLOT_FLOOR_TUNNEL": "THIN_FLOOR_TUNNELING",
    "PASS_THROUGH_FLOOR": "THIN_FLOOR_TUNNELING",
    "VISUAL_SOLID_SELF_PENETRATION": "ARTICULATED_INTERPENETRATION",
}


def rigid_mass(stage, audit):
    root = stage.GetDefaultPrim().GetPath()
    measured = {}
    for role, (lo,hi) in audit.spec["mass_kg_by_role"].items():
        rel = audit.anchors.get(role)
        prim = stage.GetPrimAtPath(root.AppendPath(rel)) if rel else None
        mass = UsdPhysics.MassAPI(prim).GetMassAttr().Get() if prim and prim.HasAPI(UsdPhysics.MassAPI) else None
        measured[role] = float(mass) if mass is not None and np.isfinite(mass) else None
        if measured[role] is None or not lo<=mass<=hi:
            audit.fail("SPEC_MASS_VIOLATION",role,f"mass {mass} kg outside [{lo}, {hi}] kg")
    audit.visual["mass_kg_by_role"] = measured


def authored(stage,spec):
    a = inspect(stage,spec)
    rigid_mass(stage,a)
    if spec["kind"]=="peg" and a.visual.get("bore_mm"):
        delta = max(0.,(a.visual["bore_mm"][1]-spec["bore_mm"])*.5)
        a.visual["radial_bore_profile_oversize_mm"] = delta
        if delta > spec["radial_bore_chamfer_max_mm"]+1e-5:
            a.fail("SPEC_CHAMFER_VIOLATION","bore_profile",f"radial profile oversize {delta:.4f} mm")
    if spec["kind"]=="tray":
        for slot in a.anchors.get("slots",[]):
            a.check(f"slot_{int(slot['slot_mm'])}_length_mm",slot["clear_length_mm"] or 0.,
                    spec["slot_clear_length_mm"])
    for issue in a.issues:
        if issue["field"]=="friction":
            issue["code"]="SPEC_FRICTION_VIOLATION"
    return a


def effective(a, payload):
    runtime_audit(a,payload)
    kind = a.spec["kind"]
    if kind=="joint":
        if "error" not in a.physics:
            a.fail("RUNTIME_GEOMETRY_MISSING","imported_joint","Newton did not expose the authored DOF")
        return
    points = [np.asarray(h["vertices_world_m"]) for h in payload["hulls"] if h["body"]==a.anchors.get("fixture")]
    planes = [ConvexHull(v).equations for v in points if len(v)>=4 and np.linalg.matrix_rank(v-v.mean(axis=0),tol=1e-9)==3]
    if not planes:
        a.fail("RUNTIME_GEOMETRY_MISSING","fixture","Newton exposed no physical convex solids")
        return
    if kind=="peg":
        center = np.asarray(a.anchors["mouth_world"])
        theta = np.arange(720)*2*np.pi/720
        circle = np.column_stack((np.cos(theta),np.sin(theta),np.zeros(len(theta))))
        floors = first_wall(planes,center-[0,0,.00001],np.array([[0.,0.,-1.]]))
        physical_depth = float(floors[0]*1000+.01)
        a.physics["bore_floor_depth_mm"] = physical_depth if np.isfinite(physical_depth) else None
        if not np.isclose(physical_depth,a.spec["blind_depth_mm"],atol=a.tol,rtol=0):
            a.fail("BORE_COLLISION_DEPTH_MISMATCH","physical_blind_floor",f"depth {physical_depth:.4f} mm")
        mins,maxs = [],[]
        for d in (.25,1,3,5,10,15,17.75,19):
            rr = first_wall(planes,center-[0,0,d*.001],circle)*2000
            mins.append(float(rr.min()))
            maxs.append(float(rr.max()))
        a.physics["diameter_range_mm"] = [min(mins),max(maxs)] if np.isfinite(max(maxs)) else None
        if min(mins)<a.spec["bore_mm"]-a.tol:
            a.fail("BORE_COLLISION_SHRINKAGE","effective_bore",f"minimum diameter {min(mins):.4f} mm")
        if max(maxs)>a.spec["bore_mm"]+a.tol:
            a.fail("BORE_COLLISION_OVERSIZE","effective_bore",f"maximum diameter {max(maxs):.4f} mm")
    else:
        along = np.eye(3)[a.anchors["axis_long"]]
        across = np.eye(3)[1-a.anchors["axis_long"]]
        errors = []
        samples = []
        for slot in a.anchors["slots"]:
            w, l = slot["slot_mm"],slot["clear_length_mm"] or 0.
            center = np.asarray(slot["mouth_world"])
            widths, depths = [], []
            for position in (-.48*l,-.25*l,0,.25*l,.48*l):
                c = center+along*position*.001
                for depth in (.001,.006,.011):
                    widths.append(float(first_wall(planes,c-[0,0,depth],np.array([across,-across])).sum()*1000))
                depths.append(float(first_wall(planes,c-[0,0,.00001],np.array([[0.,0.,-1.]])).sum()*1000+.01))
            cap = float(first_wall(planes,center-[0,0,.006],np.array([along,-along])).sum()*1000)
            if min(widths)<w-a.tol:
                a.fail("SLOT_COLLISION_SHRINKAGE","effective_slot",f"{w:g} mm slot has minimum {min(widths):.4f} mm")
            if max(widths)>w+a.tol:
                a.fail("SLOT_COLLISION_OVERSIZE","effective_slot",f"{w:g} mm slot has maximum {max(widths):.4f} mm")
            if not np.allclose(depths,a.spec["slot_depth_mm"],atol=a.tol,rtol=0):
                a.fail("THIN_FLOOR_TUNNELING","collision_slot_floor",f"{w:g} mm slot floor depths {depths}")
            if not np.isclose(cap,a.spec["slot_clear_length_mm"],atol=a.tol,rtol=0):
                a.fail("SLOT_COLLISION_LENGTH_MISMATCH","collision_slot_ends",f"{w:g} mm slot length {cap:.4f} mm")
            errors.extend(slot["visual_width_mm"]-x for x in widths if np.isfinite(x))
            numbers = [min(widths),max(widths),*depths,cap]
            samples.append({"slot_mm":w,"width_range_mm":[x if np.isfinite(x) else None for x in numbers[:2]],
                            "floor_depths_mm":[x if np.isfinite(x) else None for x in depths],
                            "length_mm":cap if np.isfinite(cap) else None})
        if errors:
            a.physics["error"]=max(errors,key=abs)
        a.physics["spatial_samples"]=samples


def worker(asset,spec_path,static,out,kind,tool=None,injection=None,preview=None):
    out.mkdir(parents=True,exist_ok=True)
    path=out/"result.json"
    path.unlink(missing_ok=True)
    cmd=[ISAAC_PY,"-u",ROOT/"harness/exp51_newton.py","--case",spec_path.stem,
         "--gate-spec",spec_path,"--asset",asset,"--static",static,"--out",out,
         "--probe",kind,"--headless"]
    if tool:
        cmd+=["--tool",tool]
    if injection:
        save_json(out/"injection.json",injection)
        cmd+=["--injection",out/"injection.json"]
    if preview is not None:
        cmd+=["--diagnostic"]
        if preview >= 0:
            cmd+=["--preview-sample",str(preview),"--preview-samples","15","31","47"]
    t=time.monotonic()
    with (out/"worker.log").open("w") as f:
        try:
            cp=subprocess.run(cmd,env={**ENV,"OPENBLAS_NUM_THREADS":"1","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1"},
                              stdout=f,stderr=subprocess.STDOUT,timeout=300)
            info={"worker_returncode":cp.returncode}
        except subprocess.TimeoutExpired:
            info={"worker_returncode":None,"worker_timeout_s":300}
    result=json.loads(path.read_text()) if path.is_file() else {"success":False,"issue":"NO_WORKER_RESULT"}
    warnings=len(re.findall(r"(?:broadphase|contact|constraint)\s+(?:buffer\s+)?overflow",
                            (out/"worker.log").read_text(errors="replace"),re.I))
    if warnings:
        result.update(success=False,issue="CONTACT_BUFFER_OVERFLOW")
    result.update(info,worker_wall_s=time.monotonic()-t,contact_overflow_warnings=warnings)
    return result


def run(asset,spec_path,out,holdout=None,previews=False,jobs=2):
    begin=time.monotonic()
    out.mkdir(parents=True,exist_ok=True)
    asset,spec_path,out=[p.resolve() for p in (asset,spec_path,out)]
    diag={"compile":False,"spec_valid":False,"stable":False,"passed":False,"issues":[],"actions":{}}
    try:
        spec,sha=locked_spec(spec_path)
    except Exception as exc:
        diag["issues"].append({"code":"SPEC_HASH_VIOLATION","detail":str(exc)})
        save_json(out/"gate.json",diag)
        return diag
    diag.update(case_id=spec["case_id"],spec_sha256=sha,mode="holdout" if holdout is not None else "public")
    static=out/"static.json"
    try:
        stage=Usd.Stage.Open(str(asset))
        if not stage or not stage.GetDefaultPrim():
            raise ValueError("USD default prim missing")
        diag["compile"]=True
        aa=authored(stage,spec)
        diag["asset_sha256"]=digest(asset)
        save_json(static,dict(asset_sha256=diag["asset_sha256"],spec_sha256=sha,anchors=aa.anchors))
    except Exception as exc:
        diag["issues"].append({"code":"STATIC_AUDIT_FAILED","detail":f"{type(exc).__name__}: {exc}"})
        save_json(out/"gate.json",diag)
        return diag
    diag["visual"]=aa.visual
    diag["authored_spec_valid"]=not aa.issues
    static_dir=out/"settle"
    if not aa.anchors:
        diag["issues"]=aa.issues+[{"code":"MISSING_PROBE_ANCHORS"}]
        save_json(out/"gate.json",diag)
        return diag
    stable=worker(asset,spec_path,static,static_dir,"stable")
    save_json(static_dir/"result.json",stable)
    diag["settle"]=stable
    diag["stable"]=stable["success"]
    runtime=static_dir/"runtime_geometry.json"
    try:
        payload=json.loads(runtime.read_text())
        if payload["asset_sha256"]!=diag["asset_sha256"]:
            raise ValueError("runtime USD digest mismatch")
        effective(aa,payload)
    except Exception as exc:
        aa.fail("RUNTIME_GEOMETRY_AUDIT_ERROR","runtime",str(exc))
    diag["physics"]=aa.physics
    diag["spec_valid"]=not aa.issues
    diag["issues"]=aa.issues
    if not stable["success"]:
        diag["issues"].append({"code":stable["issue"],"field":"settle"})
    if stable.get("final_speed_m_s",0)>=.001:
        diag["issues"].append({"code":"SETTLE_VELOCITY_HIGH","measured_m_s":stable["final_speed_m_s"],"limit_m_s":.001})
    if stable.get("max_penetration_mm",0)>=1.:
        diag["issues"].append({"code":"SETTLE_PENETRATION_HIGH","measured_mm":stable["max_penetration_mm"],"limit_mm":1.})
    kind=spec["kind"]
    action_names=list(spec["gauges"])+list(spec["instrument_slot_mm"]) if kind=="tray" else [kind]
    scenarios=[{}] if holdout is None else holdout
    trajectories=[(action,i) for action in action_names for i in range(len(scenarios))]

    def one(task):
        action,i=task
        p=out/"actions"/action/f"run_{i}"
        shot = (35 if kind=="joint" else -1) if previews and i==0 and action in ("peg","joint","bar_16","hook","cylinder") else None
        result=worker(asset,spec_path,static,p,kind,action if kind=="tray" else None,
                      scenarios[i].get(action),shot)
        if kind=="joint":
            overlap=check_sweep(asset,aa.anchors,p/"body_sweep.npz")
            result["independent_overlap_audit"]=overlap
            if overlap["status"]!="PASS":
                result.update(success=False,issue=overlap["issue"])
            if i and holdout is not None:
                displacement=result.get("initial_joint",{})
                if not displacement or abs(displacement["first_step"]-displacement["start"])<.5*abs(displacement["requested_delta"]):
                    result.update(success=False,issue="HOLDOUT_INITIAL_STATE_NOT_APPLIED")
        save_json(p/"result.json",result)
        return action,i,result

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for name,index,result in pool.map(one,trajectories):
            diag["actions"].setdefault(name,[]).append(result)
            if not result["success"]:
                diag["issues"].append(dict(code=result.get("issue"),field=name,run=index))
    for item in diag["issues"]:
        item["code"]=CODES.get(item["code"],item["code"])
    diag["trajectory_pass"]=[all(values[i]["success"] for values in diag["actions"].values()) for i in range(len(scenarios))]
    diag["action_ok"]=all(diag["trajectory_pass"])
    diag["passed"]=diag["spec_valid"] and diag["stable"] and diag["action_ok"]
    diag["gate_wall_s"]=time.monotonic()-begin
    save_json(out/"gate.json",diag)
    return diag


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("asset",type=Path);p.add_argument("spec",type=Path)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--jobs",type=int,default=2)
    args=p.parse_args()
    result=run(args.asset,args.spec,args.out,jobs=args.jobs)
    print(json.dumps({"passed":result["passed"],"diagnostics":str(args.out/"gate.json")}))
    return 0 if result["passed"] else 1


if __name__=="__main__":
    raise SystemExit(main())
