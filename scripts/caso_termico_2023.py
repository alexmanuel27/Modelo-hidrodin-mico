"""Package the original 2023 central run with extra output for the Landsat comparison."""
from pathlib import Path
import hashlib
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
FIELDS = [5, 6, 7, 8, 9, 10, 15, 18, 25, 26]


def prepare(src, dest):
    config = (src / 'param.nml').read_text()
    def set_value(name, old, new):
        nonlocal config
        config, count = re.subn(rf'(?m)^(\s*{re.escape(name)}\s*=\s*){re.escape(str(old))}(?=\s|$)',
                                rf'\g<1>{new}', config)
        if count != 1:
            raise ValueError(f'Unexpected setting: {name}')
    for name, old, new in [('start_year', 2023, 2023), ('dt', '100.0', '100.0'),
                           ('ihot', 0, 0), ('rnday', '120.0', '120.0'), ('utc_start', 0, 0),
                           ('nspool', 144, 18), ('nhot', 0, 1), ('nhot_write', 8640, 17280)]:
        set_value(name, old, new)
    for idx in FIELDS:
        set_value(f'iof_hydro({idx})', 0, 1)
    dest.mkdir(parents=True, exist_ok=False)
    (dest / 'param.nml').write_text(config)
    for f in src.iterdir():
        if f.is_file() and f.suffix in ('.th', '.gr3', '.ll', '.in', '.ic', '.prop'):
            shutil.copyfile(f, dest/f.name)
    shutil.copytree(src/'sflux', dest/'sflux', ignore=shutil.ignore_patterns('.*'))
    shutil.copyfile(ROOT/'cluster/termico_2023.sh', dest/'run.sh')
    files = sorted(p for p in dest.rglob('*') if p.is_file())
    assert len(list((dest/'sflux').glob('*.nc'))) == 18
    assert (dest/'vgrid.in').read_text().splitlines()[1].startswith('16 ')
    with (dest/'inputs.sha256').open('w') as stream:
        for path in files:
            stream.write(f'{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(dest)}\n')


if __name__ == '__main__':
    prepare(ROOT/'runs/anios/m0012', Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'runs/termico_2023_v5')
