"""Regression coverage for repeated prose and editorial-script idempotence."""
import re
import os, hashlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
NAMES=['manuscript.tex','boundary_results.tex','supplement.tex']

def duplicates(text):
    # Long prose sentences only: exclude repeated table headers and TeX commands.
    sentences=re.findall(r'(?m)(?<![A-Za-z])[A-Z][^.!?\n]{119,}[.!?]',text)
    normalized=[' '.join(s.split()) for s in sentences if not s.startswith('ROUND')]
    return sorted({s for s in normalized if normalized.count(s)>1})

class ManuscriptGenerationTests(unittest.TestCase):
    @unittest.skipIf(os.environ.get('TWEEZER_ISOLATED_CHECK') == '1', 'avoid recursive integration check')
    def test_check_only_preserves_archived_sha256(self):
        def snapshot():
            return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                    for folder in ['paper','results','configs','experiments','tests']
                    for p in (ROOT/folder).rglob('*') if p.is_file()
                    and '__pycache__' not in p.parts and 'typeset_checks' not in p.parts}
        before=snapshot()
        subprocess.run([sys.executable,'-B',str(ROOT/'experiments/reproduce_major_revision.py'),'--check-only'],
                       cwd=ROOT,check=True,capture_output=True)
        self.assertEqual(before,snapshot())

    def test_final_literature_and_supplement_scope(self):
        s=(ROOT/'paper/manuscript.tex').read_text(encoding='utf-8')
        refs=re.findall(r'\\bibitem\{([^}]+)\}',s)
        self.assertEqual(len(refs),51)
        self.assertEqual(len(set(refs)),51)
        cited={k for group in re.findall(r'\\cite\{([^}]+)\}',s) for k in group.split(',')}
        self.assertEqual(cited,set(refs))
        order=list(dict.fromkeys(k for group in re.findall(r'\\cite\{([^}]+)\}',s[:s.index('\\begin{thebibliography}')]) for k in group.split(',')))
        self.assertEqual(order,refs)
        self.assertIn('\\keywords{',s)
        self.assertIn('Resource-matched control construction',s)
        self.assertIn('Decision architecture and actuator realization',s)
        self.assertIn('\\usepackage[section]{placeins}',s)
        self.assertIn('\\clearpage\n\\label{start:references}\n\\begin{thebibliography}',s)
        self.assertNotIn('Research manuscript',s)
        sm=(ROOT/'paper/supplement.tex').read_text(encoding='utf-8')
        for name in ['fig2.png','fig3.png','fig4.png','fig5.png','fig6.png','fig9.png','fig11.png']:
            self.assertNotIn('{'+name+'}',sm)

    def test_saved_sources_have_no_repeated_long_prose(self):
        for name in NAMES:
            self.assertEqual(duplicates((ROOT/'paper'/name).read_text(encoding='utf-8')),[],name)
        text=(ROOT/'paper/boundary_results.tex').read_text(encoding='utf-8')
        self.assertEqual(text.count('Dots mark an a posteriori sign check'),1)
        self.assertEqual(text.count('Three different statements must be separated'),1)

    def test_editorial_layer_repairs_duplicates_and_is_byte_idempotent(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/'experiments').mkdir();(root/'paper').mkdir()
            scripts=['revision_round2_text.py']
            if (ROOT/'experiments/revision_round3_text.py').exists():scripts.append('revision_round3_text.py')
            if (ROOT/'experiments/revision_round4_text.py').exists():
                scripts.append('revision_round4_text.py')
                (root/'results/major_revision').mkdir(parents=True)
                shutil.copy2(ROOT/'results/major_revision/criterion_cost_benchmark.json',root/'results/major_revision/criterion_cost_benchmark.json')
            if (ROOT/'experiments/revision_round5_text.py').exists():scripts.append('revision_round5_text.py')
            scripts.extend(['revision_round6_text.py','revision_round7_text.py','revision_round8_text.py','revision_round9_text.py','revision_round10_text.py','revision_round11_qst_style.py','revision_round12_literature.py'])
            (root/'docs').mkdir()
            shutil.copy2(ROOT/'docs/reference_expansion_metadata.json',root/'docs/reference_expansion_metadata.json')
            for name in NAMES: shutil.copy2(ROOT/'paper'/name,root/'paper'/name)
            p=root/'paper/boundary_results.tex';text=p.read_text(encoding='utf-8')
            for stem in ['Dots mark an a posteriori sign check','Three different statements must be separated']:
                sentence=re.search(re.escape(stem)+r'.*?\.',text).group(0)
                text=text.replace(sentence,(sentence+' ')*5)
            p.write_text(text,encoding='utf-8')
            for name in scripts: shutil.copy2(ROOT/'experiments'/name,root/'experiments'/name)
            def run():
                for name in scripts: subprocess.run([sys.executable,str(root/'experiments'/name)],check=True,capture_output=True)
                return {name:(root/'paper'/name).read_bytes() for name in NAMES}
            once=run();twice=run()
            self.assertEqual(once,twice)
            for name in NAMES: self.assertEqual(duplicates(twice[name].decode()),[],name)
            subprocess.run([sys.executable,str(root/'experiments'/scripts[-1])],check=True,capture_output=True)
            standalone={name:(root/'paper'/name).read_bytes() for name in NAMES}
            subprocess.run([sys.executable,str(root/'experiments'/scripts[-1])],check=True,capture_output=True)
            self.assertEqual(standalone,{name:(root/'paper'/name).read_bytes() for name in NAMES})

if __name__=='__main__':unittest.main()
