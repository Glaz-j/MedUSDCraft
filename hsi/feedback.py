from base import *
from agent import ask,schema,string,many
from compiler import build
from run_exp52 import apply_edits
def revise(d,case,script,sp,notes,v1):
 # Only static diagnostics, no trajectories or Newton feedback.
 last=None
 for i in range(1,7):
  loc=case/('blue_'+str(i))
  prompt='Use only the requested immutable dimensions and sim-free check results to correct this SDK source program. Preserve masses within bounds, relative motion and collision geometry. No I/O, tools, new imports, or test logic. For penetration, use reported local witness, joint position and named pair to relieve only interfering material across full reachable stroke including both endpoints under load. Do not enlarge a sliding or pivot fit for mere proximity. Keep penetration <= 0.15 mm by relieving only interfering material. For a failed support certificate use an existing planar end of an unconstrained loose cylindrical solid as its bearing face, stand it upright on a clear level surface outside the mating region if no rest orientation is prescribed. Never change specified poses, shaft diameter, tip profile or mass to manufacture stability. Keep existing horizontal plane of the main body. Use actual inner diameters of coaxial continuous annuli for specified lumen dimensions, never the outer diameter. Eliminate degenerates, duplicates and nonmanifold edges. Use separate closed solids with no coincident shared edges after link welding. Keep closed watertight solids with consistent outward winding. Replace non-solid decorative sheets by thin real solids. For a sliding lumen, close inner and outer rings with annular end faces, never cap the bore. For a circular inner diameter D use at least 96 circumferential segments, apothem D/2, no overlapping cosmetic sleeve or same-radius duplicates, continuous concentric outer wall on the same fixed link. Check relative motion analytically before editing. Prefer SDK closed primitives or explicit consistently wound finite solids. For tiny collision components replace sheets or decomposition slivers with finite volumetric proxies. Each edit must use a unique exact nonempty substring of the source.\n'+(d/FILES[2]).read_text()+'\n'+json.dumps(dict(spec={k:v for k,v in sp.items() if k not in ('case_id','source','source_tool_bounds')},static_diagnostics=notes,program=script.read_text()))
  start=time.monotonic()
  for attempt in range(10):
   try:
    response=read(loc/'result.json') if (loc/'result.json').is_file() else ask(loc,prompt,'low',schema(edits=many(schema(old=string,new=string))))
    break
   except (subprocess.SubprocessError,ValueError,OSError):
    if attempt==9:raise
    if loc.exists():loc.rename(case/('transport_'+str(time.time_ns())))
    time.sleep(min(900,30*2**attempt))
  elapsed=time.monotonic()-start
  interrupted=attempt>0 or 'Reconnecting...' in (loc/'events.log').read_text()
  write(loc/'timing.json',dict(wall_s=elapsed,wait_s=elapsed-read(loc/"cost.json")["active_s"],uncertain=interrupted))
  write(loc/'response.json',response)
  try:
   changed=apply_edits(script.read_text(),loc)
   if (script.parent/'assets').is_dir():shutil.copytree(script.parent/'assets',loc/'assets',dirs_exist_ok=True)
   raw=sdk_compile(changed,loc/'build')
   out=loc/'model_newton.usdc'
   notes=build(d,raw,sp,out,v1)
   script=changed
   last=(script,out,notes)
   if not notes:return last
  except (ValueError,RuntimeError,SyntaxError,subprocess.SubprocessError,TypeError,KeyError,IndexError,AttributeError,AssertionError,ArithmeticError) as exc:
   notes=notes[:8]+[str(exc)[:800]]
   if (loc/'compile.log').exists():notes.append((loc/'compile.log').read_text()[-900:])
   write(loc/'static_error.json',notes)
 if last:return last
 if d.name=='H_final' and (case/'unit.json').exists():return script,case/'model_newton.usdc',notes
 raise RuntimeError('sim-free reauthoring failed')
