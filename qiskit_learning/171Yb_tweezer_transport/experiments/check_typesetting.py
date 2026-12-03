"""Two draft-mode TeX passes: log-only checks, never creates a separate PDF."""
import argparse,json,re,subprocess,shutil
from pathlib import Path
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument('--extra-inputs',type=Path)
args=parser.parse_args();out=root/'results/typeset_checks';out.mkdir(exist_ok=True)
engine=shutil.which('pdflatex')
if not engine:raise SystemExit('pdflatex is unavailable; use the document editor for compilation.')
summary={}
for name in ['manuscript','supplement']:
    command=[engine,'--draftmode','--disable-installer','--interaction=nonstopmode','--halt-on-error','--output-directory='+str(out)]
    if args.extra_inputs:command.append('--include-directory='+str(args.extra_inputs.resolve()))
    for _ in range(2):
        result=subprocess.run(command+[name+'.tex'],cwd=root/'paper',capture_output=True,timeout=30)
        (out/(name+'_console.txt')).write_bytes(result.stdout+result.stderr)
        if result.returncode:raise SystemExit(f'Draft typeset failed: {out/name}.log')
    log=(out/(name+'.log')).read_text(errors='replace')
    summary[name]=dict(overfull_hbox=re.findall(r'Overfull \\hbox.*',log),
                       undefined=re.findall(r'LaTeX Warning:.*undefined.*',log),
                       duplicate_labels='multiply defined' in log,
                       rerun_required='Rerun to get' in log)
(out/'typeset_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps(summary,indent=2))
assert all(not v for record in summary.values() for v in record.values())
