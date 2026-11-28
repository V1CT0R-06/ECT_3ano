from labctl import *
import ipaddress

base=f'/projects/{PROJECT}'
nodes={n['name']:n for n in api(base+'/nodes')}
templates={t['name']:t['template_id'] for t in api('/templates')}
def add(name,template,x,y):
    if name not in nodes:
        nodes[name]=api(base+'/templates/'+templates[template],'POST',{'name':name,'x':x,'y':y,'compute_id':'local'})
        print('ADDED',name,flush=True)
    return nodes[name]

add('ESW1','EtherSwitch router',-470,-370)
for s,x in zip(range(5,9),[-750,-350,50,450]):
    add('Switch'+str(s),'Ethernet switch',x,-550)
    for pc,offset in [(2*s-3,-65),(2*s-2,65)]:add('PC'+str(pc),'VPCS',x+offset,-750)

def link(a,aa,ap,b,ba,bp):
    ends=[{'node_id':nodes[a]['node_id'],'adapter_number':aa,'port_number':ap},
          {'node_id':nodes[b]['node_id'],'adapter_number':ba,'port_number':bp}]
    def sig(e):return {(x['node_id'],x['adapter_number'],x['port_number']) for x in e}
    if not any(sig(l['nodes'])==sig(ends) for l in api(base+'/links')):
        api(base+'/links','POST',{'nodes':ends});print('LINK',a,aa,ap,b,ba,bp,flush=True)

link('ESW1',0,0,'R1',1,0);link('ESW1',0,1,'R2',1,0)
for s in range(5,9):
    if s<8:link('ESW1',1,s-5,'Switch'+str(s),0,0)
    else:link('R2',1,1,'Switch8',0,0)
    link('Switch'+str(s),0,1,'PC'+str(2*s-3),0,0)
    link('Switch'+str(s),0,4,'PC'+str(2*s-2),0,0)
    n=nodes['Switch'+str(s)]
    mapping=n['properties']['ports_mapping']
    for p in mapping:
        if p['port_number']==0:p.update(type='dot1q',vlan=1)
        if p['port_number']==1:p.update(type='access',vlan=2*(s-5)+2)
        if p['port_number']==4:p.update(type='access',vlan=2*(s-5)+3)
    nodes[n['name']]=api(base+'/nodes/'+n['node_id'],'PUT',{'properties':{'ports_mapping':mapping}})

for name,n in nodes.items():
    if name=='ESW1' or (name.startswith('PC') and int(name[2:])>=7) or (name.startswith('Switch') and int(name[6:])>=5):
        api(base+'/nodes/'+n['node_id']+'/start','POST')
api(base,'PUT',{'scene_height':1800})
print('Topology additions complete; waiting for ESW boot',flush=True)
time.sleep(35)
nodes={n['name']:n for n in api(base+'/nodes')}
cs={name:Console(name,nodes[name]['console']) for name in ['ESW1','R1','R2','R3']}
def run(name,cmd):
    c=cs[name];out=c.cmd(cmd,90);c.save_log('part3-'+name+'.txt');print(name,cmd,'\n'+out,flush=True)
    if '% Invalid' in out or '% Incomplete' in out or '% Ambiguous' in out:raise RuntimeError(name+' rejected '+cmd)
    return out
def conf(name,lines):
    for cmd in ['configure terminal']+lines+['end']:run(name,cmd)

# 2.2.1: subnet sizes and relative positions from the guide, using confirmed X=156.
vlans={2:('172.25.156.0/23','172.25.156.1'),3:('172.25.159.128/27','172.25.159.129'),
       4:('172.25.159.0/26','172.25.159.1'),5:('172.25.158.0/25','172.25.158.1'),
       6:('172.25.158.128/25','172.25.158.129'),7:('172.25.159.64/26','172.25.159.65'),
       8:('172.25.159.192/27','172.25.159.193'),9:('172.25.159.224/29','172.25.159.225')}
(E/'subnets.json').write_text(json.dumps(vlans,indent=2))

# 2.2.2 and 2.2.3: VLANs, routing, trunks.
run('ESW1','vlan database')
for v in range(2,8):run('ESW1',f'vlan {v}')
run('ESW1','exit')
lines=['ip routing','service dhcp']
for v in range(2,8):
    net,gw=vlans[v];mask=str(ipaddress.ip_network(net).netmask)
    lines += [f'interface Vlan{v}',f'ip address {gw} {mask}','no shutdown','exit']
for port in range(3):
    lines += [f'interface FastEthernet1/{port}','switchport trunk encapsulation dot1q',
              'switchport mode trunk','no shutdown','exit']
conf('ESW1',lines)
lines=['service dhcp','interface FastEthernet1/1','no shutdown','exit']
for v in [8,9]:
    net,gw=vlans[v];mask=str(ipaddress.ip_network(net).netmask)
    lines += [f'interface FastEthernet1/1.{v}',f'encapsulation dot1Q {v}',f'ip address {gw} {mask}','exit']
conf('R2',lines)
run('ESW1','show vlan-switch brief');run('ESW1','show interfaces trunk')

# 2.2.4: routed interconnections from the table.
conf('ESW1',['interface FastEthernet0/0','ip address 172.25.159.234 255.255.255.252','no shutdown','exit',
             'interface FastEthernet0/1','ip address 172.25.159.238 255.255.255.252','no shutdown','exit'])
conf('R1',['interface FastEthernet1/0','ip address 172.25.159.233 255.255.255.252','no shutdown','exit'])
conf('R2',['interface FastEthernet1/0','ip address 172.25.159.237 255.255.255.252','no shutdown','exit'])
for name,dest in [('R1','172.25.159.234'),('R2','172.25.159.238'),('ESW1','172.25.159.233'),('ESW1','172.25.159.237')]:run(name,'ping '+dest+' repeat 5')

# 2.2.5: retain existing defaults and add reachability for the new address block.
conf('R1',['ip route 172.25.156.0 255.255.252.0 172.25.159.234'])
conf('R2',['ip route 172.25.156.0 255.255.252.0 172.25.159.238'])
conf('ESW1',['ip route 0.0.0.0 0.0.0.0 172.25.159.237'])
conf('R3',['ip route 172.25.156.0 255.255.252.0 192.168.2.254',
           'access-list 2 permit 172.25.156.0 0.0.3.255'])
for name in cs:run(name,'show ip route')

# 2.2.6: DHCP pools on R1, relays on the VLAN gateways.
lines=['service dhcp']
for v,(net,gw) in vlans.items():
    n=ipaddress.ip_network(net)
    lines += [f'ip dhcp excluded-address {gw}',f'ip dhcp pool VLAN{v}',
              f'network {n.network_address} {n.netmask}',f'default-router {gw}','exit']
conf('R1',lines)
for name,vs in [('ESW1',range(2,8)),('R2',[8,9])]:
    lines=[]
    for v in vs:lines += [f'interface '+(f'Vlan{v}' if name=='ESW1' else f'FastEthernet1/1.{v}'),
                         'ip helper-address 192.168.3.1','exit']
    conf(name,lines)

linklist=api(base+'/links')
caplinks=[l['link_id'] for l in linklist if any(e['node_id']==nodes['ESW1']['node_id'] and e['adapter_number']==0 for e in l['nodes'])]
capture('3-vlan-dhcp',caplinks)
leases={}
try:
    for v in range(2,10):
        name='PC'+str(v+5);c=Console(name,nodes[name]['console']);cs[name]=c
        out=run(name,'ip dhcp');out=run(name,'show ip')
        match=re.search(r'IP/MASK\s*:\s*(\d+\.\d+\.\d+\.\d+)/',out)
        if match:leases[v]=match.group(1)
        run(name,'ping '+vlans[v][1]+' -c 3')
    (E/'vlan-leases.json').write_text(json.dumps(leases,indent=2))
    for v in range(2,10):
        name='PC'+str(v+5)
        for dest in ['192.168.1.100','192.168.102.2']:
            run(name,'ping '+dest+' -c 3')
    for v,dest in leases.items():run('PC7','ping '+dest+' -c 3')
    run('R1','show ip dhcp pool');run('R1','show ip dhcp binding');run('R1','show ip dhcp server statistics')
finally:capture('',caplinks,False)
for name,c in cs.items():
    run(name,'write memory' if name in ['R1','R2','R3','ESW1'] else 'save')
    c.close()
print('PART3 COMPLETE',flush=True)
