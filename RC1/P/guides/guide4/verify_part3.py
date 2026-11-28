from labctl import *
base='/projects/'+PROJECT
nodes={n['name']:n for n in api(base+'/nodes')}
vlans=json.loads((E/'subnets.json').read_text())
cs={}
def run(name,cmd):
    if name not in cs:cs[name]=Console(name,nodes[name]['console'])
    c=cs[name];out=c.cmd(cmd,90);c.save_log('part3-verified-'+name+'.txt');print(name,cmd,'\n'+out,flush=True)
    return out
for name,addr in [('R1','172.25.159.234'),('R2','172.25.159.238'),('ESW1','172.25.159.233'),('ESW1','172.25.159.237')]:run(name,'ping '+addr+' repeat 5')
links=[l['link_id'] for l in api(base+'/links') if any(e['node_id']==nodes['ESW1']['node_id'] and e['adapter_number']==0 for e in l['nodes'])]
capture('3-vlan-dhcp-verified',links)
leases={}
try:
    for v in range(2,10):
        name='PC'+str(v+5)
        run(name,'ip dhcp');out=run(name,'show ip')
        m=re.search(r'IP/MASK\s*:\s*(\d+\.\d+\.\d+\.\d+)/',out)
        if not m or m.group(1)=='0.0.0.0':raise RuntimeError('No DHCP lease for '+name)
        leases[v]=m.group(1)
        run(name,'ping '+vlans[str(v)][1]+' -c 3')
        run(name,'save')
    (E/'vlan-leases.json').write_text(json.dumps(leases,indent=2))
    for v in range(2,10):
        for dest in ['192.168.1.100','192.168.102.2']:run('PC'+str(v+5),'ping '+dest+' -c 3')
    for v,dest in leases.items():run('PC7','ping '+dest+' -c 3')
    for name in ['R1','R2','R3','ESW1']:run(name,'show ip route')
    for cmd in ['show ip dhcp pool','show ip dhcp binding','show ip dhcp server statistics']:run('R1',cmd)
    for cmd in ['show vlan-switch brief','show interfaces trunk','show ip interface brief']:run('ESW1',cmd)
finally:capture('',links,False)
for name,c in cs.items():
    if name in ['R1','R2','R3','ESW1']:run(name,'write memory')
    c.close()
print('PART3 VERIFIED',flush=True)
