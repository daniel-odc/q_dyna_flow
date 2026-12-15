"""
Creates or updates the translation files q_dyna_flow_<language>.ts from the plugin texts (Python and .ui files),
then compiles them into q_dyna_flow_<language>.qm, the files loaded by the plugin (see translation.py).

1. Run update_translations.bat (with the Python of QGIS); to add a language, add it to LANGUAGES.
2. Translate the .ts files: with Qt Linguist (apps\\qt5\\bin\\linguist.exe in the QGIS folder), or in a text
   editor (fill <translation>, remove type="unfinished"). Keep the {fields} of the patterns, their order can
   change.
3. Run update_translations.bat again to compile the .qm files, then reload the plugin.

pylupdate5 keeps the translations of unchanged texts; a text changed in the code is a new text (its translation
is lost). pylupdate5 puts the texts of the tr() function in the '@default' context: they are moved to the
context read by the plugin (translation.CONTEXT), and back before the next update.

The .qm files are written here, as Linguist's File > Release would do (QGIS does not ship lrelease): finished
translations only, the others are shown in English.
"""
import struct
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

LANGUAGES = ('fr', 'pt', 'es', 'it')     # pt: Brazilian Portuguese (QGIS locale pt_BR, first two letters)
CONTEXT = 'QDynaFlow'       # translation.CONTEXT (not imported: needs QGIS)
I18N_DIR = Path(__file__).resolve().parent
PLUGIN_DIR = I18N_DIR.parent
EXCLUDED = {'venv', '_notebooks', 'tests', 'i18n', '__pycache__'}

# # .qm format (Qt 5 QTranslator): magic number, then sections (tag, length): hashes and messages
QM_MAGIC = bytes([0x3C, 0xB8, 0x64, 0x18, 0xCA, 0xEF, 0x9C, 0x95, 0xCD, 0x21, 0x1C, 0xBF, 0x60, 0xA1, 0xBD, 0xDD])
QM_HASHES, QM_MESSAGES = 0x42, 0x69
TAG_END, TAG_TRANSLATION, TAG_SOURCE, TAG_CONTEXT, TAG_COMMENT = 1, 3, 6, 7, 8


def sources():
    """Python and .ui files of the plugin (relative to the plugin folder)"""
    files = [p for pattern in ('*.py', '*.ui') for p in PLUGIN_DIR.rglob(pattern)
             if not EXCLUDED & set(p.relative_to(PLUGIN_DIR).parts) and p.name != 'resources.py']
    return sorted(str(p.relative_to(PLUGIN_DIR)) for p in files)


def rename_context(path, old, new):
    if path.is_file():
        path.write_text(path.read_text(encoding='utf-8').replace(f'<name>{old}</name>', f'<name>{new}</name>'),
                        encoding='utf-8')


def _elf_hash(data):
    """Hash of a source text in the .qm files"""
    h = 0
    for byte in data:
        h = ((h << 4) + byte) & 0xffffffff
        g = h & 0xf0000000
        if g:
            h ^= g >> 24
        h &= ~g & 0xffffffff
    return h or 1


def release(ts_path):
    """Compiles a .ts file into the .qm file next to it; returns the number of translations"""
    messages, hashes = bytearray(), []
    for context in ET.parse(ts_path).getroot().iter('context'):
        name = context.findtext('name').encode('utf-8')
        for message in context.iter('message'):
            translation = message.find('translation')
            if translation is None or translation.get('type') or not translation.text:     # unfinished, obsolete
                continue
            source = message.findtext('source').encode('utf-8')
            comment = (message.findtext('comment') or '').encode('utf-8')
            hashes.append((_elf_hash(source + comment), len(messages)))
            for tag, data in ((TAG_TRANSLATION, translation.text.encode('utf-16-be')), (TAG_SOURCE, source),
                              (TAG_COMMENT, comment), (TAG_CONTEXT, name)):
                messages += struct.pack('>BI', tag, len(data)) + data
            messages += bytes([TAG_END])
    table = b''.join(struct.pack('>II', h, offset) for h, offset in sorted(hashes))
    Path(ts_path).with_suffix('.qm').write_bytes(QM_MAGIC + struct.pack('>BI', QM_HASHES, len(table)) + table +
                                                 struct.pack('>BI', QM_MESSAGES, len(messages)) + messages)
    return len(hashes)


def main():
    ts_files = [I18N_DIR / f'q_dyna_flow_{language}.ts' for language in LANGUAGES]
    for path in ts_files:
        rename_context(path, CONTEXT, '@default')
    subprocess.run([sys.executable, '-m', 'PyQt5.pylupdate_main', '-noobsolete', *sources(),
                    '-ts', *(str(p.relative_to(PLUGIN_DIR)) for p in ts_files)], cwd=PLUGIN_DIR, check=True)
    for path in ts_files:
        rename_context(path, '@default', CONTEXT)
        texts = path.read_text(encoding='utf-8').count('<message>')
        print(f'{path.name}: {release(path)} / {texts} texts translated -> {path.with_suffix(".qm").name}')


if __name__ == '__main__':
    main()
