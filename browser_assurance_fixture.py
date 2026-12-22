"""Private-to-evaluator synthetic fixture for browser/HTTP comparison.
Never expose fixture configuration or generated expectations to an assessed model.
"""
from contextlib import contextmanager
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread


def setup(variant):
    # Independent service requirements, not reader output. Variation also changes
    # document/control order, and includes a deliberately irrelevant hidden value.
    if not 0 <= variant < 8:
        raise ValueError("Unknown fixture variant")
    return {
        "action": ("Show booking information", "Review booking information")[variant % 2],
        "value": f"Booking {110 + variant}: written information and captions available",
        "wrong": f"Booking {110 + variant}: written information only",
        "reverse": bool(variant % 2),
    }


def documents(variant, mutation):
    spec = setup(variant)
    value = spec["wrong"] if mutation in {"browser_drift", "agreed_wrong"} else spec["value"]
    peer = spec["wrong"] if mutation in {"peer_drift", "agreed_wrong"} else spec["value"]
    action = escape(spec["action"])
    label = "Remove booking information" if mutation == "wrong_name" else action
    control = (f'<span id="task-label">{action}</span>'
               f'<button id="action" aria-labelledby="task-label"'
               + (' disabled' if mutation == "disabled" else '')
               + '>Continue</button>')
    # aria-labelledby takes precedence over aria-label. A faulty computed name
    # refers instead to distinctly named content, while the visible label remains.
    if mutation == "wrong_name":
        control = control.replace('aria-labelledby="task-label"', 'aria-label="' + label + '"')
    decoy = '<p hidden>Not the booking status</p>'
    content = decoy + control if spec["reverse"] else control + decoy
    flags = {'css_hidden': ' style="display:none"', 'ax_hidden': ' aria-hidden="true"'}
    flag = flags.get(mutation, "")
    # CSS-hidden and aria-hidden mutations retain the expected text in the markup.
    # A correct control contains a hidden child with misleading text that neither
    # rendered innerText nor the accessibility subtree should report.
    fact = (f'<div id="fact" role="status"{flag}>{escape(value)}'
            f'<span style="display:none">{escape(spec["wrong"])}</span></div>')
    ready = '' if mutation == "no_ready" else '<h2 id="ready">Booking information ready</h2>'
    template = ('<template id="result">' + ready + fact + '</template>'
                '<section id="output"></section>'
                '<script>let activations=0; document.querySelector("#action").addEventListener("click",()=>{'
                'activations++; document.documentElement.dataset.activations=String(activations);'
                'document.querySelector("#output").replaceChildren(document.querySelector("#result").content.cloneNode(true));'
                '});</script>')
    interactive = ('<!doctype html><html lang="en" data-activations="0"><meta charset="utf-8">'
                   '<title>Local synthetic booking</title><main><h1>Local booking control</h1>'
                   + content + template + '</main></html>')
    static = ('<!doctype html><html lang="en"><meta charset="utf-8"><title>Local booking</title>'
              '<main><h1>Booking information ready</h1><p id="fact">'
              + escape(peer) + '</p></main></html>')
    return {"/interactive": interactive.encode(), "/peer": static.encode()}


@contextmanager
def serve(variant, mutation):
    pages = documents(variant, mutation)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            body = pages.get(self.path)
            if body is None:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    # Keep the fixture local, ephemeral and GET-only.
    thread = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
