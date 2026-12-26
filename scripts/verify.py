"""Offline checks for the published Winston snapshots. Python 3.10+."""
import csv
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
J16 = ROOT / 'Paw160-J16'
TEST = J16 / 'test'


def check(ok, label):
    if not ok:
        raise ValueError(f'Проверка не пройдена — {label}')


def table(filename):
    with filename.open(encoding='utf-8-sig', newline='') as fp:
        return list(csv.reader(fp, delimiter=';'))[1:]


def package(archive, where, count):
    with ZipFile(ROOT / 'downloads' / archive) as z:
        check(z.testzip() is None, archive)
        files = [f for f in z.namelist() if not f.endswith('/')]
        check(len(set(files)) == len(files) == count, archive)
        for f in files:
            p = (where / f).resolve()
            check(p.is_relative_to(where) and p.read_bytes() == z.read(f), f)
    print(f'{archive} • {count} файлов совпали с распакованным комплектом')


def plate(filename, count):
    with ZipFile(filename) as z:
        check(z.testzip() is None, filename)
        doc = ET.fromstring(z.read('3D/3dmodel.model'))
        check(doc.get('unit') == 'millimeter', filename)
        parts = doc.findall('.//{*}build/{*}item')
        check(len(parts) == count, filename)


def main():
    mini = ROOT / 'Winston-Mini'
    package('Winston-Mini.zip', mini, 9)
    plate(mini / 'Winston-Stand.3mf', 3)
    package('Paw160-kit.zip', ROOT / 'archive/Paw160', 14)
    package('Paw160-J16-kit.zip', ROOT, 76)
    plate(ROOT / 'archive/Paw160/Paw160-A1.3mf', 10)
    plate(J16 / 'Paw160-J16-A1.3mf', 9)
    mesh = table(TEST / 'mesh.csv')
    check(len(mesh) == len(list((J16 / 'STL').glob('*.stl'))) == 28, 'STL')
    check(all(int(t[-1]) == 0 for t in mesh), 'рёбра')
    check(len(list((J16 / 'profiles').glob('*.dxf'))) == 17, 'DXF')
    check(len(json.loads((TEST / 'pose.json').read_text())) == 69, 'сборка')
    check(json.loads((TEST / 'clashes.json').read_text()) == [], 'пересечения')
    check('invalid []' in (TEST / 'step.txt').read_text(), 'STEP')
    poses = table(TEST / 'clearance.csv')
    check(len(poses) == 62 and sum(int(t[2]) for t in poses) == 21142, 'выборка')
    check(min(float(t[9]) for t in poses) > 7.7, 'просвет')
    check(min(float(t[10]) for t in poses) >= -1e-6, 'колесо')
    check(min(float(t[2]) for t in table(TEST / 'mesh_pair.csv')) > 0, 'профиль')
    for f, n, cols, totals in [
        (J16 / 'Ozon.csv', 27, (6, 7), (27629, 29963)),
        (ROOT / 'workshop/Tools.csv', 13, (3, 4), (16984, 18825)),
        (ROOT / 'archive/Paw160/Ozon.csv', 63, (11, 10), (111526, 119309)),
    ]:
        rows = table(f)
        check(len(rows) == n, f)
        check(tuple(sum(int(t[i]) for t in rows) for i in cols) == totals, f)
    for md in ROOT.rglob('*.md'):
        if md.relative_to(ROOT).parts[0] in ('build', '.venv', '.git'):
            continue
        for href in re.findall(r'\]\(([^)]+)\)', md.read_text(encoding='utf-8')):
            if href.startswith(('https://', 'http://', '#')):
                continue
            check((md.parent / href.split('#')[0]).exists(), f'{md.name} → {href}')
    for line in (ROOT / 'downloads/SHA256SUMS').read_text().splitlines():
        sha, name = line.split('  ', 1)
        check(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == sha, name)
    print('OK • архивы, геометрические отчёты, 3MF, суммы, ссылки и контрольные суммы')


if __name__ == '__main__':
    main()
