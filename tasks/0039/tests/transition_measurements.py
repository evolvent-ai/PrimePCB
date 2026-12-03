"""Pair threshold crossings on the same waveform transition."""
import math
import re

ROW = re.compile(r'^\s*(\d+)\s+([-+0-9.eE]+)\s+([-+0-9.eE]+)\s*$')


def printed_trace(stdout):
    rows = {}
    for line in stdout.splitlines():
        match = ROW.fullmatch(line)
        if match:
            time, value = float(match[2]), float(match[3])
            if math.isfinite(time) and math.isfinite(value):
                rows[int(match[1])] = (time, value)
    points = []
    for i in sorted(rows):
        row = rows[i]
        if points and row[0] < points[-1][0]:
            raise ValueError('Nonmonotonic printed transient trace')
        # Adaptive solver steps can round to an identical printed timestamp.
        # Retain the final sample at that timestamp; do not divide by zero.
        if points and row[0] == points[-1][0]:
            points[-1] = row
        else:
            points.append(row)
    if len(points) < 2:
        raise ValueError('Missing or nonmonotonic printed transient trace')
    return points


def paired_transition(points, rule):
    start, end = float(rule['start_v']), float(rule['end_v'])
    after = float(rule['after_s'])
    direction = 1 if end > start else -1
    pending = None
    for (ta, va), (tb, vb) in zip(points, points[1:]):
        if direction * (vb - va) > 0:
            def crossing(level):
                if direction * (va - level) < 0 <= direction * (vb - level):
                    return ta + (tb - ta) * (level - va) / (vb - va)
                return None
            first, last = crossing(start), crossing(end)
            if first is not None and first >= after:
                pending = first
            if last is not None and pending is not None and last > pending:
                return dict(duration_s=last-pending, start_s=pending, end_s=last,
                            start_v=start, end_v=end, after_s=after,
                            method='first_completed_same_direction_threshold_pair')
        elif pending is not None and direction * (vb - start) < 0:
            pending = None
    raise ValueError('No complete paired threshold transition after the declared start time')
