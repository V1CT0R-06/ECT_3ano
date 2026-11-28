from labctl import *
r=Console('R1',5013);r2=Console('R2',5014)
def run(c,cmd):
    out=c.cmd(cmd,90);c.save_log('dhcp-remaining-'+c.name+'.txt');print(c.name,cmd,'\n'+out,flush=True);return out
def conf(c,lines):
    for cmd in ['configure terminal']+lines+['end']:run(c,cmd)
conf(r,['service dhcp','ip dhcp excluded-address 192.168.2.1','ip dhcp excluded-address 192.168.2.22',
        'ip dhcp excluded-address 192.168.2.254','ip dhcp excluded-address 192.168.3.1',
        'ip dhcp excluded-address 192.168.3.33','ip dhcp excluded-address 192.168.3.254',
        'ip dhcp pool LAN2','network 192.168.2.0 255.255.255.0','default-router 192.168.2.254','exit',
        'ip dhcp pool LAN3','network 192.168.3.0 255.255.255.0','default-router 192.168.3.1','exit'])
conf(r2,['service dhcp','interface GigabitEthernet0/0','ip helper-address 192.168.3.1','exit'])
links=['4ed16aec-9bbc-4052-ab97-bfa0570b9d21','26c616f7-c99f-464e-99b8-ba384128c237']
capture('2-optional-lans-dhcp',links)
try:
    for name,port,addr,gw in [('PC3',5005,'192.168.3.33','192.168.3.1'),('PC4',5007,'192.168.2.22','192.168.2.254')]:
        p=Console(name,port)
        try:
            run(p,'ip dhcp');run(p,'show ip');run(r,'show ip dhcp binding')
            run(p,'ping 192.168.102.2 -c 3')
        finally:
            run(p,'ip dhcp -x');run(p,f'ip {addr}/24 {gw}');run(p,'save');p.close()
finally:capture('',links,False)
run(r,'show ip dhcp pool');run(r,'show ip dhcp server statistics')
run(r,'write memory');run(r2,'write memory')
r.close();r2.close()
