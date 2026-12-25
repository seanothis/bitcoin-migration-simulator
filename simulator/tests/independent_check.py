"""Separate check of version 3.2, written from the equations on the page. Python 3, no packages.

It follows cohorts by who the owner is, the month they moved and the month they became willing to upgrade.
It shares the model's assumptions and input data, but none of its code. Agreement shows the arithmetic is right, not the assumptions.

It covers BTC balances for Waystone, Hashstone and Hashstone with strict defaults, for every whole start month, with separate wallet
dates, late defaults, backups that arrive late, holdouts' own backup rate and the never-moving cap. It also looks for level points
between neighbouring whole months where the lead changes, and rejects any where its own balances aren't equal.

It refuses to run (ValueError) for DoubleStone, for any setting not listed in BASE, and whenever blocks could fill up.
So it doesn't cover full blocks, key hiding, exposure by coin size, a size cutoff or fixed holdouts. It also doesn't check output
counts, fees, milestones, links or exports, or look for several level points inside one month.
"""
import json, sys, math
SATS=[(21599283,7434175604256),(11900277,37698283052752),(4148181,123387009232526),(914003,227206866751207),(141891,460105421281538),(20802,565984625825056),(1978,431380047121433),(62,144916680556407),(1,13001007836500)]
SIZES={'L':[5,6,7,8],'M':[3,4],'S':[0,1,2]}; NEVER={4:.90,5:.06,2:.04}; OLD=2024170
BASE=dict(T=48,act=12,actW=0,actH=0,rK=6,rP=6,xW=0,xH=0,half=9,paceW=0,bL=20,bM=20,bS=20,stay=0,hold=25,temp=50,come=18,later=10,interim=0,single=50,covS=80,covO=50,accept=90,defStart=0,exp=None,bareX=1,backup=90,backupPub=90,backupPerm=90,commit=0,use=0,dorm=2.02)
COUNT=sum(n for n,_ in SATS); ROOM=.30*30.4*144e6                               # most outputs that could be in the pool; block space for moving, vB a month
def when(o,q,first=None):
    ban=o=='W'; act=max(0,q['act']+(q['actW'] if ban else q['actH'])); x=q['xW'] if ban else q['xH']
    rS=max(0,q['rP']+x); rB=math.inf if ban else max(0,q['rK']+x)
    if first is not None: act=first-min(rS,rB)
    tC=max(act,act+rS+q['commit'])
    return act+rS, act+rB, act+rS+q['defStart'], tC, max(tC,act+rS+q['use'])
def run(o,T,q,first=None):
    if o not in('W','H','HX'): raise ValueError('outside what this check covers: '+str(o))
    if set(q)-set(BASE): raise ValueError('outside what this check covers: '+', '.join(sorted(set(q)-set(BASE))))
    q={**BASE,**q}; fastest=q['half']*min(1,1+q['paceW']/100); again=max(1-(1-q['later']/100)**(1/12),1-.5**(1/q['half']) if q['interim'] else 0)
    if COUNT*max((1-.5**(1/fastest))*146,again*128)>ROOM: raise ValueError('outside what this check covers: blocks could fill up')   # an upper limit: every output is either waiting to move or able to upgrade
    never=q['dorm']*1e6
    rate=(5617017.06-min(never,OLD))/(20128047.94-never) if q['exp'] is None else q['exp']/100
    ban=o=='W'; tS,tB,tD,tC,tU=when(o,q,first)
    half=q['half']*(1+q['paceW']/100 if ban else 1); i=0 if ban else q['interim']/100
    won=(q['single']*q['covS']+(100-q['single'])*q['covO'])/1e4*q['accept']/100 if o=='HX' else 0
    xb=min(1,rate*q['bareX']); live=T>=tU-1e-9
    tot=dict(moved=0,strong=0,path=0,only=0,slow=0,fast=0,later=0)
    on=lambda t0,m:max(0,min(1,m+1-t0)) if t0<math.inf else 0                  # how much of month m comes after t0
    for g,bands in SIZES.items():
        V=sum(SATS[k][1] for k in bands)/1e8-sum(never*NEVER.get(k,0) for k in bands)
        pref=q['b'+g]/100*(1-q['stay']/100); hold=pref*q['hold']/100; rest=1-q['stay']/100-pref
        S={'strong':0.,'bare':0.,'later':0.,'stuck':0.,'only':0.}
        def create(m,share,kind,willing,permanent):
            """share of owners moving in month m. kind says which wallet they take."""
            s,b,d,c=on(tS,m),on(tB,m),on(tD,m),on(tC,m)
            window={'strong':s,'bare':b,'default':max(b,d),'first':max(s,b),'first-bare':max(s,b),'first-default':max(s,b)}[kind]
            if ban: window=s
            if window<=0: return
            # first-default: stronger keys until a bare-k1 wallet exists, bare k1 until the default is offered, then stronger keys again
            up={'strong':1,'bare':0,'default':d/window,'first':s/window,'first-bare':max(0,s-b)/window,'first-default':(max(0,s-b)+d if b>d else s)/window}[kind]
            if ban: up=1
            S['strong']+=share*up; rem=share*(1-up)
            if rem<=0: return
            bw=b if kind in('bare','first-bare') else window*(1-up)               # part of the month in which bare k1 was being created
            com=min(1,c/bw) if kind in('bare','first-bare') else min(1,max(0,c-d)/bw) if kind=='first-default' else min(1,max(0,c-window*up)/bw)
            if kind=='first': left=rem*.5**(max(0,T-max(m+1,tS))/q['half'])         # only took bare k1 while waiting
            elif willing is None: left=rem
            else: left=rem*(1-q['later']/100)**(max(0,T-max(m+1,willing,tS))/12)
            S['strong']+=rem-left; S['later']+=rem-left; S['bare']+=left
            cov=(q['backupPerm'] if permanent else q['backup'])/100; pub=(q['backupPerm'] if permanent else q['backupPub'])/100; w=com if live else 0
            S['stuck']+=left*(1-xb)*(1-w*cov); S['only']+=left*(xb*(1-w*pub)+(1-xb)*(1-w*cov))
        starts={'strong':lambda m:on(tS,m),'bare':lambda m:on(tB,m),'default':lambda m:max(on(tB,m),on(tD,m)),'first':lambda m:max(on(tS,m),on(tB,m)),'first-bare':lambda m:max(on(tS,m),on(tB,m))}
        starts['first-default']=starts['first-bare']
        def owners(share,kind,since,permanent=False,waiting_kind=None):
            """kind before `since` is what a holdout does; afterwards they're flexible."""
            left=share
            for m in range(T):
                k=kind if since is not None and m>=since else (waiting_kind or kind)
                if ban and (permanent or (since is not None and m<since)): continue
                w=on(tS,m) if ban else starts[k](m); mv=left*(1-.5**(w/half)); left-=mv
                if mv>0: create(m,mv,k,since,permanent)
        owners(rest*(1-i),'strong',-1); owners(rest*i,'first',-1)
        flex=[('bare',(1-won)*(1-i)),('default',won*(1-i)),('first-bare',(1-won)*i),('first-default',won*i)] if not ban else [('strong',1)]
        for kind,f in flex: owners((pref-hold)*f,kind,-1)
        owners(hold*(1-q['temp']/100),'bare',None,True)
        w=hold*q['temp']/100
        for m in range(T):                                                        # temporary holdouts who come round in month m
            c=w*(1-.5**(on(tS,m)/q['come'])); w-=c
            if c>0:
                for kind,f in flex: owners(c*f,kind,m,False,'bare')
        if w>0 and not ban: owners(w,'bare',None)                                 # and those who haven't by month T
        leg=1-S['strong']-S['bare']
        for n,v in dict(moved=S['strong']+S['bare'],strong=S['strong'],path=leg+S['bare'],only=leg+S['only'],slow=leg*rate+S['bare']*xb,fast=leg+S['bare']*xb+S['stuck'],later=S['later']).items(): tot[n]+=v*V
    return tot
def level(q,o,kind,way,T):
    """The difference at every whole start month, and the level points between months where the lead changes. way 'W': Waystone's date moves. way 'O': the other option's."""
    mv,fx=('W',o) if way=='W' else (o,'W'); s=when(mv,{**BASE,**q,'act':0,'actW':0,'actH':0}); lag=min(s[0],s[1]); goal=run(fx,T,q)[kind]; f=lambda x:run(mv,T,q,x)[kind]-goal
    if lag>T: return [],[]
    v=[f(lag+k) for k in range(T-lag+1)]; out=[]
    for k,x in enumerate(v):
        if abs(x)<1e-3: out.append(float(lag+k)); continue
        if k+1<len(v) and abs(v[k+1])>=1e-3 and x*v[k+1]<0:
            a,b=lag+k,lag+k+1
            for _ in range(22):
                c=(a+b)/2; y=f(c)
                if y*x>0:a=c
                else:b=c
            if abs(y)<1: out.append(round((a+b)/2,3))                             # a jump changes sign without ever being level
    return [round(x,3) for x in v],out
if __name__=='__main__':
    import os
    cases=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cases.json'))); out={}
    for n,q in cases.items():
        T=q.get('T',48); W={f'{o} {k} {w}':level(q,o,k,w,T) for o in('H','HX') for k in('slow','fast') for w in('W','O')}
        out[n]={'balances':{o:run(o,T,q) for o in('W','H','HX')},'whole':{k:x[0] for k,x in W.items()},'level':{k:x[1] for k,x in W.items()}}
    print('{\n'+',\n'.join(json.dumps(n)+':'+json.dumps(x,separators=(',',':')) for n,x in out.items())+'\n}')
