from labctl import *

pub='b4fbbb0a-ea05-4f0f-ba05-76bd730b6dee'
priv='7a872540-540a-43c2-a387-0a7b258b111e'
links=[pub,priv]
r=Console('R3',5015)
p1=Console('PC1',5001)
p2=Console('PC2',5003)
p5=Console('PC5',5009)

def run(c,cmd):
    out=c.cmd(cmd,90);c.save_log('part1-'+c.name+'.txt');print(c.name,cmd,'\n'+out,flush=True);return out
def config(lines):
    for x in ['configure terminal']+lines+['end']:run(r,x)
def stats():
    run(r,'show ip nat translations');run(r,'show ip nat statistics')

capture('1-2-dynamic',links)
try:
    run(r,'clear ip nat translation *')
    config(['no ip nat inside source list 2 pool MYNATPOOL overload',
            'ip nat inside source list 2 pool MYNATPOOL'])
    run(p1,'ping 192.168.102.2 -c 5');run(p2,'ping 192.168.102.2 -c 5');stats()
    run(r,'clear ip nat translation *')
    run(p2,'ping 192.168.102.3 -c 5');stats()
    config(['ip nat translation timeout 60'])
    run(r,'clear ip nat translation *')
    run(p1,'ping 192.168.102.2 -c 5')
    start=time.monotonic()
    for i in range(22):
        out=run(p2,'ping 192.168.102.2 -c 1 -w 1000')
        elapsed=time.monotonic()-start
        print('TIMEOUT-EXPERIMENT elapsed',round(elapsed,2),flush=True)
        with (E/'nat-timeout-timing.txt').open('a') as f:f.write(str(round(elapsed,2))+' '+out+'\n')
        if 'bytes from' in out:break
        time.sleep(3)
    stats()
finally:
    config(['ip nat translation timeout 86400'])
    run(r,'clear ip nat translation *')
    config(['no ip nat inside source list 2 pool MYNATPOOL',
            'ip nat inside source list 2 pool MYNATPOOL overload'])
    capture('',links,False)

capture('1-3-pat',links)
try:
    run(p1,'ping 192.168.102.2 -c 5');run(p2,'ping 192.168.102.2 -c 5');stats()
    for p in [p1,p2]:
        for proto in [2,3]:
            for port in [80,22]:run(p,f'ping 192.168.102.2 -{proto} -p {port} -c 3')
        stats()
finally:capture('',links,False)

capture('1-4-static',links)
try:
    run(p5,'ping 192.168.1.100 -c 3')
    config(['ip nat inside source static 192.168.1.100 192.168.102.158'])
    run(p5,'ping 192.168.102.158 -c 5');stats()
finally:capture('',links,False)
for c in [r,p1,p2,p5]:c.close()
