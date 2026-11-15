"""Build the manuscript source archive and a self-contained experimental supplement."""
from pathlib import Path
import re
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / 'paper'


def expand(text):
    def include(match):
        name = match[1]
        path = PAPER / (name if name.endswith('.tex') else name + '.tex')
        return expand(path.read_text())
    return re.sub(r'\\input\{([^}]+)\}', include, text)


def main():
    tex = expand((PAPER / 'manuscript.tex').read_text())
    tex = re.sub(r'\\ifdefined\\AnonymousVersion\n(.*?)\\else\n(.*?)\\fi',
                 lambda match: match[2], tex, flags=re.S)
    source = PAPER / 'submission-source.zip'
    with ZipFile(source, 'w', ZIP_DEFLATED) as archive:
        archive.writestr('manuscript.tex', tex)
        files = [PAPER / name for name in
                 ('references.bib', 'sn-jnl.cls', 'sn-mathphys-num.bst')]
        files += sorted((PAPER / 'figures').glob('*.pdf'))
        for path in files:
            archive.write(path, path.relative_to(PAPER))

    supplement = PAPER / 'ESM_1.zip'
    with ZipFile(supplement, 'w', ZIP_DEFLATED) as archive:
        for folder in ('scripts', 'shared_decode', 'benchmarks', 'experiments', 'tests'):
            for path in sorted((ROOT / folder).rglob('*')):
                if path.is_file() and '__pycache__' not in path.parts and path.suffix not in ('.pyc', '.mp4'):
                    archive.write(path, path.relative_to(ROOT))
        for path in sorted(PAPER.iterdir()):
            if path.suffix in ('.tex', '.bib', '.cls', '.bst', '.json'):
                archive.write(path, path.relative_to(ROOT))
        for path in sorted((PAPER / 'figures').glob('*.pdf')):
            archive.write(path, path.relative_to(ROOT))
        for name in ('README.md', 'CITATION.cff', 'paper/ARTIFACT.md', 'docs/frontier.md', 'docs/calibrated.md'):
            archive.write(ROOT / name, name)

    for path in (source, supplement):
        with ZipFile(path) as archive:
            assert archive.testzip() is None
    with ZipFile(source) as archive:
        assert '\\input{' not in archive.read('manuscript.tex').decode()


if __name__ == '__main__':
    main()
