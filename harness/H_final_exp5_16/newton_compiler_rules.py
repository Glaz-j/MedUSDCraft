def apply(stage, spec, api):
    kind = spec.get('kind')
    if kind == 'tray':
        api.tray(stage, spec)
    if kind in ('peg', 'socket'):
        api.socket(stage, spec)

    if spec.get('mass_kg_by_role'):
        api.clamp_mass(stage, spec)
    if spec.get('friction_range'):
        api.clamp_friction(stage, spec)

    if kind == 'joint' and spec.get('joint_type') == 'PhysicsRevoluteJoint':
        tune_revolute(stage, spec, api)

    if kind == 'tray':
        tune_tray(stage, spec, api)

    if kind not in ('peg', 'socket'):
        return

    radii = {}
    largest_radius = 0.0
    for collider, material, radius in api.bearing(stage):
        if not material or not math.isfinite(radius) or radius <= 0:
            continue
        radii[material] = min(radius, radii.get(material, radius))
        largest_radius = max(largest_radius, radius)
        condim = collider.GetAttribute('mjc:condim')
        if not condim:
            condim = collider.CreateAttribute('mjc:condim', Sdf.ValueTypeNames.Int)
        condim.Set(6)

    for material, radius in radii.items():
        friction = material.GetAttribute('physics:dynamicFriction')
        mu = friction.Get() if friction else None
        if mu is None or not math.isfinite(mu) or mu <= 0:
            continue
        rolling_fraction = 0.125 + 0.075 * (1.0 - radius / largest_radius)
        for key, alias, fraction in (
            ('newton:torsionalFriction', 'mjc:torsionalfriction', 2.0 / 3.0),
            ('newton:rollingFriction', 'mjc:rollingfriction', rolling_fraction),
        ):
            attr = material.GetAttribute(key)
            alternate = material.GetAttribute(alias)
            if (attr and attr.HasAuthoredValueOpinion()) or (
                alternate and alternate.HasAuthoredValueOpinion()
            ):
                continue
            if not attr:
                attr = material.CreateAttribute(key, Sdf.ValueTypeNames.Float)
            attr.Set(fraction * mu * radius)

def tune_revolute(stage, spec, api):
    dt = 1.0 / 240.0
    stiffness = 3.2
    feedback_damping = 0.22
    frequency_floor = stiffness * (dt / 0.5) ** 2
    feedback_floor = feedback_damping * dt
    target_inertia = max(frequency_floor, feedback_floor)
    if target_inertia > 1.3 * feedback_floor:
        return
    critical_damping = 2.0 * math.sqrt(stiffness * target_inertia)

    for joint in api.joint_data(stage):
        if not joint['angular']:
            continue
        inertia = joint['inertia']
        armature = joint['armature']
        if inertia is None or not math.isfinite(inertia) or inertia <= 0.0:
            continue
        if armature is None or not math.isfinite(armature) or armature < 0.0:
            continue
        if inertia + armature >= frequency_floor:
            continue
        damping = joint['damping']
        if damping is None or not math.isfinite(damping):
            continue

        prim = stage.GetPrimAtPath(joint['path'])
        if not prim:
            continue
        armature_key = joint['armature_key'] or 'mjc:armature'
        damping_key = joint['damping_key'] or 'mjc:damping'
        armature_attr = prim.GetAttribute(armature_key)
        if not armature_attr:
            armature_attr = prim.CreateAttribute(armature_key, Sdf.ValueTypeNames.Double)
        armature_attr.Set(target_inertia - inertia)

        if damping < critical_damping:
            damping_attr = prim.GetAttribute(damping_key)
            if not damping_attr:
                damping_attr = prim.CreateAttribute(damping_key, Sdf.ValueTypeNames.Double)
            value = critical_damping
            if damping_key == 'newton:damping':
                value *= math.pi / 180.0
            damping_attr.Set(value)

def tune_tray(stage, spec, api):
    boxes = [(prim, bottom, top, area) for prim, bottom, top, area in api.horizontal(stage)
             if all(math.isfinite(v) for v in (bottom, top, area)) and top > bottom and area > 0]
    if boxes:
        lowest = min(row[1] for row in boxes)
        widest = max(row[3] for row in boxes)
        floors = [row for row in boxes if row[1] == lowest and row[3] == widest]
        if len(floors) == 1:
            floor, bottom, top, area = floors[0]
            tolerance = 1e-6 * (top - bottom)
            adjoining = any(other_area < area and abs(other_bottom - top) <= tolerance
                            for _, other_bottom, _, other_area in boxes)
            attr = floor.GetAttribute('mjc:solimp')
            impedance = attr.Get() if attr else None
            if (adjoining and isinstance(impedance, (Vt.DoubleArray, Vt.FloatArray))
                    and len(impedance) == 5 and all(math.isfinite(v) for v in impedance)):
                dmin, dmax, width, midpoint, power = impedance
                if (0.0001 <= dmin < dmax <= 0.9999 and width > 0
                        and 0.0001 < midpoint <= 0.9999 and power > 1):
                    upper = api.split_box(stage, floor, 0.75)
                    curve = [dmin, dmax, width, max(0.0001, 0.25 * midpoint), power]
                    if isinstance(impedance, Vt.DoubleArray):
                        values = Vt.DoubleArray(curve)
                    else:
                        values = Vt.FloatArray(curve)
                    upper.GetAttribute('mjc:solimp').Set(values)
