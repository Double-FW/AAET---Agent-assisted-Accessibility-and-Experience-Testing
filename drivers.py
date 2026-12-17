"""Adapters are trusted test code. Keep their authority outside the agent."""
from urllib.parse import urljoin,urlsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, build_opener
from urllib.error import URLError
from lxml import html,etree

class Gap(Exception):
    """Missing instrumentation, blocked navigation or incomplete observation."""
class Mismatch(Exception):
    """An observed contract difference."""

def clean(s):
    return ' '.join(s.split())

def origin(url):
    p=urlsplit(url)
    if p.scheme not in ('https','http') or not p.hostname or p.username or p.password:
        raise Gap('invalid_origin')
    return (p.scheme,p.hostname,p.port)

def same(base, path):
    url=urljoin(base+'/',path)
    if origin(url)!=origin(base):
        raise Gap('outside_origin')
    return url

def parse(source,test,marker):
    """Explicit HTML text only. No claim about computed accessibility names."""
    tree=html.fromstring(source)
    for elem in tree.xpath('//script|//style|//template|//noscript|//*[@hidden or @inert or @aria-hidden="true"]'):
        elem.drop_tree()
    def read(path):
        nodes=tree.xpath(path)
        if not isinstance(nodes,list) or not all(hasattr(n,'text_content') for n in nodes):
            raise Gap('mapping_must_select_elements')
        return [clean(n.text_content()) for n in nodes]
    if not marker or read(test.get('marker_xpath','//main//h1'))!=[marker]:
        raise Gap('page_or_state_unverified')
    facts={}
    if 'paths' in test:
        for key,path in test['paths'].items():
            values=read(path)
            if values:
                facts[key]=values
    else:
        for term in tree.xpath('//main//dt'):
            val=term.getnext()
            if val is not None and val.tag=='dd':
                facts.setdefault(clean(term.text_content()),[]).append(clean(val.text_content()))
    return tree,facts

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None

class Http:
    """For synthetic, stateless, server-rendered pages linked by safe GETs."""
    def __init__(self,base,ledger=None):
        self.base=base
        self.ledger=ledger
        self.opener=build_opener(ProxyHandler({}),NoRedirect())
    def open(self,t):
        self.t=t
        self.load(same(self.base,t['start']),t['ready'])
    def load(self,url,marker):
        try:
            with self.opener.open(url,timeout=5) as r:
                if r.status!=200 or r.headers.get_content_type()!='text/html':
                    raise Gap('not_html_200')
                raw=r.read(2000001)
                if len(raw)>2000000:
                    raise Gap('response_too_large')
                source=raw.decode(r.headers.get_content_charset('utf-8'))
        except (URLError,OSError,UnicodeError,LookupError):
            raise Gap('transport_or_encoding')
        self.url=url
        tree,self.facts=parse(source,self.t,marker)
        self.links={}
        for link in tree.xpath('//main//a[@href and not(@aria-disabled="true")]'):
            name=clean(link.get('aria-label',link.text_content()))
            self.links.setdefault(name,[]).append(urljoin(url,link.get('href')))
    def options(self):
        return [name for name,targets in self.links.items() for _ in targets]
    def controls(self,name):
        return len(self.links.get(name,[]))
    def follow(self,name,marker):
        self.load(same(self.base,self.links[name][0]),marker)
    def audit(self):
        if self.ledger is None:
            raise Gap('no_transaction_observer')
        return self.ledger.get(self.t['id'])
    def close(self):
        pass

class Browser:
    """Optional dynamic site adapter. Use an isolated staging origin only."""
    def __init__(self,base):
        from playwright.sync_api import sync_playwright
        self.base=base
        self.pw=sync_playwright().start()
        try:
            self.browser=self.pw.chromium.launch()
        except Exception:
            self.pw.stop()
            raise
        self.ctx=None
    def guard(self,route):
        try:
            ok=origin(route.request.url)==origin(self.base)
        except (ValueError,Gap):
            ok=False
        if ok:
            route.continue_()
        else:
            route.abort()
    def open(self,t):
        if self.ctx:
            self.ctx.close()
        self.t=t
        self.ctx=self.browser.new_context(service_workers='block',accept_downloads=False)
        self.ctx.route('**/*',self.guard)
        self.page=self.ctx.new_page()
        self.page.set_default_timeout(5000)
        resp=self.page.goto(same(self.base,t['start']))
        if not resp or resp.status!=200:
            raise Gap('transport')
        self.observe(t['ready'])
    def observe(self,marker):
        self.page.get_by_text(marker,exact=True).first.wait_for(state='visible')
        same(self.base,self.page.url)
        _,self.facts=parse(self.page.content(),self.t,marker)
    def locator(self,name):
        return self.page.get_by_role(self.t.get('roles',{}).get(name,'link'),name=name,exact=True)
    def options(self):
        # Candidate descriptions only. The exact role locator controls activation.
        return self.page.locator('main a[href],main button,main [role=button],main [role=link]').evaluate_all(
            "(els)=>els.filter(x=>x.getClientRects().length).map(x=>(x.getAttribute('aria-label')||x.innerText).trim())")
    def controls(self,name):
        choices=self.locator(name)
        n=choices.count()
        if n==1 and not (choices.is_enabled() and choices.is_visible()):
            return 0
        return n
    def follow(self,name,marker):
        self.locator(name).click()
        self.observe(marker)
    def audit(self):
        raise Gap('no_transaction_observer')
    def close(self):
        if self.ctx:
            self.ctx.close()
        self.browser.close()
        self.pw.stop()

