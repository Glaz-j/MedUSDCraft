"""Inspection helpers shared by the Exp-5.1 USD and MJWarp workers."""
from pathlib import Path
import numpy as np
import trimesh
from pxr import Usd, UsdGeom, UsdPhysics
from scipy.spatial.transform import Rotation

ROOT=Path(__file__).resolve().parents[1]
GEOM_TYPES=("Mesh","Cube","Cylinder","Capsule","Cone","Sphere")
UP=np.array([0.,0.,1.])


def rgba_mesh(prim,cache,relative=None):
    kind=prim.GetTypeName()
    if kind=="Mesh":
        obj=UsdGeom.Mesh(prim)
        points=np.asarray(obj.GetPointsAttr().Get(),dtype=float)
        counts=obj.GetFaceVertexCountsAttr().Get()
        indices=obj.GetFaceVertexIndicesAttr().Get()
        faces=[]
        cursor=0
        for n in counts:
            faces.extend((indices[cursor],indices[cursor+i],indices[cursor+i+1]) for i in range(1,n-1))
            cursor+=n
        mesh=trimesh.Trimesh(vertices=points,faces=np.asarray(faces),process=False)
    elif kind=="Cube":
        mesh=trimesh.creation.box(extents=[float(UsdGeom.Cube(prim).GetSizeAttr().Get())]*3)
    elif kind=="Sphere":
        mesh=trimesh.creation.icosphere(subdivisions=3,radius=float(UsdGeom.Sphere(prim).GetRadiusAttr().Get()))
    else:
        obj={"Cylinder":UsdGeom.Cylinder,"Capsule":UsdGeom.Capsule,"Cone":UsdGeom.Cone}[kind](prim)
        rad=float(obj.GetRadiusAttr().Get()); height=float(obj.GetHeightAttr().Get())
        if kind=="Capsule":
            mesh=trimesh.creation.capsule(radius=rad,height=height,count=[20,40])
        elif kind=="Cone":
            mesh=trimesh.creation.cone(radius=rad,height=height,sections=96)
            mesh.apply_translation([0,0,-height/2])
        else:
            mesh=trimesh.creation.cylinder(radius=rad,height=height,sections=128)
        axis=str(obj.GetAxisAttr().Get())
        if axis in ("X","Y"):
            ang=(0,np.pi/2,0) if axis=="X" else (-np.pi/2,0,0)
            mesh.vertices=Rotation.from_euler("xyz",ang).apply(mesh.vertices)
    transform=cache.GetLocalToWorldTransform(prim)
    if relative is not None:
        transform=transform*cache.GetLocalToWorldTransform(relative).GetInverse()
    m=np.asarray(transform)
    mesh.vertices=np.asarray(mesh.vertices)@m[:3,:3]+m[3,:3]
    if not np.isfinite(mesh.vertices).all() or not len(mesh.faces):
        raise ValueError(f"invalid geometry: {prim.GetPath()}")
    return mesh


def nearest_body(prim):
    while prim and prim.IsValid():
        if prim.HasAPI(UsdPhysics.RigidBodyAPI):
            return prim
        prim=prim.GetParent()
    return None


def visuals(stage,body=None,local=False):
    cache=UsdGeom.XformCache()
    pieces=[]
    for p in stage.Traverse():
        if p.GetTypeName() not in GEOM_TYPES or p.HasAPI(UsdPhysics.CollisionAPI):
            continue
        path=str(p.GetPath())
        if "/Collisions/" in path or UsdGeom.Imageable(p).ComputeVisibility()==UsdGeom.Tokens.invisible:
            continue
        if body is not None and nearest_body(p)!=body:
            continue
        pieces.append(rgba_mesh(p,cache,body if local else None))
    if not pieces:
        raise ValueError(f"missing visuals for {body.GetPath() if body else 'stage'}")
    return trimesh.util.concatenate(pieces)


def ray_hits(mesh,origin,direction):
    loc,_,_=mesh.ray.intersects_location([origin],[direction])
    return sorted({round(float(np.dot(x-origin,direction)),8) for x in loc})


def effective_radius(loop,center):
    xy=np.asarray(loop)-center
    edge=np.diff(xy,axis=0)
    norm=(edge**2).sum(axis=1)
    frac=np.clip(np.divide(-((xy[:-1]*edge).sum(axis=1)),norm,out=np.zeros(len(edge)),where=norm>0),0,1)
    return (np.linalg.norm(xy[:-1]+edge*frac[:,None],axis=1).min(),np.linalg.norm(xy,axis=1).max())


def cross_sections(mesh,axis,level):
    normal=np.eye(3)[axis]
    section=mesh.section(plane_origin=normal*level,plane_normal=normal)
    return [] if section is None else section.discrete


def matrix(stage,prim):
    return np.asarray(UsdGeom.XformCache().GetLocalToWorldTransform(prim))


def point_local(m,p):
    inv=np.linalg.inv(m)
    return np.asarray(p)@inv[:3,:3]+inv[3,:3]


def direction_local(m,v):
    direction=np.asarray(v)@np.linalg.inv(m)[:3,:3]
    return direction/np.linalg.norm(direction)


def asset_rel(stage,prim):
    return str(prim.GetPath().MakeRelativePath(stage.GetDefaultPrim().GetPath()))


def save_json(path,data):
    import json
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,indent=2,allow_nan=False)+"\n")

