from pathlib import Path
import http.server, functools, webbrowser, threading
root=Path(__file__).resolve().parent
server=http.server.ThreadingHTTPServer(('127.0.0.1',8765),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root)))
threading.Timer(.3,lambda:webbrowser.open('http://127.0.0.1:8765/hybrid-preview-v4.html')).start()
print('LUKA preview: http://127.0.0.1:8765/hybrid-preview-v4.html')
try:server.serve_forever()
except KeyboardInterrupt:pass
finally:server.server_close()
