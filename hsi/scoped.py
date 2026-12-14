from base import *
import ast
# Caller provides just one family function. Preserve every other byte of the active rules.
def assemble(d,r):
 old=(d/FILES[0]).read_text()
 scope=r['scope'];name='tune_'+scope
 code=r['replacement'].strip()
 tree=ast.parse(code)
 assert len(tree.body)==1 and isinstance(tree.body[0],ast.FunctionDef) and tree.body[0].name==name, 'return ONLY def '+name+'(stage, spec, api): ...'
 fn=tree.body[0]
 assert not fn.decorator_list and not fn.args.defaults and not fn.args.kwonlyargs and [x.arg for x in fn.args.args]==['stage','spec','api']
 assert not any(isinstance(x,(ast.Global,ast.Nonlocal)) or (isinstance(x,ast.Name) and x.id.startswith('tune_')) for x in ast.walk(fn))
 condition={'revolute':"kind == 'joint' and spec.get('joint_type') == 'PhysicsRevoluteJoint'",'tray':"kind == 'tray'",'socket':"kind in ('peg', 'socket')"}[scope]
 if 'def '+name+'(' in old:
  f=next(v for v in ast.parse(old).body if getattr(v,'name',None)==name)
  lines=old.splitlines(True)
  return ''.join(lines[:f.lineno-1])+code+'\n'+''.join(lines[f.end_lineno:])
 at="    if kind not in ('peg', 'socket'):" if scope!='socket' else None
 insert='    if '+condition+':\n        '+name+'(stage, spec, api)\n'
 if at:
  assert old.count(at)==1
  old=old.replace(at,insert+'\n'+at)
 else:
  f=ast.parse(old).body[0]
  lines=old.splitlines(True);lines.insert(f.end_lineno,insert);old=''.join(lines)
 return old.rstrip()+'\n\n'+code+'\n'
