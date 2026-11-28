from labctl import *
r=Console('R1',5013);p=Console('PC1',5001)
def run(c,cmd):
    out=c.cmd(cmd,90);c.save_log('part2-'+c.name+'.txt');print(c.name,cmd,'\n'+out,flush=True);return out
link='13edc2f2-0212-46d1-a7bf-add988315f60'
capture('2-dhcp',[link])
try:
    run(r,'show ip dhcp pool');run(r,'show ip dhcp server statistics');run(r,'show ip dhcp binding')
    for cmd in ['ip dhcp','ip dhcp -r','ip dhcp -x','ip dhcp']:
        run(p,cmd);run(p,'show ip');run(r,'show ip dhcp binding');run(r,'show ip dhcp server statistics')
    run(p,'ping 192.168.102.2 -c 5')
finally:
    # Retain the original PC1 address so the guide's earlier static NAT remains usable.
    run(p,'ip dhcp -x');run(p,'ip 192.168.1.100/24 192.168.1.1')
    run(p,'show ip');run(p,'save')
    capture('',[link],False)
r.close();p.close()
