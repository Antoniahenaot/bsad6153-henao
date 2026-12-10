"""Explain code-selected coverage using existing payloads only; no I/O."""


def shortlist_coverage(coverage, candidates):
    summary = coverage.get('summary', {})
    total = summary.get('unmatched')
    total = total if type(total) is int and total >= 0 else None
    parcels = [x['record_id'] for x in candidates if x.get('reason_code') == 'unmatched_parcel']
    buildings = [x['record_id'] for x in candidates if x.get('reason_code') == 'repeated_building_code']
    if any(type(x) is not int or x < 1 for x in parcels + buildings) or len(set(parcels)) != len(parcels) or len(set(buildings)) != len(buildings):
        raise ValueError('Invalid shortlist IDs')
    if len(parcels) > 3 or len(buildings) > 2 or (total is not None and len(parcels) > total):
        raise ValueError('Inconsistent shortlist coverage')
    excluded = total-len(parcels) if total is not None else None
    lines = []
    if total is None:
        lines.append(f'The shortlist contains {len(parcels)} unmatched parcels; the block total and excluded count are unavailable.')
    else:
        lines.append(f'This block has {total} parcels with no returned building match. The shortlist includes {len(parcels)} of them; {excluded} are outside this shortlist.')
    lines.append('The code selects up to 3 unmatched parcels, starting with the lowest source OBJECTID. This is a repeatable selection rule, not a ranking of severity or importance.')
    if total is not None:
        lines.append('The 3-parcel limit keeps the review small; it does not mean other unmatched parcels have been cleared or reviewed.')
    excluded_ids = None
    rows = coverage.get('rows')
    n = summary.get('parcels')
    # Enumerate exclusions only from an explicitly complete, internally consistent page.
    if coverage.get('truncated') is False and type(n) is int and isinstance(rows, list) and len(rows) == n:
        zero_rows = [x for x in rows if isinstance(x, dict) and type(x.get('building_records')) is int and x['building_records'] == 0]
        ids = [x.get('parcel_id') for x in zero_rows]
        if total is not None and len(ids) == total and all(type(x) is int and x > 0 for x in ids) and len(set(ids)) == total and set(parcels).issubset(ids):
            excluded_ids = sorted(set(ids)-set(parcels))
    if excluded_ids is not None:
        lines.append('Unmatched parcel IDs outside this shortlist: '+(', '.join(map(str, excluded_ids)) if excluded_ids else 'none')+'.')
    else:
        lines.append('A complete excluded-ID list is unavailable from this coverage page; no missing IDs are inferred.')
    lines.append(f'The shortlist also includes {len(buildings)} representative building records with repeated codes (limit 2). One representative per code is chosen by lowest source OBJECTID, then up to 2 representatives by source OBJECTID; the total number of other repeated-code groups is not provided by this query.')
    lines.append('The model may select or reorder only these candidates. Its final proposal may contain fewer items. Unmatched parcels do not prove vacancy; repeated codes do not prove erroneous duplicates.')
    return {'unmatched_parcels_in_block': total, 'shortlisted_unmatched_parcels': len(parcels),
            'unmatched_parcels_outside_shortlist': excluded, 'shortlisted_parcel_ids': parcels,
            'excluded_parcel_ids_if_complete': excluded_ids, 'shortlisted_building_ids': buildings,
            'candidate_count': len(candidates), 'selection_method': 'source_objectid_ascending_with_fixed_limits',
            'explanation': lines}
