"""Reproduce the J16 package in an isolated output directory. No motor or network access."""
from pathlib import Path
import argparse, shutil, subprocess, sys
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

def copytree(src, dest):
    shutil.copytree(src, dest, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))

def build(dst, cad, render):
    dst.mkdir(parents=True, exist_ok=False)
    work = dst / "work"
    copytree(HERE, work)
    kit = work / "kit"
    copytree(ROOT / 'Paw160-J16', kit)
    for name in ('iso', 'reducer', 'brake'):
        shutil.copyfile(ROOT / 'media' / (name + '.png'), work / (name + '.png'))
    def run(*args, cwd=work):
        subprocess.run(args, cwd=cwd, check=True)
    py = sys.executable
    if cad:
        for name in ('paw', 'sections', 'plate', 'check', 'stance', 'weights', 'mesh_pair'):
            run(py, 'src/' + name + '.py', cwd=kit)
        result = subprocess.run([py, '../checkstep.py'], check=True, cwd=kit, capture_output=True, text=True)
        if 'invalid []' not in result.stdout:
            raise RuntimeError(result.stdout)
        (kit / 'test/step.txt').write_text(result.stdout, encoding='utf-8')
    if render:
        run('blender', '--background', '--python-exit-code', '1', '--threads', '4', '--python', str(work / 'render.py'))
    for file in ('shop.py', 'app.py', 'book.py', 'template.py', 'hero.py', 'pack.py'):
        run(py, file)
    run(py, 'build.py', cwd=work / 'toolkit')
    run('node', 'app.test.js')
    run('node', 'check.js', cwd=work / 'toolkit')
    out = work / 'out'
    run('pdftoppm', '-r', '84', '-singlefile', '-png', 'hero.pdf', str(out / 'Paw160-J16'))
    for name in ('Tools.csv', 'Paw160-Tools.html'):
        shutil.copyfile(work / 'toolkit' / name, out / name)
    shutil.copyfile(kit / 'H-Template.pdf', out / 'H-Template.pdf')
    out.rename(dst / 'out')
    print("Output:", dst / 'out')

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--dest', type=Path, default=ROOT / 'build' / 'J16', help='New directory')
    ap.add_argument('--cad', action='store_true', help='Regenerate geometry and run calculations')
    ap.add_argument('--render', action='store_true', help='Render the supplied assembly with Blender')
    args = ap.parse_args()
    build(args.dest.resolve(), args.cad, args.render)
