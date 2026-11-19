#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Optional consistency checks on an explicitly authored subset, not on prose."""
import argparse
from datetime import date
from graphlib import CycleError, TopologicalSorter
from itertools import combinations, product
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = Path(__file__).with_name('smt_subset.json')


def unique(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError(f'duplicate key: {k}')
        result[k] = v
    return result


def fields(obj, required, optional=()):
    if not isinstance(obj, dict) or not set(required) <= obj.keys() <= set(required) | set(optional):
        raise ValueError(f'expected {required}, optional {optional}; got {obj!r}')


def names(values):
    if (not isinstance(values, list) or not all(isinstance(v, str) and v for v in values)
            or len(set(values)) != len(values)):
        raise ValueError(f'expected distinct names: {values!r}')
    return values


def skill_paths():
    return {p.parent.name: p for folder in ('00-kapa-start', 'rules', 'laws', 'appraisal-practice-standards')
            for p in (ROOT / folder).rglob('SKILL.md')}


def day(value):
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d\d-\d\d', value):
        raise ValueError(f'expected ISO calendar date: {value!r}')
    return date.fromisoformat(value).toordinal()


def check_guard(guard, domains, label, concrete=False):
    if not isinstance(guard, dict):
        raise ValueError(f'{label}: expected facts object')
    for key, value in guard.items():
        options = names(value if isinstance(value, list) and not concrete else [value])
        if not options or key not in domains or set(options) - set(domains[key]):
            raise ValueError(f'{label}: invalid {key}={value}')


def validate(data):
    fields(data, ('schema', 'domains', 'actions', 'skills', 'timelines'), ('cases', 'exclusive', 'baseline'))
    if data['schema'] != 1 or not isinstance(data['timelines'], dict) or not all(
            isinstance(data[k], dict) and data[k] for k in ('domains', 'skills')):
        raise ValueError('expected v1 model with domains, skills and timelines')
    domains = data['domains']
    if not all(names(v) for v in domains.values()):
        raise ValueError('empty domain')
    paths = skill_paths()
    actions = set(names(data['actions'])) | {'read:' + s for s in paths}
    rules = {}
    for skill, group in data['skills'].items():
        if skill not in paths or not isinstance(group, list) or not group:
            raise ValueError(f'unknown or empty skill: {skill}')
        texts = {}
        for r in group:
            fields(r, ('id', 'quote', 'applies_when'), ('requires', 'forbids', 'overrides', 'source'))
            source = r.get('source', 'SKILL.md')
            if source not in ('source.md', 'SKILL.md'):
                raise ValueError(f'{skill}: unsupported source')
            if source not in texts:
                texts[source] = paths[skill].with_name(source).read_text(encoding='utf-8')
            text = texts[source]
            rid = r['id']
            if not isinstance(rid, str) or not rid or rid in rules:
                raise ValueError(f'invalid or duplicate rule id: {rid}')
            if not isinstance(r['quote'], str) or not r['quote'] or r['quote'] not in text:
                raise ValueError(f'{skill}/{rid}: source quote missing')
            check_guard(r['applies_when'], domains, rid)
            used = set(names(r.get('requires', []))) | set(names(r.get('forbids', [])))
            if not used or used - actions:
                raise ValueError(f'{rid}: missing or unknown action {used - actions}')
            names(r.get('overrides', []))
            rules[rid] = dict(r, skill=skill)
    for rid, r in rules.items():
        if set(r.get('overrides', [])) - rules.keys():
            raise ValueError(f'{rid}: unknown override target')
    groups = data.get('exclusive', {})
    if not isinstance(groups, dict):
        raise ValueError('exclusive must be a mapping')
    for label, group in groups.items():
        fields(group, ('when', 'actions'))
        check_guard(group['when'], domains, label)
        choices = names(group['actions'])
        if len(choices) < 2 or set(choices) - actions:
            raise ValueError(f'{label}: expected at least two known alternatives')
    if 'cases' in data or 'baseline' in data:
        if not isinstance(data.get('cases'), dict) or not data['cases']:
            raise ValueError('expected named cases')
        base = data.get('baseline')
        check_guard(base, domains, 'baseline', concrete=True)
        if base.keys() != domains.keys():
            raise ValueError('baseline must specify every fact')
        for label, case in data['cases'].items():
            fields(case, ('facts', 'expect'), ('review_gap',))
            check_guard(case['facts'], domains, label, concrete=True)
            if not names(case['expect']) or set(case['expect']) - actions:
                raise ValueError(f'{label}: expected known actions')
            if 'review_gap' in case and not isinstance(case['review_gap'], str):
                raise ValueError(f'{label}: expected a review note')
    for stream, t in data['timelines'].items():
        fields(t, ('window', 'intervals'))
        if not re.fullmatch(r'[a-z0-9-]+/[a-z0-9-]+', stream):
            raise ValueError(f'invalid series: {stream}')
        start, end = map(day, t['window'])
        if end <= start or not isinstance(t['intervals'], list):
            raise ValueError(f'{stream}: invalid coverage window or rows')
        seen = set()
        for row in t['intervals']:
            fields(row, ('lsiSeq', 'efYd', 'valid_from', 'valid_to'))
            key = row['lsiSeq'], row['efYd']
            day(row['efYd'])
            if (not re.fullmatch(r'[0-9]+', row['lsiSeq']) or key in seen
                    or day(row['valid_from']) >= day(row['valid_to'])):
                raise ValueError(f'{stream}: invalid interval or duplicate identity: {key}')
            seen.add(key)
    return rules


def witness(z, constraints, variables):
    solver = z.Solver()
    solver.add(*constraints)
    answer = solver.check()
    if answer == z.unsat:
        return None
    if answer != z.sat:
        raise ValueError(f'solver inconclusive: {solver.reason_unknown()}')
    model = solver.model()
    return {name: model.eval(var, model_completion=True).as_long() for name, var in variables.items()}


def action_conflicts(z, rules, domains, groups=None, facts=None, required=None):
    # A static, strict ranking of rule IDs, not a graph of citations/calls.
    # A higher rule defeats a lower one only when active on the same action.
    sorter = TopologicalSorter({i: r.get('overrides', []) for i, r in rules.items()})
    try:
        order = list(sorter.static_order())
    except CycleError as e:
        return ['precedence-cycle: ' + ' -> '.join(reversed(e.args[1])) + ' (static ranking)']
    below = {}
    for i in order:
        below[i] = set(rules[i].get('overrides', []))
        below[i].update(*(below[j] for j in rules[i].get('overrides', [])))
    vars_ = {k: z.Int(k) for k in domains}
    bounds = [z.And(vars_[k] >= 0, vars_[k] < len(v)) for k, v in domains.items()]
    def guard(when):
        return z.And(*[z.Or(*[vars_[k] == domains[k].index(v) for v in
                              (values if isinstance(values, list) else [values])]) for k, values in when.items()])

    if facts is not None:
        bounds.append(guard(facts))
    guards = {i: guard(r['applies_when']) for i, r in rules.items()}
    errors = []
    selected = {}
    for action in sorted({a for r in rules.values() for a in r.get('requires', []) + r.get('forbids', [])}):
        pos, neg = ([i for i, r in rules.items() if action in r.get(side, [])] for side in ('requires', 'forbids'))
        selected[action] = z.Or(*[z.And(guards[i], *(z.Not(guards[j]) for j in set(pos + neg)
                                                       if i in below[j])) for i in pos])
        for a, b in product(pos, neg):
            # Both must survive all applicable higher rules, including a third one.
            higher = [i for i in set(pos + neg) if a in below[i] or b in below[i]]
            relevant = sorted({k for i in [a, b, *higher] for k in rules[i]['applies_when']})
            model = witness(z, [*bounds, guards[a], guards[b], *(z.Not(guards[i]) for i in higher)],
                            {k: vars_[k] for k in relevant})
            if model is not None:
                situation = ', '.join(f'{k}={domains[k][v]}' for k, v in model.items()) or 'any situation'
                errors.append(f'obligation-conflict: {action}: {rules[a]["skill"]}/{a} requires; '
                              f'{rules[b]["skill"]}/{b} forbids; {situation}')
    if required is not None:
        required.update(a for a, flag in selected.items() if witness(z, [*bounds, flag], {}) is not None)
    for label, group in (groups or {}).items():
        scope = [*bounds, guard(group['when'])]
        choices = group['actions']
        flags = [selected.get(action, z.BoolVal(False)) for action in choices]
        keys = sorted(set(group['when']).union(*(r['applies_when'].keys() for r in rules.values()
                      if set(choices).intersection(r.get('requires', []) + r.get('forbids', [])))))
        variables = {k: vars_[k] for k in keys}

        def describe(model):
            return ', '.join(f'{k}={domains[k][v]}' for k, v in model.items()) or 'any situation'

        for kind, query in [('route-gap', z.Not(z.Or(*flags))), ('route-ambiguous', z.AtLeast(*flags, 2))]:
            model = witness(z, [*scope, query], variables)
            if model is not None:
                active = [a for a, flag in zip(choices, flags) if witness(z, [*scope, guard(
                    {k: domains[k][v] for k, v in model.items()}), flag], {}) is not None]
                errors.append(f'{kind}: {label} selected={active}; {describe(model)}')
        if facts is None:  # No single fixture is expected to take every permitted route.
            for action, flag in zip(choices, flags):
                if witness(z, [*scope, flag], {}) is None:
                    example = witness(z, scope, variables)
                    errors.append(f'dead-route: {label}/{action}; no enabling assignment; '
                                  f'scope example: {describe(example) if example is not None else "empty scope"}')
    return errors


def timeline_conflicts(z, series):
    errors = []
    for stream, t in series.items():
        d = z.Int('as_of_day')
        lo, hi = map(day, t['window'])
        inside = z.And(lo <= d, d < hi)
        rows = t['intervals']
        active = [z.And(day(r['valid_from']) <= d, d < day(r['valid_to'])) for r in rows]

        def report(kind, query, details):
            result = witness(z, [inside, query], {'date': d})
            if result is not None:
                errors.append(f'{kind}: {stream} on {date.fromordinal(result["date"])}: {details}')

        for i, j in combinations(range(len(rows)), 2):
            keys = [f'{r["lsiSeq"]}@{r["efYd"]}' for r in (rows[i], rows[j])]
            report('version-overlap', z.And(active[i], active[j]), ' and '.join(keys))
        report('version-gap', z.Not(z.Or(*active)), 'no declared version')
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model', type=Path, nargs='?', default=DEFAULT)
    args = parser.parse_args(argv)
    try:
        import z3
    except ImportError:
        print('Optional dependency missing: install z3-solver in a separate virtual environment.', file=sys.stderr)
        return 2
    try:
        data = json.loads(args.model.read_text(encoding='utf-8'), object_pairs_hook=unique)
        rules = validate(data)
        groups = data.get('exclusive', {})
        issues = action_conflicts(z3, rules, data['domains'], groups) + timeline_conflicts(z3, data['timelines'])
        for label, case in data.get('cases', {}).items():
            facts = {**data['baseline'], **case['facts']}
            fired = [i for i, r in rules.items() if all(facts[k] in (v if isinstance(v, list) else [v])
                                                       for k, v in r['applies_when'].items())]
            required = set()
            findings = action_conflicts(z3, rules, data['domains'], groups, facts, required)
            scenario = ', '.join(f'{k}={v}' for k, v in facts.items() if v != data['baseline'][k]) or 'baseline'
            missing = sorted(set(case['expect']) - required)
            if missing:
                findings.append(f'missing-requirement: {missing}; {scenario} (other facts at baseline)')
            print(f'case {label}: {"CONFLICT" if findings else "PASS"}; guards={",".join(fired) or "none"}; '
                  f'requires={",".join(sorted(required)) or "none"}')
            if 'review_gap' in case:
                print(f'  source-review (not a solver conflict): {case["review_gap"]}; '
                      f'{scenario} (other facts at baseline)')
            issues.extend(f'{label}: {issue}' for issue in findings)
    except (ValueError, TypeError, OSError) as e:
        print(f'invalid model: {e}', file=sys.stderr)
        return 2
    for issue in issues:
        print(issue)
    print(f'modeled skills: {len(data["skills"])}  rules: {len(rules)}  timelines: {len(data["timelines"])}'
          f'  findings: {len(issues)}')
    return int(bool(issues))


if __name__ == '__main__':
    sys.exit(main())
