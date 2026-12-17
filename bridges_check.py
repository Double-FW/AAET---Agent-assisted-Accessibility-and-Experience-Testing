"""Exercise the actual target interface with tiny, local stand-ins for a rig and model."""
import json,os,subprocess,sys,tempfile,threading
from http.server import HTTPServer,BaseHTTPRequestHandler
from pathlib import Path
from assess import HERE

class Demo(BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def do_GET(self):
        if self.path=='/visit':
            content='<h1>Visit us</h1><a href="/seats">Access information</a>'
        else:
            content="""<h1>Getting to your seat</h1>
            <p id="seat-route"> Unverified </p><p id="entrance">Step-free</p>
            <p hidden id="seat-route">Guaranteed</p>"""
        self.send_response(200)
        self.send_header('Content-Type','text/html')
        self.end_headers()
        self.wfile.write(('<main>'+content+'</main>').encode())

def main():
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        model=folder/'model.py'
        model.write_text("""import sys,json
q=json.loads(sys.stdin.read().splitlines()[-1])
assert 'expect' not in q and 'requested' not in q
if q['mode']=='choose':
    print(json.dumps({'choose':q['choices'][0]}))
else:
    print(json.dumps({k:{'source':q['source']+'#'+k,'values':q['facts'][k]} for k in q['fields']}))
""")
        rig=folder/'rig.py'
        rig.write_text("""import sys,json
q=json.load(sys.stdin)
assert 'expect' not in q
if q['op']=='open':
    obj=dict(marker='Visit us',facts={},controls=['Access information'])
else:
    assert q['name']=='Access information'
    obj=dict(marker='Getting to your seat',facts={'Seat route':['Unverified'],'Entrance':['Step-free']},controls=[])
print(json.dumps(dict(obj,session=q['session'],complete=True)))
""")
        env=dict(os.environ,AAET_RIG=json.dumps([sys.executable,str(rig)]),
                  AAET_MODEL=json.dumps([sys.executable,str(model)]))
        server=HTTPServer(('127.0.0.1',0),Demo)
        th=threading.Thread(target=server.serve_forever,daemon=True)
        th.start()
        try:
            for driver,base in [('http','http://127.0.0.1:'+str(server.server_port)),('custom','sample')]:
                cmd=[sys.executable,str(HERE/'assess.py'),'--mode','target','--contract',str(HERE/'examples/target.json'),
                     '--driver',driver,'--base',base,'--agent',str(HERE/'model_bridge.py'),'--agent-label','synthetic-example',
                     '--output',str(folder/'report.json')]
                subprocess.run(cmd,check=True,env=env)
                log=json.loads((folder/'report.json').read_text())
                if 'Unverified' in str(log) or log['runs'][0]['counts']!={'PASS':1}:
                    raise ValueError('example bridge or report redaction failed')
        finally:
            server.shutdown()
            server.server_close()
            th.join()
    print('Example HTML target, custom rig and command adapter verified with stand-ins.')
if __name__=='__main__':
    main()

