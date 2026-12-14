def checks(stage, spec, api):
    if spec.get('kind') != 'joint':
        return []

    errors = []
    for issue in api.section_issues(stage, spec):
        field = issue.get('field')
        detail = f"Correct {field} to the authored specification. {issue.get('detail', '')}"
        if field == 'chamber_profile':
            nominal = str(spec.get('nominal_chamber_mm'))
            detail += (
                f" Use the nominal inner diameter {nominal} mm to construct a real coaxial annular bore. "
                "Verify closed nested inner and outer sections continuously over the full stroke, "
                "including both endpoints. For a new regular polygon use Rmesh=Rtarget/cos(pi/N). "
                "For an already measured across-flats profile use one radial target/measured correction. "
                "Apply only one correction."
            )
            calibration = issue.get('calibration') or {}
            if calibration.get('scale') is not None:
                detail += (
                    f" Calibration reports target {calibration.get('target_mm')} mm, measured "
                    f"{calibration.get('measured_mm')} mm and radial scale {calibration['scale']}."
                )
        errors.append(detail)

    for mesh in api.mesh_defects(stage):
        errors.append(
            f"Mesh {mesh['path']} has {mesh['degenerate_or_duplicate']} degenerate or duplicate faces, "
            f"{mesh['nonmanifold_or_open']} nonmanifold or open edges, {mesh['tiny']} tiny components, "
            f"and {mesh['invalid_solids']} invalid solids. Rebuild as separate closed, consistently "
            "outward-wound solids with finite positive volume and no shared or duplicate faces. "
            "Preserve functional openings and material boundaries."
        )

    for link in api.link_audit(stage):
        solids = link['closed_solids']
        open_edges = link['open_edges']
        nonmanifold_edges = link['nonmanifold_edges']
        if solids < 1:
            errors.append(
                f"Link {link['link']} has {solids} closed solids, {open_edges} open edges, and "
                f"{nonmanifold_edges} nonmanifold edges after welding. Rebuild its material as "
                "separate noncoincident closed shells while preserving all working openings."
            )

    envelope = api.envelope(stage, 25)
    rows = envelope.get('rows') or []
    defects = envelope.get('defects') or []
    expected = envelope.get('expected')
    for defect in defects:
        errors.append(
            f"Envelope geometry defect {defect}. Rebuild the identified component as a closed, "
            "outward-wound solid with positive volume and physical thickness. Preserve openings "
            "and put surface markings on the solid's faces."
        )
    if not envelope.get('complete') or defects or not rows or len(rows) != expected:
        errors.append(
            f"Joint envelope incomplete with {len(rows)} of {expected} expected rows. Resolve "
            "blocking geometry defects and supply auditable visual and enabled collision solids "
            "for each adjacent link pair at all 25 poses, including both travel endpoints."
        )
        return errors

    for field, label, limit in (('penetration_mm', 'nominal', 0.15),
                                ('perturbed_mm', 'perturbed', 0.20)):
        peaks = {}
        for row in rows:
            pair = (row['joint'], row['link_a'], row['link_b'], row['kind'])
            value = row.get(field)
            if value is None or not math.isfinite(value):
                errors.append(
                    f"Joint {pair[0]} has an invalid {label} {pair[3]} overlap measurement for "
                    f"{pair[1]} and {pair[2]} at {row['joint_value']} {row['unit']}. "
                    "Repair the participating solids and repeat the complete envelope."
                )
            elif value > limit and (pair not in peaks or value > peaks[pair][field]):
                peaks[pair] = row

        for (joint, link_a, link_b, kind), row in peaks.items():
            perturbation = row.get('perturbation') if label == 'perturbed' else 'none'
            witness = row.get('point_a_mm')
            errors.append(
                f"Joint {joint} has peak {label} {kind} overlap {row[field]:.6g} mm "
                f"above {limit:.2f} mm between {link_a} and {link_b} at "
                f"{row['joint_value']} {row['unit']}, perturbation {perturbation}, "
                f"witness in the first link frame (mm) {witness if witness is not None else 'unavailable'}. "
                "Rebuild the interfering region of the mating profiles using the reported pose "
                "and witness. Preserve the specified fit, joint frames, and travel limits."
            )
    return errors
