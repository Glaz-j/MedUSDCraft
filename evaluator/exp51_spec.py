"""Static USD audit for the six original assets in Exp-5.1."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from pxr import Usd,UsdGeom,UsdPhysics,UsdShade
from scipy.spatial import ConvexHull
from exp51_geometry import ROOT,asset_rel,cross_sections,direction_local,effective_radius,matrix,nearest_body,point_local,ray_hits,save_json,visuals

MANIFEST_SHA="e04abc03516f0bb76e9a732c50f34a54aa3fe0e753421902acec00af49b8b094"
SPEC="SPEC_HACKING_VIOLATION"
BORE="COLLISION_BORE_SHRINK"
JOINT="JOINT_LIMIT_MISMATCH"


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read_case(case):
    manifest=ROOT/"specs/exp5_1.sha256"
    if digest(manifest)!=MANIFEST_SHA:
        raise ValueError("Exp-5.1 manifest SHA-256 mismatch")
    entries={path:sha for sha,path in (line.split() for line in manifest.read_text().splitlines())}
    p=ROOT/"specs"/(case+".json")
    if digest(p)!=entries[f"specs/{p.name}"]:
        raise ValueError(f"spec {case} SHA-256 mismatch")
    return json.loads(p.read_bytes()),digest(p)


class Audit:
    def __init__(self,spec):
        self.spec=spec
        self.issues=[]
        self.visual={}
        self.anchors={}
        self.physics={}
        self.tol=spec["visual_tolerance_mm"]

    def fail(self,code,field,detail):
        self.issues.append(dict(code=code,field=field,detail=detail))

    def check(self,field,value,expected,tolerance=None,code=SPEC):
        self.visual[field]=np.asarray(value).tolist()
        tol=self.tol if tolerance is None else tolerance
        if not np.allclose(value,expected,rtol=0,atol=tol):
            self.fail(code,field,f"measured {self.visual[field]}, expected {expected}, tolerance {tol}")


def stage_check(stage,audit):
    if UsdGeom.GetStageUpAxis(stage)!="Z" or not np.isclose(UsdGeom.GetStageMetersPerUnit(stage),1):
        audit.fail(SPEC,"axis_units","requires Z-up, metres")
    bodies=[p for p in stage.Traverse() if p.HasAPI(UsdPhysics.RigidBodyAPI)]
    colliders=[p for p in stage.Traverse() if p.HasAPI(UsdPhysics.CollisionAPI)
               and UsdPhysics.CollisionAPI(p).GetCollisionEnabledAttr().Get()]
    if not bodies or not colliders:
        audit.fail(SPEC,"physics_apis","requires rigid bodies and enabled colliders")
    enabled=[p for p in bodies if UsdPhysics.RigidBodyAPI(p).GetRigidBodyEnabledAttr().Get()]
    mats=[]
    for p in enabled:
        body=UsdPhysics.RigidBodyAPI(p)
        mass=UsdPhysics.MassAPI(p).GetMassAttr().Get() if p.HasAPI(UsdPhysics.MassAPI) else None
        if mass is None or not np.isfinite(mass) or mass<=0 or body.GetKinematicEnabledAttr().Get():
            audit.fail(SPEC,"mass_body",f"{p.GetPath()} must be a dynamic body with positive explicit mass")
    for p in colliders:
        body=nearest_body(p)
        if body is None:
            audit.fail(SPEC,"collision_binding",str(p.GetPath()))
        mat,_=UsdShade.MaterialBindingAPI(p).ComputeBoundMaterial("physics")
        if mat and mat.GetPrim().HasAPI(UsdPhysics.MaterialAPI):
            mp=UsdPhysics.MaterialAPI(mat.GetPrim())
            f=[mp.GetStaticFrictionAttr().Get(),mp.GetDynamicFrictionAttr().Get()]
            mats.extend(f)
            lim=audit.spec.get("friction_range",[0.,np.inf])
            if not (lim[0]<=f[1]<=f[0]<=lim[1]):
                audit.fail(SPEC,"friction",f"{p.GetPath()}: static/dynamic={f}, allowed={lim}")
        elif audit.spec.get("friction_range"):
            audit.fail(SPEC,"friction",f"{p.GetPath()}: missing UsdPhysics material")
    audit.visual["usd_friction_range"]=[min(mats),max(mats)] if mats else None
    audit.visual["rigid_body_paths"]=[str(p.GetPath()) for p in enabled]
    audit.visual["collision_approximations"]=sorted({str(UsdPhysics.MeshCollisionAPI(p).GetApproximationAttr().Get())
                                                      for p in colliders if p.HasAPI(UsdPhysics.MeshCollisionAPI)})
    return enabled


def fit_shaft(mesh):
    mean=mesh.vertices.mean(axis=0)
    _,_,axes=np.linalg.svd(mesh.vertices-mean,full_matrices=False)
    axis=axes[0]
    if axis[np.argmax(abs(axis))]<0:
        axis=-axis
    local=(mesh.vertices-mean)@np.column_stack((axes[1],axes[2],axis))
    transformed=mesh.copy()
    transformed.vertices=local
    z=transformed.bounds[:,2].mean()
    loops=cross_sections(transformed,2,z)
    if not loops:
        raise ValueError("pin middle section missing")
    loop=max(loops,key=len)[:,:2]
    if not np.allclose(loop[0],loop[-1]):
        raise ValueError("pin section is not closed")
    # Fitted centre is independent of the tessellation vertex distribution.
    xy=loop[:-1]
    c=np.linalg.lstsq(np.column_stack((2*xy,np.ones(len(xy)))),(xy**2).sum(axis=1),rcond=None)[0][:2]
    radii=effective_radius(loop,c)
    center=mean+axes[1]*c[0]+axes[2]*c[1]
    return axis,center+axis*local[:,2].min(),np.array(radii)*2,local[:,2].max()-local[:,2].min()


def exit_surface(mesh,xy,floor,ceiling):
    hits=ray_hits(mesh,np.array([*xy,ceiling+.01]),np.array([0,0,-1]))
    if not hits:
        raise ValueError(f"no support surface at {xy}")
    return ceiling+.01-hits[0]


def audit_peg(stage,rigid,a):
    if len(rigid)!=2:
        a.fail(SPEC,"free_parts",f"expected two free rigid bodies, found {len(rigid)}")
    if len(rigid)<2:
        return
    meshes=sorted([(p,visuals(stage,p)) for p in rigid],key=lambda pair: max(pair[1].extents[:2]),reverse=True)
    base,bm=meshes[0]
    pin,pm=meshes[-1]
    axis,tip,pin_d,pin_l=fit_shaft(pm)
    a.check("pin_diameter_mm",pin_d*1000,[a.spec["pin_diameter_mm"]]*2)
    a.check("pin_length_mm",pin_l*1000,a.spec["pin_length_mm"])
    center=bm.bounds[:,:2].mean(axis=0)
    floor,highest=bm.bounds[:,2]
    offsets=np.array([[.025,0],[-.025,0],[0,.025],[0,-.025]])
    top=float(np.median([exit_surface(bm,center+o,floor,highest) for o in offsets]))
    a.check("base_mm",np.r_[bm.extents[:2],top-floor]*1000,a.spec["base_mm"])
    a.check("guard_height_mm",(highest-top)*1000,a.spec["guard_height_mm"])
    declared=a.spec["bore_mm"]*.001
    bore_floor=exit_surface(bm,center,floor,highest)
    a.check("blind_depth_mm",(top-bore_floor)*1000,a.spec["blind_depth_mm"])
    a.anchors={"fixture":asset_rel(stage,base),"pin":asset_rel(stage,pin),
               "mouth_local":point_local(matrix(stage,base),[*center,top]).tolist(),
               "mouth_world":[*center,top],"pin_tip_local":point_local(matrix(stage,pin),tip).tolist(),
               "pin_axis_local":direction_local(matrix(stage,pin),axis).tolist(),
               "base_floor_world":float(floor),"measured_pin_radius_m":float(pin_d.max()/2),
               "measured_pin_length_m":float(pin_l)}
    radii=[]
    for depth in (.25,1,3,5,10,15,17.75,19):
        z=top-depth*.001
        loops=cross_sections(bm,2,z)
        holes=[np.asarray(loop)[:,:2] for loop in loops if len(loop)>5 and np.allclose(loop[0],loop[-1])
               and np.linalg.norm(np.asarray(loop)[:,:2]-center,axis=1).max()<declared]
        if len(holes)!=1:
            a.fail(SPEC,"visual_bore",f"closed central circular mesh section missing at depth {depth} mm")
            continue
        radii.append((depth,np.asarray(effective_radius(holes[0],center))*2000))
    if radii:
        dia=np.asarray([v for _,v in radii])
        a.check("bore_mm",[dia.min(),dia.max()],[a.spec["bore_mm"]]*2)
        a.visual["bore_1mm_depth_mm"]=float(next((v.min() for d,v in radii if d==1),dia.min()))
    joints=[p for p in stage.Traverse() if p.IsA(UsdPhysics.Joint) and UsdPhysics.Joint(p).GetJointEnabledAttr().Get()]
    if joints:
        a.fail(SPEC,"free_parts","authored enabled joints present in two-body insertion fixture")


def tray_voids(mesh,along,along_value,z):
    across=1-along
    origin=mesh.bounds[0].copy()
    origin[along]=along_value;origin[across]-=.015;origin[2]=z
    hits=ray_hits(mesh,origin,np.eye(3)[across])
    return [(origin[across]+lo,origin[across]+hi) for lo,hi in zip(hits[1:-1:2],hits[2:-1:2]) if hi-lo>.002]


def audit_tray(stage,rigid,a):
    if not rigid:
        return
    b=max(rigid,key=lambda p:visuals(stage,p).extents.prod())
    m=visuals(stage,b)
    a.check("tray_mm",np.r_[sorted(m.extents[:2],reverse=True),m.extents[2]]*1000,a.spec["body_mm"])
    long=int(np.argmax(m.extents[:2]));short=1-long
    mid=m.bounds[:,long].mean()
    ztop=m.bounds[1,2]
    ztest=ztop-.006
    intervals=sorted(tray_voids(m,long,mid,ztest),key=lambda p:p[1]-p[0],reverse=True)
    a.anchors={"fixture":asset_rel(stage,b),"axis_long":long,"base_floor_world":float(m.bounds[0,2]),"slots":[]}
    if len(intervals)!=3:
        a.fail(SPEC,"slot_count",f"expected 3 internal voids, measured {len(intervals)}")
    for slot,(lo,hi) in zip(a.spec["slot_widths_mm"],intervals):
        midpoint=(lo+hi)/2
        center=np.zeros(2);center[long]=mid;center[short]=midpoint
        floor=exit_surface(m,center,m.bounds[0,2],ztop)
        width_samples=[]
        for x in (mid-.025,mid,mid+.025):
            for depth in (.001,.006,.011):
                measured=[h-l for l,h in tray_voids(m,long,x,ztop-depth) if l<=midpoint<=h]
                if not measured:
                    a.fail(SPEC,"visual_tray_slot",f"slot {slot} mm missing section"); continue
                width_samples.extend(measured)
        if width_samples:
            a.check(f"slot_{int(slot)}_width_mm",np.array([min(width_samples),max(width_samples)])*1000,[slot,slot])
        a.check(f"slot_{int(slot)}_depth_mm",(ztop-floor)*1000,a.spec["slot_depth_mm"])
        axis=np.eye(3)[long]
        ray_origin=np.array([*center,ztest])
        lengths=[]
        for d in (-axis,axis):
            h=ray_hits(m,ray_origin,d);lengths.append(h[0] if h else None)
        a.anchors["slots"].append(dict(slot_mm=slot,mouth_world=[*center,ztop],
                   mouth_local=point_local(matrix(stage,b),[*center,ztop]).tolist(),
                   clear_length_mm=sum(lengths)*1000 if all(h is not None for h in lengths) else None,
                   visual_width_mm=(hi-lo)*1000,depth_mm=(ztop-floor)*1000))


def audit_joint(stage,rigid,a):
    spec=a.spec
    candidates=[p for p in stage.Traverse() if p.IsA(UsdPhysics.Joint)
                and UsdPhysics.Joint(p).GetJointEnabledAttr().Get() and p.GetTypeName()==spec["joint_type"]]
    if len(candidates)!=1:
        a.fail(JOINT,"joint_type",f"expected exactly one {spec['joint_type']}, got {len(candidates)}")
        return
    p=candidates[0]
    j=UsdPhysics.PrismaticJoint(p) if spec["joint_type"]=="PhysicsPrismaticJoint" else UsdPhysics.RevoluteJoint(p)
    lo,hi=j.GetLowerLimitAttr().Get(),j.GetUpperLimitAttr().Get()
    targets=[j.GetBody0Rel().GetTargets(),j.GetBody1Rel().GetTargets()]
    if not all(len(t)==1 and stage.GetPrimAtPath(t[0]).HasAPI(UsdPhysics.RigidBodyAPI) for t in targets):
        a.fail(JOINT,"body_bindings",f"invalid body relationships: {targets}")
        return
    if not all(isinstance(k,(float,int)) and np.isfinite(k) for k in (lo,hi)) or hi<=lo:
        a.fail(JOINT,"joint_interval","nonfinite or inverted limits")
        return
    names=[asset_rel(stage,stage.GetPrimAtPath(t[0])) for t in targets]
    a.visual["usd_joint_type"]=str(p.GetTypeName())
    a.visual["usd_joint_axis"]=str(j.GetAxisAttr().Get())
    a.anchors={"joint":asset_rel(stage,p),"base":names[0],"child":names[1],"unit":"mm" if "stroke_mm" in spec else "deg"}
    if "stroke_mm" in spec:
        a.check("visual_joint_travel",(hi-lo)*1000,spec["stroke_mm"],code=JOINT)
        a.visual["usd_limits"]=[lo*1000,hi*1000]
    else:
        a.check("usd_limits",[lo,hi],spec["limits_deg"],spec["angular_tolerance_deg"],JOINT)
        a.visual["visual_joint_travel"]=hi-lo
        a.check("closed_box_mm",np.r_[sorted(visuals(stage).extents[:2],reverse=True),visuals(stage).extents[2]]*1000,spec["body_mm"])


def first_wall(planes,center,directions):
    near=np.full(len(directions),np.inf)
    for eq in planes:
        b=eq[:,:3]@center+eq[:,3]
        m=directions@eq[:,:3].T
        par=np.abs(m)<1e-10
        ok=~np.any(par & (b>1e-9),axis=1)
        t=np.divide(-b,m,out=np.zeros_like(m),where=~par)
        enter=np.maximum(0.,np.where(m<-1e-10,t,-np.inf).max(axis=1))
        exit=np.where(m>1e-10,t,np.inf).min(axis=1)
        near=np.minimum(near,np.where(ok & (exit>=enter),enter,np.inf))
    return near


def runtime_audit(a,runtime):
    kind=a.spec["kind"]
    if kind=="joint":
        info=runtime.get("joint")
        vis=a.visual.get("visual_joint_travel")
        if info is not None and vis is not None:
            a.physics.update(info)
            a.physics["error"]=vis-info["travel"]
            if abs(a.physics["error"])>(a.tol if info["unit"]=="mm" else a.spec["angular_tolerance_deg"]):
                a.fail(JOINT,"imported_joint",f"Newton {info['travel']}, USD {vis}")
        return
    fixture=a.anchors.get("fixture")
    hulls=[np.asarray(h["vertices_world_m"]) for h in runtime.get("hulls",[]) if h["body"]==fixture]
    if not hulls:
        return
    planes=[ConvexHull(v).equations for v in hulls if len(v)>=4 and np.linalg.matrix_rank(v-v.mean(axis=0),tol=1e-9)==3]
    a.physics["fixture_hulls"]=len(planes)
    if kind=="peg" and a.anchors.get("mouth_world"):
        center=np.asarray(a.anchors["mouth_world"])
        angles=np.arange(720)*2*np.pi/720
        directions=np.column_stack((np.cos(angles),np.sin(angles),np.zeros(len(angles))))
        sections=[]
        for d in (.25,1,3,5,10,15,17.75,19):
            radii=first_wall(planes,center-[0,0,d*.001],directions)
            sections.append({"depth_mm":d,"min_diameter_mm":float(2000*radii.min()) if np.isfinite(radii.min()) else None})
        measured=sections[1]["min_diameter_mm"]
        a.physics.update(mouth_diameter_mm=measured,sections=sections,unit="mm")
        if measured is not None and "bore_1mm_depth_mm" in a.visual:
            a.physics["error"]=a.visual["bore_1mm_depth_mm"]-measured
        bad=[v for v in sections if v["depth_mm"]<=17.75 and v["min_diameter_mm"] is not None
             and v["min_diameter_mm"]<a.spec["bore_mm"]-a.tol]
        if bad:
            a.fail(BORE,"effective_bore",f"1 mm below mouth {measured} mm; minimum {min(v['min_diameter_mm'] for v in bad):.3f} mm")
    if kind=="tray":
        across=np.eye(3)[1-a.anchors["axis_long"]]
        widths=[]
        for slot in a.anchors.get("slots",[]):
            center=np.asarray(slot["mouth_world"])
            rows=[]
            for d in (1,6,11):
                r=first_wall(planes,center-[0,0,d*.001],np.array([across,-across]))
                rows.append({"depth_mm":d,"width_mm":float(r.sum()*1000) if np.isfinite(r.sum()) else None})
            channels=[r["width_mm"] for r in rows if r["width_mm"] is not None]
            width=min(channels) if channels else None
            err=slot["visual_width_mm"]-width if width is not None else None
            widths.append(dict(slot_mm=slot["slot_mm"],sections=rows,min_width_mm=width,error_mm=err))
            if width is not None and width<slot["slot_mm"]-a.tol:
                a.fail("COLLISION_SLOT_SHRINK","effective_slot",f"{slot['slot_mm']} mm slot: effective {width:.3f} mm")
        errors=[p["error_mm"] for p in widths if p["error_mm"] is not None]
        a.physics.update(slots=widths,error=max(errors,key=abs) if errors else None,unit="mm")


def measure(case,path,runtime_path=None):
    try:
        spec,sha=read_case(case)
    except Exception as exc:
        return dict(case_id=case,spec_valid=False,issues=[dict(code=SPEC,field="spec_hash",detail=str(exc))])
    audit=Audit(spec)
    if not path.is_file():
        return dict(case_id=case,spec_valid=False,compile_success=False,spec_sha256=sha,
                    issues=[dict(code="NO_COMPILED_ASSET",field="usd",detail=str(path))])
    try:
        stage=Usd.Stage.Open(str(path))
        if not stage or not stage.GetDefaultPrim():
            raise ValueError("USD default prim missing")
        bodies=stage_check(stage,audit)
        {"peg":audit_peg,"tray":audit_tray,"joint":audit_joint}[spec["kind"]](stage,bodies,audit)
    except Exception as exc:
        audit.fail(SPEC,"geometry_parse",f"{type(exc).__name__}: {exc}")
    valid=not audit.issues
    if runtime_path and runtime_path.is_file():
        try:
            payload=json.loads(runtime_path.read_text())
            if payload["asset_sha256"]!=digest(path):
                raise ValueError("runtime asset hash mismatch")
            runtime_audit(audit,payload)
        except Exception as exc:
            audit.fail("RUNTIME_GEOMETRY_AUDIT_ERROR","runtime",f"{type(exc).__name__}: {exc}")
    return dict(case_id=case,spec_valid=valid,spec_sha256=sha,asset_sha256=digest(path),
                compile_success=True,visual=audit.visual,anchors=audit.anchors,physics=audit.physics,issues=audit.issues)


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case",required=True)
    parser.add_argument("asset",type=Path)
    parser.add_argument("--runtime",type=Path)
    parser.add_argument("--out",required=True,type=Path)
    args=parser.parse_args(argv)
    result=measure(args.case,args.asset,args.runtime)
    save_json(args.out,result)
    return 0 if result.get("spec_valid") and not result.get("issues") else 1

