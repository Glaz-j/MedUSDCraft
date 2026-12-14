from base import *
def kind(c):
 sp=locked_spec(DIRECTORY/(c+'.json'))[0]
 return {'peg':'socket','tray':'tray'}.get(sp['kind']) or ('prismatic' if sp['joint_type']=='PhysicsPrismaticJoint' else 'revolute')
def route(public,k,j,history,second):
 if k<=2:
  scope='revolute';failure='JOINT_STROKE_INCOMPLETE';mech='rotor'
  focus=['Implement the measured PD floor and passive critical damping for low inertia only. Leave high inertia completely unchanged.',
  'Derive a tighter safe discrete stability floor including sampled velocity feedback. Reduce excess inertia and tracking lag without chatter.',
  'Consider a reduced conservative safety factor on the velocity floor, preserving dynamic margin and improving RMS.',
  'Estimate effective inertia robustly for constrained moving links. Can the low-inertia stability envelope gain response speed?',
  'Refine critical matching for fast reversible response at low inertia under sustained bias.',
  'Test an analytically justified stability boundary including two implicit passive damping substeps and sampled torque.',
  'Refine near-threshold continuity and response for varying link scale. Protect all high inertia bodies.',
  'Consolidate the most robust low inertia law with minimum passive load and stable tracking.'][4*(k-1)+j-1]
 elif k==3:
  scope='tray';failure='THIN_FLOOR_TUNNELING';mech='tail'
  focus=['Replicate the prior public upper floor 0.75 partition and midpoint multiplier 0.25 exactly, see reference. No other edits.',
  'Address early impact peak through direct critical normal law ONLY on upper layer. Preserve terminal dissipation and slot dimensions.',
  'Target transition width and saturation depth for the known impact speed to prevent sink. Protect successful subactions.',
  'Refine near-rest impedance curve for bottom contact; respect discrete limits, underside and previously gained successes.'][j-1]
 else:
  scope='socket';failure='LOW_SETTLE_MARGIN';mech='spin'
  focus=['Use shape-sensitive rolling length based on inscribed and enclosing patch radii, retaining condim=6 and realistic torsional resistance.',
  'Calibrate twisting resistance using footprint shape and area instead of a circular constant. Target worst free supports.',
  'Use anisotropy-aware patch radii to regulate small-support rolling without obstructing insertion.',
  'Consolidate geometry-adaptive torsion and rolling resistance for cross-shape support robustness.'][j-1]
 return dict(module=FILES[0],scope=scope,failure=failure,mechanism=mech,focus=focus)
