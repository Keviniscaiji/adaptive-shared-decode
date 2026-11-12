"""Build submission archives from current sources, with one flattened TeX main file."""
from pathlib import Path
import re
from zipfile import ZipFile, ZIP_DEFLATED
ROOT=Path(__file__).resolve().parents[1];PAPER=ROOT/'paper'
def expand(text):
    return re.sub(r'\\input\{([^}]+)\}',lambda m:expand((PAPER/(m[1] if m[1].endswith('.tex') else m[1]+'.tex')).read_text()),text)
def main():
    tex=expand((PAPER/'manuscript.tex').read_text())
    for name,anonymous in [('submission-source.zip',False),('signed-source.zip',False),('anonymous-source.zip',True)]:
        with ZipFile(PAPER/name,'w',ZIP_DEFLATED) as z:
            main_tex=re.sub(r'\\ifdefined\\AnonymousVersion\n(.*?)\\else\n(.*?)\\fi',lambda m:m[1] if anonymous else m[2],tex,flags=re.S)
            z.writestr('manuscript.tex',main_tex)
            for f in [PAPER/'references.bib',PAPER/'sn-jnl.cls',PAPER/'sn-mathphys-num.bst',*sorted((PAPER/'figures').glob('*.pdf'))]:z.write(f,f.relative_to(PAPER))
    with ZipFile(PAPER/'supplementary.zip','w',ZIP_DEFLATED) as z:
        for folder in ('scripts','shared_decode','tests','benchmarks','experiments','examples'):
            for f in sorted((ROOT/folder).rglob('*')):
                if f.is_file() and '__pycache__' not in f.parts and f.suffix not in ('.pyc','.mp4'):z.write(f,f.relative_to(ROOT))
        for f in sorted(PAPER.iterdir()):
            if f.suffix in ('.tex','.bib','.cls','.bst','.json'):z.write(f,f.relative_to(ROOT))
        for f in sorted((PAPER/'figures').glob('*.pdf')):z.write(f,f.relative_to(ROOT))
        for name in ('README.md','references.bib','paper/ARTIFACT.md','docs/mtap-review.md','docs/citation-audit.md'):
            z.write(ROOT/name,name)
    for f in PAPER.glob('*source.zip'):
        with ZipFile(f) as z:assert z.testzip() is None;assert '\\input{' not in z.read('manuscript.tex').decode()
    with ZipFile(PAPER/'supplementary.zip') as z:assert z.testzip() is None
if __name__=='__main__':main()
