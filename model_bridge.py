"""Optional, vendor-neutral model driver. Point AAET_MODEL at a trusted text-in/text-out command."""
import os, sys, json, subprocess
from pathlib import Path
def main():
    command=json.loads(os.environ['AAET_MODEL'])
    if not isinstance(command,list) or not command or not all(isinstance(x,str) for x in command):
        raise ValueError('AAET_MODEL must be a JSON argument array')
    instructions=Path(__file__).with_name('MODEL_PROMPT.txt').read_text(encoding='utf8')
    data=json.load(sys.stdin)
    reply=subprocess.run(command,input=instructions+'\n'+json.dumps(data,ensure_ascii=False),text=True,
                         capture_output=True,timeout=38,check=True)
    sys.stdout.write(reply.stdout)
if __name__=='__main__':
    main()

