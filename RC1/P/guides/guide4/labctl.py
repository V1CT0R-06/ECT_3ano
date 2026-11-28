import base64, configparser, json, pathlib, re, select, socket, sys, time, urllib.request

ROOT = pathlib.Path(__file__).parent
E = ROOT / 'guide4-evidence'
E.mkdir(exist_ok=True)
PROJECT = '81939abb-6d5b-4509-8fe8-9ffeb92ade7d'

def api(path, method='GET', data=None):
    c = configparser.ConfigParser()
    c.read('/Users/victor/.config/GNS3/2.2/gns3_server.conf')
    s = c['Server']
    auth = base64.b64encode((s['user']+':'+s['password']).encode()).decode()
    req = urllib.request.Request('http://127.0.0.1:3080/v2'+path,
        data=None if data is None else json.dumps(data).encode(), method=method,
        headers={'Authorization':'Basic '+auth, 'Content-Type':'application/json'})
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req, timeout=45) as r:
        b=r.read()
        return json.loads(b) if b else None

class Console:
    def __init__(self, name, port):
        self.name=name
        self.s=socket.create_connection(('127.0.0.1',port),10)
        self.s.setblocking(False)
        self.log=''
        self.read(1, prompt=False)
        self.cmd('',timeout=30)
        if name.startswith('R') or name.startswith('ESW'):
            self.cmd('terminal length 0',timeout=30)
            self.cmd('terminal width 200',timeout=30)

    def read(self, timeout=45, prompt=True, expected=None):
        end=time.monotonic()+timeout
        b=b''
        confirmed=False
        while time.monotonic()<end:
            if select.select([self.s],[],[],.15)[0]:
                d=self.s.recv(65535)
                if not d: break
                # Consoles work in their default mode; strip optional telnet negotiations.
                def neg(m):
                    v,opt=m.group(1)[0],m.group(2)[0]
                    return b''
                d=re.sub(b'\xff([\xfb-\xfe])(.)',neg,d)
                b+=d
                if expected in ['write memory','copy running-config startup-config'] and not confirmed and re.search(rb'\[confirm\]\s*$',b):
                    self.s.sendall(b'\r')
                    confirmed=True
                if prompt and (expected is None or expected.encode() in b) and re.search(rb'(?:'+self.name.encode()+rb'(?:\([^\r\n]*\))?[#>])\s*$',b):
                    break
        out=b.decode(errors='replace').replace('\r','')
        self.log+=out
        return out

    def cmd(self, cmd, timeout=45):
        self.s.sendall(cmd.encode()+b'\r')
        return self.read(timeout,expected=cmd if cmd else None)

    def save_log(self, name):
        (E/name).write_text(self.log)

    def close(self):self.s.close()

def capture(label, links, start=True):
    for link in links:
        if start:
            print(api(f'/projects/{PROJECT}/links/{link}/start_capture','POST',
                      {'capture_file_name':label+'-'+link+'.pcap','data_link_type':'DLT_EN10MB'}))
        else:api(f'/projects/{PROJECT}/links/{link}/stop_capture','POST')

if __name__=='__main__':
    if sys.argv[1]=='api':
        print(json.dumps(api(sys.argv[2],sys.argv[3] if len(sys.argv)>3 else 'GET',json.loads(sys.argv[4]) if len(sys.argv)>4 else None),indent=2))
    elif sys.argv[1]=='console':
        name,port,label=sys.argv[2:5]
        c=Console(name,int(port))
        for cmd in sys.argv[5:]:print(c.cmd(cmd,timeout=90),flush=True)
        c.save_log(label+'.txt');c.close()
