"""Lossless schema normalization. Never write back to benchmark files."""
from copy import deepcopy
import math
def normalize(source):
 obj=deepcopy(source)
 def positive(x):
  if type(x) not in (int,float) or not math.isfinite(x) or x<=0:raise ValueError('invalid slot depth')
  return x
 top=positive(obj['slot_depth_mm']) if 'slot_depth_mm' in obj else None
 if 'slots' in obj:
  slots=obj['slots']
  if not isinstance(slots,list) or not slots:raise ValueError('empty slots')
  values=[positive(v.get('depth_mm',top)) for v in slots]
  if top is not None and any(d!=top for d in values):raise ValueError('conflicting dimensions')
  if all(d==values[0] for d in values):obj.setdefault('slot_depth_mm',values[0])
 assert all(obj[k]==v for k,v in source.items())
 return obj
if __name__=='__main__':
 for obj,expected in [({'slot_depth_mm':7},7),({'slots':[{'depth_mm':3},{'depth_mm':3}]},3),({'slots':[{'depth_mm':2},{'depth_mm':3}]},None),({},None)]:
  before=deepcopy(obj);assert normalize(obj).get('slot_depth_mm')==expected and obj==before and normalize(normalize(obj))==normalize(obj)
 for obj in [{'slots':[]},{'slot_depth_mm':False},{'slot_depth_mm':3,'slots':[{'depth_mm':1}]},{'slots':[{'depth_mm':float('nan')}]}]:
  try:normalize(obj)
  except ValueError:continue
  raise AssertionError(obj)
 print('8 schema checks OK')
