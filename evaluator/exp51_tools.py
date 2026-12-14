"""Unscaled native i4h mesh adapters and independently defined tray test gauges."""
from pathlib import Path
import hashlib

import numpy as np
import trimesh
from pxr import Gf,Usd,UsdGeom,UsdPhysics,Vt
from exp51_geometry import GEOM_TYPES,ROOT,rgba_mesh

SOURCE_IDS={"forceps":"dvrk_400006.usdc","scissors":"dvrk_400179.usdc","hook":"dvrk_400183.usdc"}


def triangulated(stage,path,mesh,purpose,color,collide=False):
    geom=UsdGeom.Mesh.Define(stage,path)
    geom.CreatePointsAttr(Vt.Vec3fArray.FromNumpy(np.asarray(mesh.vertices,dtype=np.float32)))
    geom.CreateFaceVertexCountsAttr(Vt.IntArray.FromNumpy(np.full(len(mesh.faces),3,dtype=np.int32)))
    geom.CreateFaceVertexIndicesAttr(Vt.IntArray.FromNumpy(np.asarray(mesh.faces,dtype=np.int32).reshape(-1)))
    geom.CreateExtentAttr([Gf.Vec3f(*p) for p in mesh.bounds])
    geom.CreateSubdivisionSchemeAttr("none")
    geom.CreatePurposeAttr(purpose)
    geom.CreateDisplayColorAttr([Gf.Vec3f(*color)])
    if collide:
        UsdPhysics.CollisionAPI.Apply(geom.GetPrim())
        UsdPhysics.MeshCollisionAPI.Apply(geom.GetPrim()).CreateApproximationAttr("convexHull")


def source_pieces(name,spec):
    if name=="cylinder":
        gauge=spec["gauges"][name]
        mesh=trimesh.creation.cylinder(radius=gauge["diameter_mm"]*.0005,height=gauge["length_mm"]*.001,sections=96)
        # The source fixture orientation has its long dimension in column zero.
        mesh.vertices=np.asarray(mesh.vertices)[:,[2,0,1]]
        return [mesh],gauge["slot_mm"],{"gauge":gauge,"scale_factor":1.0}
    if name.startswith("bar_"):
        gauge=spec["gauges"][name]
        xyz=[gauge[k]*.001 for k in ("length_mm","width_mm","height_mm")]
        return [trimesh.creation.box(extents=xyz)],gauge["slot_mm"],{"gauge":gauge,"scale_factor":1.0}
    p=ROOT.parent/"i4h-physics-simulation/numerical_sim/data/instruments/dvrk"/SOURCE_IDS[name]
    stage=Usd.Stage.Open(str(p))
    cache=UsdGeom.XformCache()
    meshes=[rgba_mesh(prim,cache) for prim in stage.Traverse() if prim.GetTypeName() in GEOM_TYPES]
    if not meshes:
        raise ValueError(f"no tool geometry in {p}")
    units=UsdGeom.GetStageMetersPerUnit(stage)
    verts=np.concatenate([v.vertices for v in meshes])
    along=int(np.argmax(np.ptp(verts,axis=0)))
    axes=(along,*[a for a in range(3) if a!=along])
    for m in meshes:
        m.vertices=m.vertices[:,axes]*units
    return meshes,spec["instrument_slot_mm"][name],{"source":str(p),"sha256":hashlib.sha256(p.read_bytes()).hexdigest(),
       "source_meters_per_unit":units,"scale_factor":1.0,"collision":"one convex hull per original rigid mesh, fixed source jaw pose"}


def make_probe(args,anchors,shift):
    pieces,wanted,provenance=source_pieces(args.tool,args.spec)
    locked = args.spec.get("source_tool_bounds",{}).get(args.tool)
    if locked and locked["source_sha256"]!=provenance.get("sha256"):
        raise ValueError("i4h probe source hash differs from locked calibration")
    slot=next((s for s in anchors["slots"] if s["slot_mm"]==wanted),None)
    if slot is None:
        raise ValueError(f"no measurable {wanted} mm slot for {args.tool}")
    along=anchors["axis_long"]; across=1-along
    order=(0,1,2) if along==0 else (1,0,2)
    for m in pieces:
        m.vertices=m.vertices[:,order]
    vertices=np.concatenate([m.vertices for m in pieces])
    center=vertices.mean(axis=0)
    center[:2]=(vertices.max(axis=0)[:2]+vertices.min(axis=0)[:2])*.5
    center[2]=vertices.min(axis=0)[2]
    vertices=vertices-center
    extents=np.ptp(vertices,axis=0)
    # Do not resize tools to make a tray test pass.
    injection = getattr(args,"injection",{})
    yaw=np.deg2rad(injection.get("yaw_deg",args.perturb*.6))
    rot=np.array([[np.cos(yaw),-np.sin(yaw),0],[np.sin(yaw),np.cos(yaw),0],[0,0,1]])
    origin=np.array(slot["mouth_world"])+np.array(shift)
    origin[2]+=.003
    origin[across]+=injection.get("cross_mm",args.perturb*.35)*.001
    origin[along]+=injection.get("along_mm",0)*.001
    pos=args.out/"probe_only.usdc"
    stage=Usd.Stage.CreateNew(str(pos))
    UsdGeom.SetStageUpAxis(stage,"Z");UsdGeom.SetStageMetersPerUnit(stage,1)
    root=UsdGeom.Xform.Define(stage,"/Probe")
    stage.SetDefaultPrim(root.GetPrim())
    body=UsdGeom.Xform.Define(stage,"/Probe/Body")
    body.AddTranslateOp().Set(Gf.Vec3d(*origin))
    UsdPhysics.RigidBodyAPI.Apply(body.GetPrim())
    volume=float(np.prod(np.maximum(extents,.001)))*.35
    UsdPhysics.MassAPI.Apply(body.GetPrim()).CreateMassAttr(max(.01,volume*7800))
    posed=[]
    for i,m in enumerate(pieces):
        m.vertices=(m.vertices-center)@rot.T
        posed.extend(m.vertices.tolist())
        triangulated(stage,f"/Probe/Body/Visual_{i}",m,"default",(.86,.69,.35))
        triangulated(stage,f"/Probe/Body/Collision_{i}",m,"guide",(.75,.75,.75),collide=True)
    stage.GetRootLayer().Save()
    geom=dict(length_mm=float(extents[along]*1000),cross_width_mm=float(extents[across]*1000),
              height_mm=float(extents[2]*1000),slot_visual_length_mm=slot["clear_length_mm"],
              slot_visual_width_mm=slot["visual_width_mm"])
    mismatch=(geom["cross_width_mm"]>geom["slot_visual_width_mm"]+.2 or
               (geom["slot_visual_length_mm"] is not None and geom["length_mm"]>geom["slot_visual_length_mm"]+.2))
    return dict(slot=slot,usd=str(pos),local_vertices_m=posed,
                geometric_mismatch=bool(mismatch),provenance={**provenance,**geom})

