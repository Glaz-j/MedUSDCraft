"""Isaac Lab worker for Exp-5.1 native USD probes, one scene per process."""
import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path

os.environ["HEADLESS"]="1"

import newton
import numpy as np
from PIL import Image
from pxr import Gf, Usd, UsdGeom, UsdPhysics
from scipy.spatial.transform import Rotation
import torch
import warp as wp

from isaaclab.app import launch_simulation
from isaaclab.assets import AssetBaseCfg
from isaaclab.scene import InteractiveScene, InteractiveSceneCfg
from isaaclab.sensors import CameraCfg
from isaaclab.sim import CuboidCfg,DistantLightCfg,PinholeCameraCfg,SimulationCfg,SimulationContext,UsdFileCfg,UsdPhysicsCollisionCfg
from isaaclab_newton.physics import MJWarpSolverCfg,NewtonCfg
from isaaclab_newton.physics.newton_manager import NewtonManager
from isaaclab_newton.renderers import NewtonWarpRendererCfg
from isaaclab_newton.sim.schemas import MujocoCollisionCfg
from exp51_geometry import UP, save_json, visuals

DT=1/240
STEPS=480
DEVICE="cuda:0"
CONTACT_CAPACITY=1024
CONSTRAINT_CAPACITY=4096


def body_pose(prim,matrix):
    rotation=matrix.ExtractRotationQuat()
    xyz=matrix.ExtractTranslation()
    return np.array([*xyz,*rotation.GetImaginary(),rotation.GetReal()])


def stage_for_case(args,anchors,bounds):
    if args.probe not in ("peg","joint"):
        return args.asset
    stage=Usd.Stage.Open(str(args.asset))
    root=stage.GetDefaultPrim().GetPath()
    cache=UsdGeom.XformCache()
    stage.SetEditTarget(stage.GetSessionLayer())
    if args.probe=="peg":
        body=stage.GetPrimAtPath(root.AppendPath(anchors["pin"]))
        rot=Rotation.align_vectors([UP],[anchors["pin_axis_local"]])[0]
        injection = getattr(args, "injection", {})
        if injection:
            rot = Rotation.from_euler("xy", injection["tilt_deg"], degrees=True) * rot
        q=rot.as_quat()
        mouth=np.asarray(anchors["mouth_world"])
        tip=mouth+np.array([args.perturb*args.spec["diametral_clearance_mm"]*.00025,0,.003])
        if injection:
            tip = mouth + np.r_[np.asarray(injection["xy_mm"])*.001, .003]
        translation=tip-rot.apply(anchors["pin_tip_local"])
        transform=Gf.Matrix4d(1).SetRotate(Gf.Quatd(float(q[3]),Gf.Vec3d(*q[:3])))
        transform.SetTranslateOnly(Gf.Vec3d(*translation))
        parent=cache.GetLocalToWorldTransform(body.GetParent())
        UsdGeom.Xformable(body).MakeMatrixXform().Set(transform*parent.GetInverse())
    else:
        # A bench clamp on the parent preserves the original part, joint and colliders.
        body=stage.GetPrimAtPath(root.AppendPath(anchors["base"]))
        pose=body_pose(body,cache.GetLocalToWorldTransform(body))
        clamp=UsdPhysics.FixedJoint.Define(stage,root.AppendChild("Exp51BenchClamp"))
        clamp.CreateBody1Rel().SetTargets([body.GetPath()])
        clamp.CreateLocalPos0Attr(Gf.Vec3f(*pose[:3]))
        clamp.CreateLocalRot0Attr(Gf.Quatf(float(pose[6]),Gf.Vec3f(*pose[3:6])))
    target=args.out/"scenario.usdc"
    if not stage.Export(str(target)):
        raise RuntimeError("could not export temporary scene placement")
    return target


def local_shape(model,i):
    ty=int(model.shape_type.numpy()[i])
    size=np.asarray(model.shape_scale.numpy()[i],dtype=float)
    src=model.shape_source[i]
    if ty in (int(newton.GeoType.MESH),int(newton.GeoType.CONVEX_MESH)) and isinstance(src,newton.Mesh):
        return np.asarray(src.vertices,dtype=float)*size
    if ty==int(newton.GeoType.BOX):
        return np.array([np.array([x,y,z])*size for x in (-1,1) for y in (-1,1) for z in (-1,1)])
    if ty in (int(newton.GeoType.CYLINDER),int(newton.GeoType.CONE)):
        angles=np.arange(96)*2*np.pi/96
        top=np.c_[size[0]*np.cos(angles),size[0]*np.sin(angles),np.full(96,size[1])]
        bottom=top.copy(); bottom[:,2]*=-1
        return np.r_[top,bottom] if ty==int(newton.GeoType.CYLINDER) else np.r_[bottom,[[0,0,size[1]]]]
    if ty in (int(newton.GeoType.SPHERE),int(newton.GeoType.CAPSULE),int(newton.GeoType.ELLIPSOID)):
        import trimesh
        if ty==int(newton.GeoType.CAPSULE):
            return np.asarray(trimesh.creation.capsule(radius=size[0],height=2*size[1],count=[16,32]).vertices)
        v=np.asarray(trimesh.creation.icosphere(subdivisions=2).vertices)
        return v*(size if ty==int(newton.GeoType.ELLIPSOID) else size[0])
    return None


class Observer:
    def __init__(self):
        model=NewtonManager.get_model()
        solver=NewtonManager._solver
        self.model=model
        self.ids={}
        for i,label in enumerate(model.body_label):
            p=str(label)
            for prefix in ("/Candidate/","/Probe/"):
                if prefix in p:
                    key=("probe:" if "/Probe/" in p else "")+p.split(prefix,1)[1]
                    self.ids[key]=i
                    break
        if not self.ids:
            raise RuntimeError("no candidate bodies imported")
        self.body_order=list(self.ids)
        self.indices=list(self.ids.values())
        self.indices_rev={value:key for key,value in self.ids.items()}
        shape_flags=model.shape_flags.numpy(); shape_tf=model.shape_transform.numpy()
        self.shape_body=model.shape_body.numpy()
        self.hulls=[]
        self.bounds={}
        for i,label in enumerate(model.shape_label):
            body=int(self.shape_body[i])
            if body not in self.indices_rev or not shape_flags[i]&int(newton.ShapeFlags.COLLIDE_SHAPES):
                continue
            v=local_shape(model,i)
            if v is None:
                continue
            tf=shape_tf[i]
            v=Rotation.from_quat(tf[3:]).apply(v)+tf[:3]
            name=self.indices_rev[body]
            self.hulls.append((str(label),name,v))
            self.bounds.setdefault(name,[]).append(v)
        self.bounds={k:np.concatenate(v,axis=0) for k,v in self.bounds.items()}
        if not self.bounds:
            raise RuntimeError("no enabled collision geometry imported")
        self.geom=solver.mjc_geom_to_newton_shape.numpy()[0]
        self.contact=solver.mjw_data.contact
        self.nacon=solver.mjw_data.nacon
        self.native_geom_names=list(model.shape_label)
        self.capacity_observed=0
        self.pairs={}
        self.overlap=0.0
        self.max_nacon=0

    def snapshot(self):
        st=NewtonManager.get_state_0()
        poses=wp.to_torch(st.body_q)[self.indices].cpu().numpy()
        velocities=wp.to_torch(st.body_qd)[self.indices].cpu().numpy()
        return poses,velocities

    def contact_step(self):
        n=int(self.nacon.numpy()[0])
        self.max_nacon=max(self.max_nacon,n)
        self.capacity_observed+=int(n>=len(self.contact.dist))
        if not n:
            return
        g=self.contact.geom.numpy()[:n]
        depth=self.contact.dist.numpy()[:n]
        for row in np.flatnonzero((depth<0)&(g[:,0]>=0)&(g[:,1]>=0)):
            sa,sb=self.geom[g[row]]
            if sa<0 or sb<0:
                continue
            a,b=self.native_geom_names[sa],self.native_geom_names[sb]
            key=" | ".join(sorted([a,b]))
            amount=float(-1000*depth[row])
            self.pairs[key]=max(amount,self.pairs.get(key,0))
            self.overlap=max(amount,self.overlap)

    def minimum_surface(self,poses):
        return min((Rotation.from_quat(pose[3:]).apply(self.bounds[name])+pose[:3])[:,2].min()
                   for name,pose in zip(self.body_order,poses) if name in self.bounds)

    def runtime_geometry(self,poses,artifact_sha,shift,params):
        by_name=dict(zip(self.body_order,poses))
        hulls=[]
        for label,name,verts in self.hulls:
            v=by_name[name]
            world=Rotation.from_quat(v[3:]).apply(verts)+v[:3]-shift
            hulls.append(dict(shape=label,body=name,vertices_world_m=world.tolist()))
        return dict(asset_sha256=artifact_sha,hulls=hulls,joint=params)

    def joint_indices(self,anchor):
        model=self.model
        names=list(model.joint_label)
        ids=[i for i,p in enumerate(names) if str(p).endswith("/Candidate/"+anchor["joint"])]
        if len(ids)!=1:
            raise ValueError(f"joint not imported as unique DOF: {anchor['joint']}")
        j=ids[0]
        qi=int(model.joint_q_start.numpy()[j]); di=int(model.joint_qd_start.numpy()[j])
        ty=int(model.joint_type.numpy()[j])
        expected=0 if anchor["unit"]=="mm" else 1
        if ty!=expected:
            raise ValueError(f"wrong imported joint type: {ty}/{expected}")
        lo=float(model.joint_limit_lower.numpy()[di]);hi=float(model.joint_limit_upper.numpy()[di])
        if not math.isfinite(lo) or not math.isfinite(hi) or hi<=lo:
            raise ValueError("invalid imported joint limits")
        factor=1000 if expected==0 else 180/math.pi
        info=dict(path=str(names[j]),type=ty,unit=anchor["unit"],limits=[factor*lo,factor*hi],travel=factor*(hi-lo))
        return qi,di,lo,hi,factor,info


def config():
    return SimulationCfg(device=DEVICE,dt=DT,physics=NewtonCfg(
        solver_cfg=MJWarpSolverCfg(nconmax=CONTACT_CAPACITY,njmax=CONSTRAINT_CAPACITY,ccd_iterations=50),
        num_substeps=2))


def pose_cfg(path,prim_path,pos):
    return AssetBaseCfg(prim_path=prim_path,spawn=UsdFileCfg(usd_path=str(path)),
                        init_state=AssetBaseCfg.InitialStateCfg(pos=tuple(pos)))


def make_scene(cfg,candidate,shift,probe,enable_textures=True):
    sim=SimulationContext(cfg)
    c=InteractiveSceneCfg(num_envs=1,env_spacing=2.0)
    c.table=AssetBaseCfg(prim_path="/World/Table",spawn=CuboidCfg(size=(1.6,1.6,.10),
       collision_props=[UsdPhysicsCollisionCfg(),MujocoCollisionCfg(priority=1,solref=(.0042,1.0))]),
       init_state=AssetBaseCfg.InitialStateCfg(pos=(0,0,-.05)))
    c.candidate=pose_cfg(candidate,"{ENV_REGEX_NS}/Candidate",shift)
    if probe is not None:
        c.probe=pose_cfg(probe,"{ENV_REGEX_NS}/Probe",(0,0,0))
    c.light=AssetBaseCfg(prim_path="/World/Light",spawn=DistantLightCfg(intensity=1500))
    c.camera=CameraCfg(prim_path="{ENV_REGEX_NS}/DiagCamera",height=360,width=480,update_period=0,
                       data_types=["rgb"],spawn=PinholeCameraCfg(focal_length=23,horizontal_aperture=20.955,
                                                                clipping_range=(.01,10)),
                       renderer_cfg=NewtonWarpRendererCfg(enable_textures=enable_textures))
    return sim,InteractiveScene(c)


def frame(scene,out,bounds):
    camera=scene["camera"]
    center=bounds.mean(axis=0)
    center[2]=max((bounds[1,2]-bounds[0,2])*.4,.02)
    s=max(.11,float(np.max(bounds[1]-bounds[0])))
    eye=center+np.array([1.5,-1.7,1.65])*s
    camera.set_world_poses_from_view(torch.tensor([eye.tolist()],device=DEVICE,dtype=torch.float32),
                                     torch.tensor([center.tolist()],device=DEVICE,dtype=torch.float32))
    scene.update(DT)
    rgb=camera.data.output["rgb"].torch[0].cpu().numpy()
    if rgb.shape!=(360,480,3) or rgb.std()<1:
        return False
    Image.fromarray(rgb).save(out/"diagnostic.png")
    return True


def move(sim,scene):
    sim.step(render=False)
    scene.update(DT)


def settle(sim,scene,ob,trace,metric,steps=STEPS):
    last=None
    maximum=0.
    for i in range(steps+1):
        p,v=ob.snapshot()
        if not (np.isfinite(p).all() and np.isfinite(v).all()):
            raise FloatingPointError(f"nonfinite state at step {i}")
        last=metric(i,p,v)
        maximum=max(maximum,max(0.,-float(last["floor_bottom_mm"])))
        trace.append(last)
        if i<steps:
            move(sim,scene)
            ob.contact_step()
    return last,maximum


def link_pose(ob,poses,key):
    return poses[ob.body_order.index(key)]


def axis_point(pose,direction,point):
    rot=Rotation.from_quat(pose[3:])
    return rot.apply(direction),rot.apply(point)+pose[:3]


def run_peg(args,sim,scene,ob,anchors,trace):
    def metric(i,poses,vel):
        f=link_pose(ob,poses,anchors["fixture"]);p=link_pose(ob,poses,anchors["pin"])
        normal,mouth=axis_point(f,anchors.get("datum_up_local",UP),anchors["mouth_local"])
        shaft,tip=axis_point(p,anchors["pin_axis_local"],anchors["pin_tip_local"])
        offset=tip-mouth
        depth=-np.dot(offset,normal)
        return dict(time_s=i*DT,depth_mm=1000*float(depth),
                    xy_mm=1000*float(np.linalg.norm(offset+depth*normal)),
                    tilt_deg=float(np.degrees(np.arccos(np.clip(shaft@normal,-1,1)))),
                    floor_bottom_mm=1000*float(ob.minimum_surface(poses)))
    last,pen=settle(sim,scene,ob,trace,metric)
    final=trace[-60:]
    depth=min(p["depth_mm"] for p in final)
    deepest=max(p["depth_mm"] for p in trace)
    ok=depth>=args.spec["min_depth_mm"] and pen<1 and deepest<=args.spec["blind_depth_mm"]+1 and last["tilt_deg"]<8
    return dict(success=ok,depth_mm=depth,deepest_mm=deepest,max_floor_overlap_mm=pen,
                final_lateral_offset_mm=last["xy_mm"],final_tilt_deg=last["tilt_deg"],
                issue=None if ok else ("PASS_THROUGH_FLOOR" if pen>=1 or deepest>args.spec["blind_depth_mm"]+1 else "INSERTION_BLOCKED"))


def run_stable(sim,scene,ob,trace):
    initial,_=ob.snapshot()
    if not np.isfinite(initial).all():
        raise FloatingPointError("nonfinite initial body states")
    columns=[f"body_{j}_z_mm" for j in range(len(initial))]
    def metric(i,p,v):
        vel=np.linalg.norm(v[:,:3],axis=1)
        return dict(time_s=i*DT,floor_bottom_mm=1000*float(ob.minimum_surface(p)),
                    max_speed_m_s=float(vel.max()),max_rise_mm=float(1000*np.max(p[:,2]-initial[:,2])),
                    **dict(zip(columns,(float(k) for k in 1000*p[:,2]))))
    last,floor=settle(sim,scene,ob,trace,metric)
    rise=max(p["max_rise_mm"] for p in trace)
    metric_overlap=max(floor,ob.overlap)
    airborne=rise>10
    late_peak=max(t["max_speed_m_s"] for t in trace[-24:])
    ok=metric_overlap<1 and last["max_speed_m_s"]<.001 and not airborne
    return dict(success=ok,max_penetration_mm=metric_overlap,max_floor_overlap_mm=floor,max_contact_overlap_mm=ob.overlap,
                final_speed_m_s=last["max_speed_m_s"],max_last_100ms_speed_m_s=late_peak,max_rise_mm=rise,
                airborne=airborne,finite=True,duration_s=2.0,
                issue=None if ok else "STATIC_CONTACT_OR_SETTLING")


def joint_probe(args,sim,scene,ob,anchor,trace,bounds):
    qi,di,lo,hi,factor,info=ob.joint_indices(anchor)
    force=wp.to_torch(NewtonManager.get_control().joint_f)
    initial = None
    requested = getattr(args, "injection", {}).get("initial_joint_delta")
    if requested is not None:
        state = NewtonManager.get_state_0()
        baseline = float(wp.to_torch(state.joint_q)[qi].item())
        target_initial = np.clip(baseline+requested/factor,lo+1e-6,hi-1e-6)
        with wp.ScopedDevice(DEVICE):
            wp.to_torch(state.joint_q)[qi].fill_(target_initial)
            newton.eval_fk(NewtonManager.get_model(), state.joint_q, state.joint_qd, state)
        initial = {"start":baseline*factor, "requested_delta":requested, "applied":float(target_initial*factor)}
    warmup=60
    for warm_index in range(warmup):
        if initial is not None:
            q_state = NewtonManager.get_state_0()
            q = wp.to_torch(q_state.joint_q)[qi]; v = wp.to_torch(q_state.joint_qd)[di]
            stiffness, damp, cap = (4800.,24.,7.) if anchor["unit"]=="mm" else (3.2,.22,.8)
            force[di].copy_((stiffness*(target_initial-q)-damp*v).clamp(-cap,cap))
        move(sim,scene)
        ob.contact_step()
        if initial is not None and warm_index == 0:
            initial["first_step"] = float(wp.to_torch(NewtonManager.get_state_0().joint_q)[qi].item())*factor
    margin=.000075 if anchor["unit"]=="mm" else .003
    # One common force cap with sufficient endpoint authority for native friction.
    gains=(4800.,24.,7.,.08) if anchor["unit"]=="mm" else (3.2,.22,.8,.012)
    poses_series=[]
    end={}
    for name,target in (("low",lo+margin),("high",hi-margin),("return",lo+margin)):
        state=NewtonManager.get_state_0()
        start=float(wp.to_torch(state.joint_q)[qi].item())
        for k in range(240):
            u=min((k+1)/156,1)
            goal=start+(target-start)*(.5-.5*math.cos(math.pi*u))
            state=NewtonManager.get_state_0()
            q=wp.to_torch(state.joint_q)[qi];v=wp.to_torch(state.joint_qd)[di]
            f=(gains[0]*(goal-q)-gains[1]*v).clamp(-gains[2],gains[2])+args.perturb*gains[3]
            force[di].copy_(f)
            move(sim,scene)
            ob.contact_step()
            actual=float(wp.to_torch(NewtonManager.get_state_0().joint_q)[qi].item())
            if not math.isfinite(actual):
                raise FloatingPointError("nonfinite joint state during sweep")
            trace.append(dict(phase=name,time_s=(len(trace)+1)*DT,target=goal*factor,
                              actual=actual*factor,effort=float(f.item())))
            if k%16==0 or k==239:
                qbody,_=ob.snapshot()
                if not np.isfinite(qbody).all():
                    raise FloatingPointError("nonfinite joint sweep body poses")
                if args.preview_sample is not None and len(poses_series)==args.preview_sample:
                    frame(scene,args.out,bounds)
                if len(poses_series) in args.preview_samples:
                    sample_out=args.out/f"frame_{len(poses_series):02}"
                    sample_out.mkdir(exist_ok=True)
                    frame(scene,sample_out,bounds)
                poses_series.append(qbody)
        end[name]=trace[-1]["actual"]
    np.savez_compressed(args.out/"body_sweep.npz",poses=np.asarray(poses_series),names=np.array(ob.body_order))
    forward=end["high"]-end["low"]
    back=end["high"]-end["return"]
    declared=args.spec.get("stroke_mm",args.spec.get("limits_deg",[0.,0.])[1]-args.spec.get("limits_deg",[0.,0.])[0])
    ratio=min(forward,back)/declared
    return dict(success=ratio>=args.spec["min_stroke_ratio"],travel_forward=forward,travel_return=back,
                minimum_stroke_ratio=ratio,endpoints=end,physics_joint=info,
                **({"initial_joint":initial} if initial is not None else {}),
                perturbation_effort=args.perturb*gains[3],issue=None if ratio>=args.spec["min_stroke_ratio"] else "JOINT_STROKE_INCOMPLETE")


def run_tray(args,sim,scene,ob,anchors,descriptor,trace):
    slot=descriptor["slot"]
    along=anchors["axis_long"];across=1-along
    part=next(k for k in ob.body_order if k.startswith("probe:"))
    local=ob.bounds[part]
    visual=np.asarray(descriptor["local_vertices_m"])
    def metric(i,p,v):
        pose=link_pose(ob,p,part); fixture=link_pose(ob,p,anchors["fixture"])
        norm,mouth=axis_point(fixture,anchors.get("datum_up_local",UP),slot["mouth_local"])
        r=Rotation.from_quat(pose[3:])
        world=r.apply(visual)+pose[:3]
        signed=(world-mouth)@norm
        solver_low=float(np.min((r.apply(local)+pose[:3]-mouth)@norm))
        return dict(time_s=i*DT,sink_mm=-1000*float(signed.min()),collision_sink_mm=-1000*solver_low,
                    row_center_mm=1000*float((world[:,across].min()+world[:,across].max())*.5-mouth[across]),
                    cross_extent_mm=1000*float(np.ptp(world[:,across])),
                    speed_m_s=float(np.linalg.norm(v[ob.body_order.index(part),:3])),
                    floor_bottom_mm=1000*float(ob.minimum_surface(p)))
    last,pen=settle(sim,scene,ob,trace,metric)
    depth=slot["depth_mm"]
    worst_margin=max(0.,(last["cross_extent_mm"]-slot["visual_width_mm"])*.5+abs(last["row_center_mm"]))
    sink=min(r["sink_mm"] for r in trace[-60:])
    past_floor=max(r["sink_mm"] for r in trace)>depth+1
    fit=not descriptor["geometric_mismatch"]
    ok=fit and sink>=depth-1 and not past_floor and worst_margin<=.35 and pen<1 and last["speed_m_s"]<.004
    issue=None if ok else ("I4H_GEOMETRIC_NO_FIT" if not fit else "SLOT_FLOOR_TUNNEL" if past_floor or pen>=1 else "SLOT_BLOCKED_OR_MISALIGNED")
    return dict(success=ok,tool=args.tool,slot_mm=slot["slot_mm"],depth_mm=sink,deepest_mm=max(r["sink_mm"] for r in trace),
                center_error_mm=last["row_center_mm"],cross_extent_mm=last["cross_extent_mm"],issue=issue,
                source_geometry=descriptor["provenance"],geometric_mismatch=descriptor["geometric_mismatch"])


def invoke(args):
    args.asset=args.asset.resolve();args.out=args.out.resolve()
    stage=Usd.Stage.Open(str(args.asset))
    visual=visuals(stage)
    bounds=visual.bounds
    anchors=args.audit["anchors"]
    base=stage.GetPrimAtPath(stage.GetDefaultPrim().GetPath().AppendPath(anchors["fixture"])) if "fixture" in anchors else None
    if base:
        tf=np.asarray(UsdGeom.XformCache().GetLocalToWorldTransform(base))
        normal=UP@np.linalg.inv(tf)[:3,:3]
        anchors["datum_up_local"]=(normal/np.linalg.norm(normal)).tolist()
    used=stage_for_case(args,anchors,bounds)
    shift=np.array([0.,0.,(.003 if args.probe=="stable" else .0005)-bounds[0,2]])
    if args.probe=="joint":
        shift[:]=0.
    probe=None;descriptor=None
    if args.probe=="tray":
        from exp51_tools import make_probe
        descriptor=make_probe(args,anchors,shift)
        probe=Path(descriptor["usd"])
    cfg=config()
    trace=[]
    with launch_simulation(cfg,{"headless":True,"visualizer":["none"]}),torch.inference_mode():
        sim,scene=make_scene(cfg,used,shift,probe,enable_textures=args.gate_spec is None)
        sim.reset()
        ob=Observer()
        initial,_=ob.snapshot()
        if args.probe=="stable":
            joint=None
            if "joint" in anchors:
                try:
                    joint=ob.joint_indices(anchors)[-1]
                except ValueError:
                    pass
            payload=ob.runtime_geometry(initial,args.audit["asset_sha256"],shift,joint)
            save_json(args.out/"runtime_geometry.json",payload)
            result=run_stable(sim,scene,ob,trace)
        elif args.probe=="peg":
            result=run_peg(args,sim,scene,ob,anchors,trace)
        elif args.probe=="joint":
            result=joint_probe(args,sim,scene,ob,anchors,trace,bounds)
        else:
            result=run_tray(args,sim,scene,ob,anchors,descriptor,trace)
        result.update(max_observed_contacts=ob.max_nacon,contact_capacity_hits=ob.capacity_observed,
                      worst_contacts=sorted(ob.pairs.items(),key=lambda pair:-pair[1])[:12])
        if ob.capacity_observed:
            result["success"]=False;result["issue"]="CONTACT_BUFFER_OVERFLOW"
        if (not result["success"] or args.diagnostic) and not (args.out/"diagnostic.png").is_file():
            try:
                result["preview_saved"]=frame(scene,args.out,bounds)
            except Exception as exc:
                result["preview_error"]=str(exc)
        SimulationContext.clear_instance()
    if trace:
        with (args.out/"trajectory.csv").open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=list(trace[0]));writer.writeheader();writer.writerows(trace)
    return result


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--case",required=True)
    p.add_argument("--probe",choices=("stable","peg","joint","tray"),required=True)
    p.add_argument("--asset",required=True,type=Path)
    p.add_argument("--static",required=True,type=Path)
    p.add_argument("--out",required=True,type=Path)
    p.add_argument("--perturb",type=int,choices=(-1,0,1),default=0)
    p.add_argument("--tool")
    p.add_argument("--diagnostic",action="store_true")
    p.add_argument("--preview-sample",type=int)
    p.add_argument("--preview-samples",nargs="+",type=int,default=[])
    p.add_argument("--headless",action="store_true",required=True)
    p.add_argument("--gate-spec",type=Path)
    p.add_argument("--injection",type=Path)
    args=p.parse_args(argv)
    args.out.mkdir(parents=True,exist_ok=True)
    args.out=args.out.resolve()
    try:
        from exp51_spec import read_case
        if args.gate_spec:
            from exp52_specs import locked_spec
            args.spec, spec_sha = locked_spec(args.gate_spec)
            if args.spec["case_id"] != args.case:
                raise ValueError("case ID does not match spec")
        else:
            args.spec,spec_sha=read_case(args.case)
        args.audit=json.loads(args.static.read_text())
        if args.audit.get("spec_sha256")!=spec_sha:
            raise ValueError("static audit is not bound to the locked spec")
        args.injection=json.loads(args.injection.read_text()) if args.injection else {}
        if hashlib.sha256(args.asset.read_bytes()).hexdigest()!=args.audit["asset_sha256"]:
            raise ValueError("static audit is not bound to the exact input USD")
        result=invoke(args)
    except Exception as exc:
        import traceback
        traceback.print_exc()
        result=dict(success=False,issue="NONFINITE_STATE" if isinstance(exc,FloatingPointError) else "PROBE_SETUP_OR_RUNTIME_ERROR",
                    detail=f"{type(exc).__name__}: {exc}")
    result.update(case_id=args.case,probe=args.probe,perturb=args.perturb,dt=DT,headless=True)
    save_json(args.out/"result.json",result)
    print(json.dumps(result,indent=2))
    return 0 if result["success"] else 1



if __name__=="__main__":
    raise SystemExit(main())
