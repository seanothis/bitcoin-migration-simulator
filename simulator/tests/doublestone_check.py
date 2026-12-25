"""Separate check of DoubleStone, which independent_check.py doesn't cover. Python 3, no packages:  python3 tests/doublestone_check.py

Written from the rules in MODEL.md. It keeps one plain list of who is waiting and who holds what, and steps through whole months.
It shares the model's assumptions and the input data, but none of its code. Agreement shows the arithmetic is right, not the assumptions.

It covers all five options: BTC moved, with no bare path, on bare k1, at risk in both breaks and upgraded later, and the block space for
first and second moves. It also finds the level of default conversion at which DoubleStone with strict defaults equals Waystone.

It refuses to run (ValueError) for any setting not in BASE, for dates that aren't whole months, and whenever blocks would fill up. So it
doesn't cover full blocks, key hiding, exposure by coin size, a size cutoff, fixed holdouts, steps shorter than a month, or start dates.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from independent_check import SATS, SIZES, NEVER, OLD                              # input data only
BASE=dict(T=48,act=12,actW=0,actH=0,actD=0,rK=6,rP=6,xW=0,xH=0,half=9,paceW=0,bL=20,bM=20,bS=20,stay=0,hold=25,temp=50,come=18,later=10,interim=0,single=50,covS=80,covO=50,accept=90,defStart=0,vis=0,bareX=1,backup=90,backupPerm=90,commit=0,use=0,dorm=2.02)
WHOLE=('T','act','actW','actH','actD','rK','rP','xW','xH','defStart','commit','use'); ROOM=.30*30.4*144e6; FIRST,SECOND=146,128
part=lambda half:1-.5**(1/half)                                                   # share that moves in one month

def run(o,settings):
    if set(settings)-set(BASE): raise ValueError('outside what this check covers: '+', '.join(sorted(set(settings)-set(BASE))))
    q={**BASE,**settings}
    if any(q[k]!=int(q[k]) for k in WHOLE): raise ValueError('outside what this check covers: part of a month')
    way,label,default=o=='W',o in('D','DX'),o in('HX','DX')
    act=max(0,q['act']+(q['actW'] if way else q['actH']+(q['actD'] if label else 0))); extra=q['xW'] if way else q['xH']
    strong_from=act+max(0,q['rP']+extra); bare_from=act+max(0,q['rK']+extra)
    offered_from=strong_from+q['defStart']; backups_from=max(act,strong_from+q['commit']); usable_from=max(backups_from,strong_from+q['use'])
    first=0 if way else q['interim']/100; seen=q['vis']/100 if label else 0
    won=(q['single']*q['covS']+(100-q['single'])*q['covO'])/1e4*q['accept']/100 if default else 0
    move=part(q['half']*(1+q['paceW']/100 if way else 1)); catch_up=part(q['half']); upgrade=1-(1-q['later']/100)**(1/12); reconsider=part(q['come'])
    groups=[]
    for size,bands in SIZES.items():
        gone={k:q['dorm']*1e6*NEVER.get(k,0) for k in bands}; each={k:50 if k==4 else SATS[k][1]/1e8/SATS[k][0] for k in bands}
        prefer=q['b'+size]/100*(1-q['stay']/100); refuse=prefer*q['hold']/100; want=1-q['stay']/100-prefer
        groups.append(dict(btc=sum(SATS[k][1]/1e8-gone[k] for k in bands),coins=sum(SATS[k][0]-gone[k]/each[k] for k in bands),strong=0.,later=0.,
            waiting={'strong':want*(1-first),'strong or first':want*first,'bare':0.,'bare or first':0.,'default':0.,'default or first':0.,'may reconsider':refuse*q['temp']/100,'never':refuse*(1-q['temp']/100)},
            held={who:{'no backup path':0.,'backup path':0.} for who in('meanwhile','flexible','may reconsider','never')}))
        choose(groups[-1]['waiting'],prefer-refuse,way,seen,won,first)
    space=[0.,0.]
    for month in range(q['T']):
        strong,bare,offered=month>=strong_from,not way and month>=bare_from,default and month>=offered_from
        kind='backup path' if month>=backups_from else 'no backup path'; need=[0.,0.]
        for g in groups:
            w,h=g['waiting'],g['held']; ups=[]
            if strong:                                                            # some holdouts come round, once stronger-key wallets exist
                y=w['may reconsider']*reconsider; w['may reconsider']-=y; choose(w,y,way,seen,won,first)
                for k,v in h['may reconsider'].items(): h['may reconsider'][k]-=v*reconsider; h['flexible'][k]+=v*reconsider
                ups=[(h[who],k,h[who][k]*rate) for who,rate in(('meanwhile',catch_up),('flexible',upgrade)) for k in h[who]]     # sized before this month's first moves
            for who in list(w):
                if who.startswith('strong'): to='strong' if strong else 'meanwhile' if bare and who.endswith('first') else None
                elif way: to='strong' if strong and who in('bare','bare or first') else None
                elif who.startswith('default'): to='strong' if offered else 'flexible' if bare else 'strong' if strong and who.endswith('first') else None
                elif who.startswith('bare'): to='flexible' if bare else 'strong' if strong and who.endswith('first') else None
                else: to=who if bare else None
                if to is None: continue
                y=w[who]*move; w[who]-=y; need[0]+=y*g['coins']*FIRST
                if to=='strong': g['strong']+=y
                else: h[to][kind]+=y
            for box,k,y in ups: box[k]-=y; g['strong']+=y; g['later']+=y; need[1]+=y*g['coins']*SECOND
        if sum(need)>ROOM: raise ValueError('outside what this check covers: blocks would fill up')
        space=[a+b for a,b in zip(space,need)]
    never=q['dorm']*1e6; public=(5617017.06-min(never,OLD))/(20128047.94-never); bare_public=min(1,public*q['bareX']); live=q['T']>=usable_from
    r=dict(moved=0.,strong=0.,bare=0.,slow=0.,fast=0.,later=0.)
    for g in groups:
        bare=sum(sum(x.values()) for x in g['held'].values()); old=1-g['strong']-bare
        stuck=sum(sum(x.values())-(x['backup path']*(q['backupPerm'] if who=='never' else q['backup'])/100 if live else 0) for who,x in g['held'].items())*(1-bare_public)
        slow=old*public+bare*bare_public
        for k,v in dict(moved=g['strong']+bare,strong=g['strong'],bare=bare,slow=slow,fast=old+bare*bare_public+stuck,later=g['later']).items(): r[k]+=v*g['btc']
    return {**r,'first_vb':space[0],'second_vb':space[1]}

def choose(waiting,x,way,seen,won,first):
    """Flexible owners who prefer bare k1. The label comes first: whoever it persuades wants stronger keys from then on. Defaults act on the rest."""
    if way: waiting['bare']+=x; return                                            # Waystone has no bare k1, so they use stronger keys
    for name,share in(('strong',seen),('default',(1-seen)*won),('bare',(1-seen)*(1-won))):
        waiting[name]+=x*share*(1-first); waiting[name+' or first']+=x*share*first

def conversion(settings,kind,gap):
    """Share of eligible BTC that defaults must win over for DoubleStone minus Waystone to equal gap. None if there's no such share."""
    q=dict(settings,single=100,accept=100); goal=run('W',q)[kind]+gap; f=lambda c:run('DX',{**q,'covS':c})[kind]-goal; a,b=f(0),f(100)
    if a*b>0 or a==b: return None
    lo,hi=0.,100.
    for _ in range(45):
        c=(lo+hi)/2
        if f(c)*a>0: lo=c
        else: hi=c
    return (lo+hi)/2

CASES={'Label only':dict(vis=20),'Label, stronger wallets two months later':dict(vis=20,rP=8),'Label, half take the first wallet':dict(vis=20,rP=12,interim=50),'Label, everyone takes the first wallet':dict(vis=20,rP=12,interim=100),
 'Label, stronger wallets first':dict(vis=20,rK=12,interim=50),'No label effect, different dates':dict(rP=12,interim=50),'Everyone persuaded, nobody refuses':dict(vis=100,bL=100,bM=100,bS=100,hold=0,rP=12,interim=50),
 'Everyone persuaded, holdouts come round':dict(vis=100,hold=60,temp=80,come=6,rP=10,interim=30),'Late default':dict(vis=30,rP=9,defStart=6,interim=40),'Late default, stronger wallets first':dict(vis=30,rK=12,defStart=9,interim=70),
 'Early backups':dict(vis=25,rP=12,commit=-6,interim=50),'Early backups, usable early, few bare keys public':dict(vis=25,rP=12,commit=-6,use=-6,interim=50,bareX=.5,backup=70,backupPerm=20),
 'DoubleStone starts earlier':dict(vis=10,actD=-6,rP=9),'Mixed':dict(T=60,act=15,actW=-2,actH=3,actD=2,rK=4,rP=11,xW=1,xH=-2,half=7,paceW=20,bL=12,bM=28,bS=45,stay=8,hold=35,temp=40,come=10,later=15,interim=35,vis=18,covS=70,covO=30,accept=80,defStart=3,bareX=1.4,backup=80,backupPerm=45,use=2,dorm=1.2)}
if __name__=='__main__':
    out={}
    for name,q in CASES.items():
        out[name]={'settings':q,'balances':{o:run(o,q) for o in('W','H','HX','D','DX')},'conversion':{k:[conversion(q,k,gap) for gap in(0,-5e4,5e4)] for k in('slow','fast')}}
    print('{\n'+',\n'.join(json.dumps(n)+':'+json.dumps(x,separators=(',',':')) for n,x in out.items())+'\n}')
