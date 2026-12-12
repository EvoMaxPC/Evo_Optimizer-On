import json,glob,subprocess
caps=[]
for f in sorted(glob.glob('catalog/capabilities/*.json')):
    caps+=json.load(open(f,encoding='utf-8'))['capabilities']
ids={c['id']:c for c in caps}
def p(ok,m): print(('PASA  ' if ok else 'FALLA ')+m)
def g(i,k): return str(ids[i].get(k)).lower() if i in ids else 'no existe'
print('CAPS_TOTAL',len(caps),'SEC13',len([c for c in caps if str(c.get('sectionId'))=='13']))
for c in caps:
    if str(c['privilege']).lower()=='trustedinstaller':
        p(str(c['risk']).lower() in ('high','critical'),'TrustedInstaller con riesgo >= High: '+c['id']+' '+str(c['risk']))
for i in ['security.defender.enable','security.mitigations.windows-default','security.mitigations.enable']:
    p(g(i,'risk')=='high' and g(i,'restore')=='restorepoint' and g(i,'securityimpact')=='improves' and g(i,'state')=='specified','atributos '+i+' '+g(i,'risk')+'/'+g(i,'confirmation')+'/'+g(i,'restore'))
for i in ['security.panel.firewall.open','security.panel.security-maintenance.open']:
    p(g(i,'restore')=='none' and g(i,'reversibility')=='nothingtorestore' and g(i,'risk')=='safe' and g(i,'privilege')=='user','panel '+i)
bad=[(a['id'],b) for a in caps for b in (a.get('conflictsWith') or []) if b not in ids or a['id'] not in (ids[b].get('conflictsWith') or [])]
p(not bad,'conflictsWith simetrico '+str(bad))
d=subprocess.run(['git','diff','--name-only','577fc195','HEAD','--','src'],capture_output=True,text=True).stdout.split()
p(d==['src/Evo.Core/Actions/CommandAllowlist.cs'],'src cambia solo CommandAllowlist.cs: '+str(d))
t=open('tools/ledger_extract/build_final_reconciliation.py',encoding='utf-8').read()
p(t.count('no se mapea a modo seguro sin evidencia')>=2,'notas Absent 431/446 con texto exacto')
