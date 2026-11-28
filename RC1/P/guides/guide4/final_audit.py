from labctl import *
import difflib

base='/projects/'+PROJECT
nodes=api(base+'/nodes');links=api(base+'/links')
(E/'nodes-final.json').write_text(json.dumps(nodes,indent=2))
(E/'links-final.json').write_text(json.dumps(links,indent=2))
before_nodes=json.loads((E/'nodes-baseline.json').read_text())
before_links=json.loads((E/'links-baseline.json').read_text())
assert {n['node_id'] for n in before_nodes} <= {n['node_id'] for n in nodes}
assert {l['link_id'] for l in before_links} <= {l['link_id'] for l in links}
assert not any(n['node_type']=='cloud' for n in nodes)
for old in before_nodes:
    if old['node_type']=='ethernet_switch':
        new=next(n for n in nodes if n['node_id']==old['node_id'])
        assert old['properties']==new['properties'],old['name']
assert not any(l['capturing'] for l in links)
print('PRESERVATION: all original nodes/links and original switch configurations retained; no Cloud; captures stopped.',flush=True)

def canon(s):
    p=s.find('\n!\n')
    q=s.rfind('\nend')
    if p<0 or q<p:raise RuntimeError('Missing complete IOS configuration')
    config=s[p+1:q+4]
    return config,'\n'.join(x.rstrip() for x in config.splitlines() if x.strip() and not x.startswith('!'))
saved={}
for name in ['R1','R2','R3','ESW1']:
    n=next(n for n in nodes if n['name']==name);c=Console(name,n['console'])
    print(name,c.cmd('write memory',90),flush=True)
    running=c.cmd('show running-config',90)
    startup=c.cmd('show startup-config',90)
    cr,nr=canon(running);cs,ns=canon(startup)
    (E/(name+'-final-running.cfg')).write_text(cr+'\n')
    (E/(name+'-final-startup.cfg')).write_text(cs+'\n')
    saved[name]=nr==ns
    print(name,'running matches startup:',saved[name],flush=True)
    if not saved[name]:print('\n'.join(difflib.unified_diff(nr.splitlines(),ns.splitlines())),flush=True)
    commands=['show ip interface brief','show ip route']
    if name=='R3':commands += ['show interfaces GigabitEthernet0/0','show ip nat translations','show ip nat statistics','show ipv6 interface brief','show ipv6 route','show ipv6 neighbors']
    if name=='ESW1':commands += ['show vlan-switch brief','show interfaces trunk']
    if name=='R1':commands += ['show ip dhcp pool','show ip dhcp binding']
    for cmd in commands:print(name,c.cmd(cmd,90),flush=True)
    c.save_log(name+'-final-save-audit.txt');c.close()

# Preserve original VPCS IPv4 addressing and save every VPCS node.
for n in nodes:
    if n['node_type']!='vpcs':continue
    c=Console(n['name'],n['console'])
    info=c.cmd('show ip',45)
    print(n['name'],info,flush=True)
    before=E/(n['name']+'-audit.txt')
    if before.exists():
        old=re.search(r'IP/MASK\s*:\s*(\S+)',before.read_text()).group(1)
        now=re.search(r'IP/MASK\s*:\s*(\S+)',info).group(1)
        assert old==now,(n['name'],old,now)
        oldgw=re.search(r'GATEWAY\s*:\s*(\S+)',before.read_text()).group(1)
        newgw=re.search(r'GATEWAY\s*:\s*(\S+)',info).group(1)
        assert oldgw==newgw,(n['name'],oldgw,newgw)
    print(c.cmd('save',45),flush=True)
    c.save_log(n['name']+'-final-save-audit.txt');c.close()

api(base,'PUT',{'name':'guide4'})
p=json.loads((ROOT/'untitled/guide4.gns3').read_text())
assert {n['node_id'] for n in nodes}=={n['node_id'] for n in p['topology']['nodes']}
assert {l['link_id'] for l in links}=={l['link_id'] for l in p['topology']['links']}
(E/'project-final.gns3').write_text(json.dumps(p,indent=2))
(E/'save-verification.json').write_text(json.dumps({'router_running_matches_startup':saved,'original_topology_retained':True,'original_vpcs_ipv4_retained':True,'cloud_present':False,'project_file_matches_api':True},indent=2))
assert all(saved.values())
print('FINAL SAVE AND PRESERVATION AUDIT PASSED',flush=True)
