"""QA-only selector shared by the Windows entry script and the regression.
A new family marker cannot silently select the unrelated instrumented runner.
"""
from pathlib import Path
import re,sys
def mode(text):
 token=text.strip().partition(' ')[0]
 if re.fullmatch(r'pair-diagnostic-v(?:1|2)',token):return 'paired'
 if token=='smoke-viewport-r8-10':return 'smoke-viewport'
 if not token or token.startswith(('pair-diagnostic','smoke-viewport')):raise ValueError('unsupported Windows pair request marker')
 return 'smoke'
if __name__=='__main__':print(mode(Path(sys.argv[1]).read_text(encoding='utf-8-sig')))
