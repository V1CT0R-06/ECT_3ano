from labctl import *
r=Console('R3',5015)
def run(c,cmd):
    out=c.cmd(cmd,90);c.save_log('part4-'+c.name+'.txt');print(c.name,cmd,'\n'+out,flush=True)
    if '% Invalid' in out:raise RuntimeError(cmd)
    return out
def conf(lines):
    for cmd in ['configure terminal']+lines+['end']:run(r,cmd)
def verify():
    run(r,'show ipv6 interface');run(r,'show ipv6 interface brief');run(r,'show ipv6 route')

# No Cloud and no host physical-interface operations. These are independent router tasks.
conf(['ipv6 unicast-routing','interface GigabitEthernet0/0','ipv6 enable','no shutdown'])
verify()
conf(['interface GigabitEthernet0/0','ipv6 address 2001:5755:1:1::156/64'])
verify()
conf(['interface GigabitEthernet0/0','ipv6 address 2001:5755:1:2::/64 eui-64'])
verify()
out=run(r,'show ipv6 interface brief')
ll=re.search(r'FE80::[0-9A-F:]+',out,re.I).group(0)
eui=re.search(r'2001:5755:1:2:[0-9A-F:]+',out,re.I).group(0)
links=['b4fbbb0a-ea05-4f0f-ba05-76bd730b6dee','c5553fb4-1a75-4785-af63-be95dded6c7b','eb56b691-f03f-4421-90ec-69653a192e5d']
capture('4-vpcs-ipv6-supplementary',links)
try:
    pcs=[]
    for name,port in [('PC5',5009),('PC6',5011)]:
        c=Console(name,port);pcs.append(c)
        run(c,'ip auto');run(c,'show ipv6');run(c,'show ip')
        for dest in [ll,'2001:5755:1:1::156',eui]:run(c,'ping '+dest+' -c 5')
        run(c,'save')
    for c in pcs:c.close()
    run(r,'show ipv6 neighbors')
finally:capture('',links,False)
run(r,'write memory');r.close()
print('PART4 INDEPENDENT TASKS COMPLETE; ALL PHYSICAL ETHERNET TASKS LEFT UNFINISHED',flush=True)
