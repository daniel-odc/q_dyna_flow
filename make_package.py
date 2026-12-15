"""
Builds the zip to upload to the QGIS plugin repository (https://plugins.qgis.org/plugins/add/):
dist/q_dyna_flow-<version>.zip, holding a single q_dyna_flow/ folder with the files the plugin needs to run.

Only the files committed in Git (HEAD) are packaged: commit first (--working-tree packages the files on disk,
committed or not ignored, to try a version before committing it). Left out: development files (tests, notebooks,
build and translation scripts, .ts sources) and the documentation except docs/help/ (the help pages of the plugin;
the user guide is online). Then checks the zip as the repository does: metadata.txt, LICENSE, no compiled Python
files, size.

    python make_package.py [--working-tree]          (any Python 3, Git in the PATH)
"""
import configparser
import io
import subprocess
import sys
import zipfile
from pathlib import Path

PLUGIN = 'q_dyna_flow'
ROOT = Path(__file__).resolve().parent
MAX_SIZE = 20 * 1024 * 1024     # bytes: the repository refuses larger zips (25 MB), keep a margin

EXCLUDED_DIRS = ('tests/', '_notebooks/', 'img/', '.idea/', 'venv/')
EXCLUDED_FILES = ('.gitignore', '.gitattributes', 'CLAUDE.md', 'compile.bat', 'run_tests.bat', 'requirements.txt',
                  'tutorial_text.md', 'make_package.py', 'i18n/update_translations.py', 'i18n/update_translations.bat')
REQUIRED = ('__init__.py', 'metadata.txt', 'LICENSE', 'icon.png')
METADATA = ('name', 'qgisMinimumVersion', 'description', 'about', 'version', 'author', 'email', 'repository')


def packaged(path):
    """Whether a committed file goes into the zip"""
    if path.startswith('docs/'):
        return path.startswith('docs/help/')
    if path.endswith('.ts') or path.startswith(EXCLUDED_DIRS) or path in EXCLUDED_FILES:
        return False
    return '/test_' not in path and not path.split('/')[-1].startswith('test_')


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, capture_output=True, check=True).stdout


def main(working_tree=False):
    if working_tree:
        listing, read = git('ls-files', '-z', '--cached', '--others', '--exclude-standard', '--', '.'), \
            (lambda f: (ROOT / f).read_bytes())
    else:
        if git('status', '--porcelain', '--untracked-files=no').strip():
            print('Warning: uncommitted changes are not packaged (the zip holds the last commit).')
        listing, read = git('ls-files', '-z', '--', '.'), (lambda f: git('show', f'HEAD:{f}'))
    files = sorted({f for f in listing.decode('utf-8').split('\0') if f and packaged(f) and (ROOT / f).is_file()})
    missing = [f for f in REQUIRED if f not in files]
    if missing:
        sys.exit(f'Missing: {", ".join(missing)}')
    metadata = configparser.ConfigParser()
    metadata.read_string(read('metadata.txt').decode('utf-8'))
    general = metadata['general']
    empty = [key for key in METADATA if not general.get(key, '').strip()]
    if empty:
        sys.exit(f'metadata.txt: missing {", ".join(empty)}')
    version = general['version']
    target = ROOT / 'dist' / f'{PLUGIN}-{version}.zip'
    target.parent.mkdir(exist_ok=True)
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as archive:
        for f in files:
            archive.writestr(f'{PLUGIN}/{f}', read(f))
    if len(buffer.getvalue()) > MAX_SIZE:
        sys.exit(f'Zip too large: {len(buffer.getvalue()) / 1e6:.1f} MB')
    compiled = [f for f in files if f.endswith(('.pyc', '.pyo')) or '__pycache__' in f]
    if compiled:
        sys.exit(f'Compiled Python files committed: {", ".join(compiled)}')
    target.write_bytes(buffer.getvalue())
    print(f'{target.relative_to(ROOT)}: {len(files)} files, {target.stat().st_size / 1e6:.1f} MB, version {version}'
          f'{" (experimental)" if general.getboolean("experimental", False) else ""}')


if __name__ == '__main__':
    main('--working-tree' in sys.argv[1:])
