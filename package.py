"""Build a reproducible viewer ZIP and a static website manifest."""
import hashlib
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent
REPO = 'https://github.com/CVMStudioLabs/projects'
TYPES = {'.md', '.pdf', '.png', '.csv', '.c', '.bas', '.json', '.h', '.txt',
         '.uf2', '.zip', '.stl', '.step', '.3mf', '.scad', '.kicad_pcb', '.kicad_sch', '.cir'}


def files(folder, names):
    """Accept only regular files named explicitly under this episode."""
    result = {}
    for name in names:
        path = folder / name
        if (not re.fullmatch(r'[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*[.][A-Za-z0-9_]+', name)
                or path.suffix.lower() not in TYPES or not path.is_file()
                or path.resolve() != path or name.lower() in result):
            raise ValueError(name)
        result[name.lower()] = name
    return list(result.values())


def package(slug, out):
    """Use a fresh directory for each tag. Keep page links stable across releases."""
    if not re.fullmatch(r'[0-9]{3}-[a-z0-9]+(?:-[a-z0-9]+)*', slug):
        raise ValueError(slug)
    folder = ROOT / slug
    spec = json.loads((folder / 'episode.json').read_text())
    version = spec['version']
    if not re.fullmatch(r'[0-9]+[.][0-9]+[.][0-9]+', version):
        raise ValueError(version)
    names = files(folder, spec['files'])
    if not {'README.md', 'README.pdf', 'project-qr.png'} <= set(names):
        raise ValueError('Incomplete viewer guide')
    tag = f'{slug}-v{version}'
    dest = out / tag
    dest.mkdir(parents=True, exist_ok=False)
    stem = 'CVM-' + tag
    archive = dest / (stem + '.zip')
    with ZipFile(archive, 'x') as z:
        for name in sorted(['LICENSE'] + names):
            src = (ROOT if name == 'LICENSE' else folder) / name
            entry = ZipInfo(stem + '/' + name)
            entry.external_attr = 0o100644 << 16
            z.writestr(entry, src.read_bytes())
    with ZipFile(archive) as z:
        if z.testzip():
            raise ValueError('Invalid archive')
    sha = hashlib.sha256(archive.read_bytes()).hexdigest()
    (dest / (archive.name + '.sha256')).write_text(f'{sha}  {archive.name}\n')
    for name in spec['individual']:
        if name not in names:
            raise ValueError(name)
        with (dest / Path(name).name).open('xb') as f:
            f.write((folder / name).read_bytes())
    record = dict(slug=slug, version=version, size=archive.stat().st_size,
                  sha256=sha, archive=archive.name, individual=spec['individual'],
                  page=f'https://cvmstudio.org/projects/{slug}/',
                  release=f'{REPO}/releases/download/{tag}/')
    (dest / 'download.json').write_text(json.dumps(record, indent=2) + '\n')
    return dest


if __name__ == '__main__':
    print(package(sys.argv[1], ROOT/'build'))
