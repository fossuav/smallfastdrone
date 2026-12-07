#!/usr/bin/env python3
"""Check what an upgrade does to saved parameters, by table index and type.

AP_Param finds a saved value by its table, its index in that table and its
storage type, never by name (AP_Param::scan() matches key, group_element and
type). So between two builds:

  CROSS-LOAD  an index now names another parameter of the same storage type
              that also still exists elsewhere: the new parameter loads the
              old one's saved value. Nothing reports it.
  MOVED       a parameter's index changed: its saved value is not found and
              it comes back at its default.
  TYPE        a parameter's storage type changed at the same index: its saved
              value is not found.
  RENAMED     an index now has a name no old parameter had, with the same type,
              and the old name is gone: the saved value carries over. Right
              for a rename; for a new parameter given a retired index it is a
              cross-load too.
  REMOVED     a parameter, or a whole group, is gone.
  KEY         one of Copter's top-level k_param keys changed value: every
              parameter under it moves.

CROSS-LOAD and MOVED fail the check unless the new build converts the value
(AP_Param::convert_old_parameters() and friends), which this does not see:
read each and decide. SFD's own record of what each index has held on a
shipped build is the "Parameter indices" table in REFRESH_NOTES.md (ARCH-22).

Usage (from the repo root), the new build first and every release to check
it against after it:
    Tools/SFD/param_index_check.py SmallFastDrone-4.7-beta SmallFastDrone-V4.7.2
    Tools/SFD/param_index_check.py NEW OLD1 OLD2 --all    # also list RENAMED and REMOVED
"""

import argparse
import re
import subprocess
import sys

DIRS = ('libraries', 'ArduCopter')
SKIP = ('libraries/SITL/', '/tests/', '/examples/', 'libraries/AP_HAL_ChibiOS/hwdef/')
TABLE = re.compile(
    r'GroupInfo\s+(?P<cls>\w+)::(?P<tbl>\w+)\s*\[\s*\]\s*=\s*\{(?P<body>.*?)\n\};', re.S)
ENTRY = re.compile(
    r'\bAP_(?P<kind>GROUPINFO\w*|SUBGROUPINFO|SUBGROUPPTR|SUBGROUPVARPTR|SUBGROUPEXTENSION|NESTEDGROUPINFO)'
    r'\s*\((?P<args>[^;]*?)\)\s*,', re.S)
GSCALAR = re.compile(r'\b(?P<kind>[AG](?:SCALAR|GROUP|OBJECT|OBJECTN|OBJECTPTR|OBJECTVARPTR))\s*\((?P<args>[^;]*?)\)\s*,',
                     re.S)
TYPES = {'AP_Int8': 'int8', 'AP_Int16': 'int16', 'AP_Int32': 'int32', 'AP_Float': 'float',
         'AP_Vector3f': 'vector3f', 'AP_Enum': 'int8', 'AP_Enum16': 'int16'}


class Tree:
    """Source files of one git ref, read once through git cat-file --batch."""

    def __init__(self, ref):
        self.ref = ref
        names = subprocess.run(['git', 'ls-tree', '-r', '--name-only', ref, '--', *DIRS],
                               capture_output=True, text=True, check=True).stdout.split()
        self.paths = [p for p in names if p.endswith(('.cpp', '.h')) and not any(s in '/' + p for s in SKIP)]
        batch = ''.join('%s:%s\n' % (ref, p) for p in self.paths).encode()
        proc = subprocess.run(['git', 'cat-file', '--batch'], input=batch, capture_output=True, check=True)
        out, i = proc.stdout, 0
        self.files = {}
        for p in self.paths:
            nl = out.index(b'\n', i)
            size = int(out[i:nl].split()[2])
            self.files[p] = out[nl + 1:nl + 1 + size].decode('utf-8', 'replace')
            i = nl + 1 + size + 1
        self._decls = {}

    def member_type(self, cls, member):
        """Storage type of cls's member, from the headers that declare cls."""
        if cls not in self._decls:
            pat = re.compile(r'\b(?:class|struct)\s+%s\b[^;{]*\{' % re.escape(cls))
            self._decls[cls] = [src for p, src in self.files.items() if p.endswith('.h') and pat.search(src)]
        m = re.compile(r'\b(AP_\w+)(?:<[^>]*>)?\s+%s\s*(?:\[[^\]]*\])?\s*(?:;|=|\{)' % re.escape(member))
        for src in self._decls[cls]:
            d = m.search(src)
            if d:
                return TYPES.get(d.group(1), d.group(1))
        return '?'


def split_args(s):
    out, depth, cur = [], 0, ''
    for ch in s:
        depth += ch in '({[<'
        depth -= ch in ')}]>'
        if ch == ',' and depth == 0:
            out.append(cur.strip())
            cur = ''
        else:
            cur += ch
    out.append(cur.strip())
    return out


def unquote(s):
    m = re.search(r'"([^"]*)"', s)
    return m.group(1) if m else s


def tables(tree):
    """{'Class::table': {idx: {(name, type), ...}}}; a set, as #if branches can share an index."""
    out = {}
    for p, src in tree.files.items():
        if not p.endswith('.cpp') or 'GroupInfo' not in src:
            continue
        for t in TABLE.finditer(src):
            cls = t.group('cls')
            tab = out.setdefault('%s::%s' % (cls, t.group('tbl')), {})
            for e in ENTRY.finditer(t.group('body')):
                kind, a = e.group('kind'), split_args(e.group('args'))
                if kind.startswith('GROUPINFO') and len(a) >= 4:
                    name, idx, typ = unquote(a[0]), a[1], tree.member_type(cls, a[3])
                elif kind in ('SUBGROUPINFO', 'SUBGROUPPTR', 'SUBGROUPVARPTR') and len(a) >= 5:
                    name, idx, typ = unquote(a[1]), a[2], 'group ' + a[4]
                elif kind == 'SUBGROUPEXTENSION' and len(a) >= 2:
                    name, idx, typ = '(extension)', a[1], 'group extension'
                elif kind == 'NESTEDGROUPINFO' and len(a) >= 2:
                    name, idx, typ = '(nested %s)' % a[0], a[1], 'group ' + a[0]
                else:
                    continue
                if idx.isdigit():
                    tab.setdefault(int(idx), set()).add((name, typ))
    return out


def kparams(tree):
    """Copter's top-level parameters: name -> (k_param value, type)."""
    src = tree.files['ArduCopter/Parameters.h']
    m = re.search(r'enum\s*\{(?P<body>[^}]*?k_param_format_version.*?)\};', src, re.S)
    body = re.sub(r'/\*.*?\*/', '', re.sub(r'//[^\n]*', '', m.group('body')), flags=re.S)
    keys, val = {}, -1
    for item in body.replace('\n', ',').split(','):
        item = item.strip()
        if not item or item.startswith('#'):
            continue
        if '=' in item:
            n, v = [x.strip() for x in item.split('=', 1)]
            val = int(v, 0) if re.fullmatch(r'-?(0x)?[0-9a-fA-F]+', v) else keys.get(v, val + 1)
        else:
            n, val = item, val + 1
        keys[n] = val
    out = {}
    cpp = tree.files['ArduCopter/Parameters.cpp']
    info = re.search(r'AP_Param::Info\s+Copter::var_info\s*\[\s*\]\s*=\s*\{(?P<body>.*?)\n\};', cpp, re.S)
    for e in GSCALAR.finditer(info.group('body')):
        kind, a = e.group('kind'), split_args(e.group('args'))
        if len(a) < 2:
            continue
        # GOBJECTN(object, key name, "NAME", class) names its key apart from the object
        member, name = (a[1], unquote(a[2])) if kind == 'GOBJECTN' and len(a) >= 3 else (a[0], unquote(a[1]))
        key = keys.get('k_param_' + member)
        typ = tree.member_type('Parameters', member) if kind.endswith('SCALAR') else 'group'
        out[name] = (key, typ)
    return out


def compare(new, old, show_all):
    """Lines describing what loading old's saved parameters into new does; True if any must be read."""
    tn, to = tables(new), tables(old)
    bad = False
    for key in sorted(set(tn) | set(to)):
        a, b = to.get(key, {}), tn.get(key, {})
        if not a:
            continue
        names_new = {n: (i, t) for i, s in b.items() for n, t in s}
        names_old = {n: (i, t) for i, s in a.items() for n, t in s}
        lines = []
        for name, (i_old, t_old) in sorted(names_old.items(), key=lambda kv: kv[1][0]):
            here = b.get(i_old, set())
            if name in names_new:
                i_new, t_new = names_new[name]
                if i_new != i_old:
                    lines.append(('MOVED', '%s idx %d -> %d: comes back at its default' % (name, i_old, i_new)))
                elif t_new != t_old:
                    lines.append(('TYPE', '%s %s -> %s: comes back at its default' % (name, t_old, t_new)))
            for n2, t2 in sorted(here):
                # a group at an old scalar's index: its own index 0 has the scalar's group_element
                if t2.startswith('group ') and not t_old.startswith('group '):
                    sub = tn.get(t2.split()[1] + '::var_info', {}).get(0, set())
                    for n3, t3 in sorted(sub):
                        if t3 == t_old:
                            lines.append(('CROSS-LOAD', '%s%s (index 0 of the group now at idx %d) loads the saved %s'
                                          % (n2, n3, i_old, name)))
                if n2 == name or t2 != t_old:
                    continue
                if n2 in names_old:
                    lines.append(('CROSS-LOAD', '%s now at idx %d (%s) loads the saved %s' % (n2, i_old, t2, name)))
                else:
                    lines.append(('RENAMED', '%s -> %s at idx %d loads the saved %s: right for a rename, '
                                  'wrong for a new parameter' % (name, n2, i_old, name)))
            if name not in names_new and not any(t2 == t_old and n2 not in names_old for n2, t2 in here):
                lines.append(('REMOVED', '%s idx %d (%s)' % (name, i_old, t_old)))
        shown = [(k, s) for k, s in lines if show_all or k != 'REMOVED']
        if shown:
            print('== %s' % key)
            for k, s in shown:
                print('   %-10s %s' % (k, s))
        bad |= any(k in ('CROSS-LOAD', 'MOVED', 'TYPE') for k, _ in lines)
    kn, ko = kparams(new), kparams(old)
    klines = []
    for name, (k_old, t_old) in sorted(ko.items()):
        if k_old is None or name not in kn or kn[name][0] is None:
            continue
        if kn[name][0] != k_old:
            klines.append('KEY        %s k_param %s -> %s: everything under it moves' % (name, k_old, kn[name][0]))
        elif kn[name][1] != t_old:
            klines.append('TYPE       %s %s -> %s' % (name, t_old, kn[name][1]))
    for k_old in sorted({k for k, _ in ko.values() if k is not None}):
        olds = [n for n, (k, _) in ko.items() if k == k_old]
        news = [n for n, (k, _) in kn.items() if k == k_old]
        for n2 in news:
            if n2 not in olds and n2 in ko:
                klines.append('CROSS-LOAD %s now at k_param %s loads the saved %s' % (n2, k_old, ', '.join(olds)))
    if klines:
        print('== Copter top-level parameters')
        for line in klines:
            print('   ' + line)
        bad = True
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('new', help='the build users upgrade to')
    ap.add_argument('old', nargs='+', help='the releases users upgrade from')
    ap.add_argument('--all', action='store_true', help='also list removed parameters')
    args = ap.parse_args()
    new = Tree(args.new)
    bad = False
    for ref in args.old:
        print('##### upgrading from %s to %s' % (ref, args.new))
        bad |= compare(new, Tree(ref), args.all)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
