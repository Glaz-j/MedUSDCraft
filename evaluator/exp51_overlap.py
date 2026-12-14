"""Independent visual-solid overlap audit for sampled Newton joint trajectories."""
from pathlib import Path

import numpy as np
import trimesh
from pxr import Usd
from scipy.spatial.transform import Rotation

from exp51_geometry import visuals

THRESHOLD_MM=.2


def parts(mesh):
    mesh=mesh.copy()
    mesh.merge_vertices(merge_tex=True,merge_norm=True)
    mesh.remove_unreferenced_vertices()
    solids=[]
    for part in mesh.split(only_watertight=False):
        if not part.is_watertight or abs(part.volume)<1e-12:
            continue
        part.fix_normals()
        points=np.vstack((part.vertices,part.triangles_center))
        if len(points)>1100:
            points=points[np.linspace(0,len(points)-1,1100,dtype=int)]
        solids.append((part,points))
    return solids


def intrusion(a,b,relative_rot,relative_t):
    deepest=0.
    for _,v in a:
        pts=relative_rot.apply(v)+relative_t
        for mesh,_ in b:
            keep=np.all((pts>mesh.bounds[0]-.0002)&(pts<mesh.bounds[1]+.0002),axis=1)
            if keep.any():
                deepest=max(deepest,float(trimesh.proximity.signed_distance(mesh,pts[keep]).max()))
    return deepest


def check_sweep(asset,links,path):
    if not path.is_file():
        return dict(status="UNAVAILABLE",issue="NO_JOINT_SWEEP")
    try:
        tree=Usd.Stage.Open(str(asset))
        root=tree.GetDefaultPrim().GetPath()
        ids=[links[k] for k in ("base","child")]
        prims=[tree.GetPrimAtPath(root.AppendPath(name)) for name in ids]
        a,b=[parts(visuals(tree,body,local=True)) for body in prims]
        if not a or not b:
            return dict(status="UNAVAILABLE",issue="UNVERIFIED_SELF_PENETRATION",
                        detail="one or both parts had no auditable closed visual solid")
        with np.load(path,allow_pickle=False) as data:
            ind=[data["names"].tolist().index(name) for name in ids]
            poses=data["poses"][:,ind]
        distances=[]
        for p1,p2 in poses:
            r1=Rotation.from_quat(p1[3:])
            r2=Rotation.from_quat(p2[3:])
            fwd=r2.inv()*r1
            off=r2.inv().apply(p1[:3]-p2[:3])
            bwd=fwd.inv()
            distances.append(max(intrusion(a,b,fwd,off),intrusion(b,a,bwd,-bwd.apply(off)))*1000)
        maxdepth=max(distances)
        return dict(status="FAIL" if maxdepth>THRESHOLD_MM else "PASS",
                    issue="VISUAL_SOLID_SELF_PENETRATION" if maxdepth>THRESHOLD_MM else None,
                    max_sampled_material_overlap_mm=maxdepth,initial_material_overlap_mm=distances[0],
                    peak_sample=int(np.argmax(distances)),samples=len(distances),
                    closed_components=[len(a),len(b)],threshold_mm=THRESHOLD_MM,
                    method="bidirectional signed-distance samples on closed visual components")
    except Exception as exc:
        return dict(status="UNAVAILABLE",issue="UNVERIFIED_SELF_PENETRATION",detail=f"{type(exc).__name__}: {exc}")

