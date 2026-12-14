"""Deterministic functional geometry and collider compilation for Newton."""
import argparse
import math
from pathlib import Path

import numpy as np
import trimesh
from pxr import Gf, Sdf, Usd, UsdGeom, UsdPhysics, UsdShade, Vt
from scipy.spatial.transform import Rotation

from exp51_geometry import matrix, nearest_body, rgba_mesh, visuals
from exp51_spec import Audit, audit_joint, audit_peg, audit_tray, stage_check
from exp51_tools import triangulated
from exp52_specs import locked_spec

MM = .001


def inspect(stage, spec):
    a = Audit(spec)
    bodies = stage_check(stage, a)
    {"peg": audit_peg, "tray": audit_tray, "joint": audit_joint}[spec["kind"]](stage, bodies, a)
    return a


def material(prim):
    mat, _ = UsdShade.MaterialBindingAPI(prim).ComputeBoundMaterial("physics")
    return mat if mat else None


def clamp_friction(stage, spec):
    lo, hi = spec["friction_range"]
    for p in list(stage.Traverse()):
        if p.HasAPI(UsdPhysics.MaterialAPI):
            m = UsdPhysics.MaterialAPI(p)
            d = float(np.clip(m.GetDynamicFrictionAttr().Get(), lo, hi))
            s = float(np.clip(m.GetStaticFrictionAttr().Get(), d, hi))
            m.CreateDynamicFrictionAttr(d).Set(d)
            m.CreateStaticFrictionAttr(s).Set(s)


def branch(stage, body):
    old = [p for p in stage.Traverse() if p.HasAPI(UsdPhysics.CollisionAPI) and nearest_body(p) == body]
    inherited = next((m for p in old if (m := material(p))), None)
    for p in old:
        UsdPhysics.CollisionAPI(p).CreateCollisionEnabledAttr(False).Set(False)
    target = body.GetPath().AppendChild("MechanicalColliders")
    UsdGeom.Scope.Define(stage, target)
    return target, inherited


def contact(prim, mat):
    prim.CreateAttribute("mjc:priority", Sdf.ValueTypeNames.Int).Set(1)
    prim.CreateAttribute("mjc:solref", Sdf.ValueTypeNames.DoubleArray).Set(Vt.DoubleArray([.0026, 1.]))
    prim.CreateAttribute("mjc:solimp", Sdf.ValueTypeNames.DoubleArray).Set(Vt.DoubleArray([.95, .99, .0004, .5, 2.]))
    UsdGeom.Imageable(prim).CreatePurposeAttr("guide")
    UsdPhysics.CollisionAPI.Apply(prim).CreateCollisionEnabledAttr(True)
    if mat:
        UsdShade.MaterialBindingAPI.Apply(prim).Bind(mat, materialPurpose="physics")


def box(stage, path, body, low, high, mat):
    low, high = np.asarray(low), np.asarray(high)
    if np.any(high-low <= 1e-8):
        return
    prim = UsdGeom.Cube.Define(stage, path)
    prim.CreateSizeAttr(1.)
    tx = np.eye(4)
    tx[:3, :3] = np.diag(high-low)
    tx[3, :3] = (high+low)/2
    tx = tx @ np.linalg.inv(matrix(stage, body))
    UsdGeom.Xformable(prim).MakeMatrixXform().Set(Gf.Matrix4d(tx.tolist()))
    contact(prim.GetPrim(), mat)


def prism(stage, path, body, xy, floor, top, mat):
    pts = np.asarray([[x, y, z] for z in (floor, top) for x, y in xy])
    inv = np.linalg.inv(matrix(stage, body))
    pts = pts @ inv[:3,:3]+inv[3,:3]
    solid = trimesh.convex.convex_hull(pts)
    triangulated(stage, path, solid, "guide", (.45,.64,.72), collide=True)
    contact(stage.GetPrimAtPath(path), mat)


def remap_mesh(stage, body, deform):
    cache = UsdGeom.XformCache()
    for p in stage.Traverse():
        if not p.IsA(UsdGeom.Mesh) or nearest_body(p) != body or p.HasAPI(UsdPhysics.CollisionAPI):
            continue
        geom = UsdGeom.Mesh(p)
        x = np.asarray(cache.GetLocalToWorldTransform(p))
        local = np.asarray(geom.GetPointsAttr().Get(), dtype=float)
        updated = deform(local@x[:3,:3]+x[3,:3])
        inv = np.linalg.inv(x)
        local = updated@inv[:3,:3]+inv[3,:3]
        geom.GetPointsAttr().Set(Vt.Vec3fArray.FromNumpy(np.asarray(local,dtype=np.float32)))
        geom.CreateExtentAttr().Set([Gf.Vec3f(*local.min(axis=0)), Gf.Vec3f(*local.max(axis=0))])
        if geom.GetNormalsAttr().HasAuthoredValueOpinion():
            geom.GetNormalsAttr().Block()


def bore(stage, spec, audit, clamp_visual):
    root = stage.GetDefaultPrim().GetPath()
    base = stage.GetPrimAtPath(root.AppendPath(audit.anchors["fixture"]))
    pin = stage.GetPrimAtPath(root.AppendPath(audit.anchors["pin"]))
    cx, cy, top = audit.anchors["mouth_world"]
    r = spec["bore_mm"]*MM/2
    low, high = visuals(stage,base).bounds
    floor = top-spec["blind_depth_mm"]*MM
    guard = np.asarray([p for p in visuals(stage,base).vertices if p[2] > top+.001])
    # Keep the original guard span and its measured top.
    rail_lo = guard.min(axis=0)
    rail_hi = guard.max(axis=0)
    rail_lo[2] = top
    if clamp_visual:
        def clamp_bevel(points):
            radial = points[:,:2]-[cx,cy]
            radius = np.linalg.norm(radial,axis=1)
            max_r = r+spec["radial_bore_chamfer_max_mm"]*MM*.99
            mask = (radius > max_r) & (radius < r+.002) & (points[:,2] > top-.002) & (points[:,2] < top+.0001)
            points[mask,:2] = radial[mask] * (max_r/radius[mask,None])+[cx,cy]
            return points
        remap_mesh(stage,base,clamp_bevel)

    bpath,bmat = branch(stage,base)
    box(stage,bpath.AppendChild("BlindFloor"),base,low,[*high[:2],floor],bmat)
    box(stage,bpath.AppendChild("Guard"),base,rail_lo,rail_hi,bmat)
    n = 32
    circ = r/math.cos(math.pi/n)
    center = np.array([cx,cy])
    sectors = []
    for i in range(n):
        theta = i*2*math.pi/n
        unit = np.array([math.cos(theta),math.sin(theta)])
        side = np.where(unit >= 0, high[:2]-center, low[:2]-center)
        distance = np.min(np.divide(side,unit,out=np.full(2,np.inf),where=np.abs(unit)>1e-12))
        sectors.append((center+unit*circ,center+unit*distance))
    for i,(inner_a,outer_a) in enumerate(sectors):
        inner_b,outer_b = sectors[(i+1)%n]
        prism(stage,bpath.AppendChild(f"Wall{i:02}"),base,(inner_a,outer_a,outer_b,inner_b),floor,top,bmat)

    ppath,pmat = branch(stage,pin)
    shaft = UsdGeom.Cylinder.Define(stage,ppath.AppendChild("Shaft"))
    length = spec["pin_length_mm"]*MM
    shaft.CreateHeightAttr(length)
    shaft.CreateRadiusAttr(spec["pin_diameter_mm"]*MM/2)
    shaft.CreateAxisAttr("Z")
    axis = np.asarray(audit.anchors["pin_axis_local"])
    rot = Rotation.align_vectors([axis],[[0,0,1]])[0].as_matrix()
    tx = np.eye(4)
    tx[:3,:3] = rot.T
    tx[3,:3] = np.asarray(audit.anchors["pin_tip_local"])+axis*length/2
    UsdGeom.Xformable(shaft).MakeMatrixXform().Set(Gf.Matrix4d(tx.tolist()))
    contact(shaft.GetPrim(),pmat)


def channels(stage,spec,audit):
    body = stage.GetPrimAtPath(stage.GetDefaultPrim().GetPath().AppendPath(audit.anchors["fixture"]))
    axis = audit.anchors["axis_long"]
    cross = 1-axis
    bounds = visuals(stage,body).bounds
    middle = bounds[:,axis].mean()
    outer = spec["body_mm"][0]*MM/2
    inner = spec["slot_clear_length_mm"]*MM/2
    slots = audit.anchors["slots"]
    if len(slots)!=3 or not all(p["clear_length_mm"] for p in slots):
        raise ValueError("three measurable blind channels required")
    old_inner = float(np.median([p["clear_length_mm"] for p in slots]))*MM/2
    old_outer = (bounds[1,axis]-bounds[0,axis])/2
    if not (np.isclose(old_inner,inner,atol=1e-6) and np.isclose(old_outer,outer,atol=1e-6)):
        def reframe(points):
            x = points[:,axis]-middle
            points[:,axis] = middle+np.sign(x)*np.interp(abs(x),[0,old_inner,old_outer],[0,inner,outer])
            return points
        remap_mesh(stage,body,reframe)
    target,mat = branch(stage,body)
    top = bounds[1,2]
    floor = top-spec["slot_depth_mm"]*MM
    lows,highs = bounds.copy()
    lows[axis],highs[axis] = middle-outer,middle+outer

    def slab(name,x0,x1,y0,y1,z0,z1):
        lo,hi = np.zeros(3),np.zeros(3)
        lo[axis],hi[axis] = x0,x1
        lo[cross],hi[cross] = y0,y1
        lo[2],hi[2] = z0,z1
        box(stage,target.AppendChild(name),body,lo,hi,mat)

    slab("Floor",lows[axis],highs[axis],lows[cross],highs[cross],lows[2],floor)
    slab("End0",lows[axis],middle-inner,lows[cross],highs[cross],floor,top)
    slab("End1",middle+inner,highs[axis],lows[cross],highs[cross],floor,top)
    start = lows[cross]
    for i,slot in enumerate(sorted(slots,key=lambda s:s["mouth_world"][cross])):
        y = slot["mouth_world"][cross]
        half = slot["slot_mm"]*MM/2
        slab(f"Wall{i}",middle-inner,middle+inner,start,y-half,floor,top)
        start = y+half
    slab("Wall3",middle-inner,middle+inner,start,highs[cross],floor,top)
    mass = UsdPhysics.MassAPI(body).GetMassAttr()
    density = mass.Get()/max(1e-9,abs(visuals(stage,body).volume)) if old_outer==outer else None
    if density is None:
        # Match the original authored PPSU material density after resizing.
        md = UsdPhysics.MaterialAPI(mat.GetPrim()).GetDensityAttr().Get()
        volume = np.prod(np.asarray(spec["body_mm"])*MM)-2*inner*spec["slot_depth_mm"]*MM*sum(spec["slot_widths_mm"])*MM
        mass.Set(float(md*volume))


def compile_functional(source,destination,spec,clamp_visual=True):
    stage = Usd.Stage.Open(str(source))
    if not stage or not stage.GetDefaultPrim():
        raise ValueError("USD has no default prim")
    audit = inspect(stage,spec)
    if clamp_visual:
        clamp_friction(stage,spec)
    if spec["kind"]=="peg":
        bore(stage,spec,audit,clamp_visual)
    elif spec["kind"]=="tray":
        channels(stage,spec,audit)
    destination.parent.mkdir(parents=True,exist_ok=True)
    if not stage.Export(str(destination)):
        raise RuntimeError(f"could not export {destination}")
    return destination


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("usd",type=Path)
    p.add_argument("spec",type=Path)
    p.add_argument("out",type=Path)
    args=p.parse_args()
    compile_functional(args.usd,args.out,locked_spec(args.spec)[0])
