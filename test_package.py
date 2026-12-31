"""Regression checks for episode artifacts and publication boundaries."""
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import zipfile
import package


class Downloads(unittest.TestCase):
    def test_catalog(self):
        for spec in package.ROOT.glob('*/episode.json'):
            with self.subTest(spec=spec), TemporaryDirectory() as temp:
                a = package.package(spec.parent.name, Path(temp)/'a')
                b = package.package(spec.parent.name, Path(temp)/'b')
                data = json.loads((a/'download.json').read_text())
                archive = (a/data['archive']).read_bytes()
                self.assertEqual(archive, (b/data['archive']).read_bytes())
                self.assertEqual(hashlib.sha256(archive).hexdigest(), data['sha256'])
                with zipfile.ZipFile(a/data['archive']) as z:
                    root = Path(data['archive']).stem + '/'
                    self.assertEqual(set(z.namelist()), {root+n for n in
                        json.loads(spec.read_text())['files']+['LICENSE']})
                    for path in data['individual']:
                        self.assertEqual(z.read(root+path), (a/Path(path).name).read_bytes())
                    for file in z.namelist():
                        if file.endswith('project.json'):
                            project = json.loads(z.read(file))
                            for name in [project['source'], *project['build']['sources'],
                                         *project['build']['headers']]:
                                self.assertIn(file[:-12]+name, z.namelist())

    def test_exclusions(self):
        with TemporaryDirectory() as d:
            folder = Path(d).resolve()
            for name in ['notes.md', '.env', 'private.mp4', 'model.step']:
                (folder/name).touch()
            for paths in [['../notes.md'], ['.env'], ['private.mp4'], ['notes.md']*2]:
                with self.assertRaises(ValueError):
                    package.files(folder, paths)
            self.assertEqual(package.files(folder, ['model.step']), ['model.step'])
            (folder/'link.md').symlink_to(folder/'notes.md')
            with self.assertRaises(ValueError):
                package.files(folder, ['link.md'])


if __name__ == '__main__':
    unittest.main()
