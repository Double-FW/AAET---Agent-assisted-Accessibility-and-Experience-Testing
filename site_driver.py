"""JSON adapter for an existing, instrumented app or UI test rig.
The trusted rig observes the real state. Keep its command out of the agent."""
import json,os,subprocess,uuid
from drivers import Gap

class Driver:
    def __init__(self,base):
        self.command=json.loads(os.environ['AAET_RIG'])
        if not isinstance(self.command,list) or not self.command or not all(isinstance(x,str) for x in self.command):
            raise Gap('invalid_rig_command')
        self.base=base
    def call(self,op,**kwargs):
        query={'op':op,'base':self.base,'session':self.session,**kwargs}
        reply=subprocess.run(self.command,input=json.dumps(query),capture_output=True,
                             text=True,timeout=20,check=True)
        data=json.loads(reply.stdout)
        if data.get('session')!=self.session or data.get('complete') is not True:
            raise Gap('rig_incomplete')
        return data
    def observe(self,reply,marker):
        if reply.get('marker')!=marker:
            raise Gap('rig_state_unverified')
        self.facts=reply['facts']
        self.names=reply['controls']
        if not isinstance(self.names,list) or not all(isinstance(n,str) for n in self.names):
            raise Gap('controls_unavailable')
        if not isinstance(self.facts,dict) or not all(isinstance(v,list) and all(isinstance(x,str) for x in v) for v in self.facts.values()):
            raise Gap('facts_unavailable')
    def open(self,t):
        self.session=uuid.uuid4().hex
        self.observe(self.call('open',start=t['start']),t['ready'])
    def options(self):
        return self.names[:]
    def controls(self,name):
        return self.names.count(name)
    def follow(self,name,marker):
        self.observe(self.call('act',name=name),marker)
    def audit(self):
        return self.call('audit').get('audit')
    def close(self):
        pass

