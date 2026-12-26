"""4 풍선. 바람이 꽉 찬 글자. 검은 것은 모두 볼록하고 흰 것은 모두 뾰족하다.
획마다 가운데가 팽팽하게 부풀고, 꺾인 안쪽은 주름으로 파고든다. 바람은 위로, 무게는 아래로 간다(윗면은 둥글고 바닥은 판판하다)"""
from core import *
from han import *
from fontTools.pens.recordingPen import RecordingPen
EN,KO,WT='Baramtteok','바람떡체',900
CAP,XH,SB,SP=730,560,40,240      # 대문자 높이, 소문자 높이, 곧은 옆의 여백, 낱말 사이
OPT,DEPTH=.36,110
def cross(a,b): return a[0]*b[1]-a[1]*b[0]
class Air:
    """바람의 성질. 길이는 모두 획 굵기에 대한 몫"""
    capT=(.86,.17,.3); capB=(.8,.15,.24)    # 획의 끝(위, 아래): 휘기 시작하는 거리, 긴 변 손잡이, 끝면 손잡이
    elbT=(.95,.27); elbB=(.8,.21)              # 바깥 모서리(위, 아래): 거리, 손잡이
    cr=.35; mo=(.68,.24); hk=.6                # 주름의 길이, 어귀(거리, 손잡이), 끝의 뾰족함
    near,least,lean,neck,both=1.2,.08,1.6,.9,.5; push=.4                         # 옆 토막의 길이가 굵기의 near배, 너비가 neck배보다 작으면 주름도 그만큼 짧게(least 아래로는 줄이지 않는다). 그때 주름은 짧은 변을 따라 곧게 파고든다
    RB=1500; sag=(.13,.065,.08)                 # 긴 변의 둥글기와 그 한도(윗면, 바닥, 옆면)
    wa=62                                      # 허리에서 두 배가 만나는 각도
    sh=.16; ob=1                               # 둥근 어깨가 변을 더 쓰는 몫; 둔각 어깨의 거리 한도(맞은편 변에 대한 몫)
    even=0                                     # 두 변의 길이가 비슷할수록 주름이 가운데로 파고들게(클수록 빨리 기운다). 0이면 짧은 변만 따른다
    into=0; iw=.45                             # 주름이 파고들 방향을 정해 둘 때: 1이면 가로로, 2면 세로로. 다른 쪽으로 기우는 몫
    dome=.33                                   # 짧은 토막의 끝면 손잡이(클수록 둥글다)
    low=.07                                    # 가장 넓은 곳이 가운데보다 얼마나 낮은지
    cm=.8                                      # 가랑이 옆 변에서 가장 부푼 곳이 발끝에서 떨어진 거리(굵기에 대한 몫)
    rnd=.44                                    # 로마자 둥근 어깨의 손잡이. 작을수록 네모에 가깝게 부푼다
    blunt=6                                    # 배가 깊은 변일수록 끝을 짧게 굴려 잎처럼 뾰족해지지 않게
    hip=.5                                     # 정한 배가 꺾인 어깨 쪽으로 내려가는 몫의 바닥. 옆 변이 넉넉하면 배마다 정한 몫(bel의 다섯째)을 따르고, 짧은 획 끝은 이만큼만 내려가 부리처럼 뾰족해지지 않는다
    bt=.6                                      # 배를 정한 변을 찾을 때 봐주는 높이 차(기울어진 변)
    bel=()                                     # 가로 변마다 따로 정한 배: (y, 윗면 1 아랫면 0, 깊이의 한도, 둥글기, 어깨로 내려가는 몫)
def puff(Q,t,A_=Air,**kw):
    """꺾은선 Q에 바람을 넣는다. Q: 모서리 목록들(검은 쪽이 왼쪽). 모서리는 (x,y) 또는 (x,y,k), 주름은 (x,y,k,방향)도 된다. 다섯째가 있으면 깊이를 옆 변에 따라 줄이지 않는다.
    볼록한 모서리에서 k=1은 획의 끝, 다른 수는 둥글기의 배율. 오목한 모서리에서 k는 주름 깊이의 배율(없으면 1)"""
    S=type('S',(A_,),kw) if kw else A_; out=Path(); P=out.getPen()
    for q in Q:
        n=len(q); ab=[len(a)>4 for a in q]; tg=[a[2] if len(a)>2 else None for a in q]; dr=[a[3] if len(a)>3 else S.into for a in q]; q=[a[:2] for a in q]
        L=[math.dist(q[i],q[(i+1)%n]) for i in range(n)]; d=[unit(sub(q[(i+1)%n],q[i])) for i in range(n)]; N=[(e[1],-e[0]) for e in d]
        pn=[(tg[i] or 1)<=-10 for i in range(n)]; cv=[cross(d[i-1],d[i])>0 and not pn[i] for i in range(n)]; cr=[not cv[i] and -10<(tg[i] or 1)<0 for i in range(n)]; A=[.5-S.low*d[i][1] if not(cr[i] or cr[(i+1)%n]) else 1-min(.55,t*S.cm/L[i]) if cr[i] else min(.55,t*S.cm/L[i]) for i in range(n)]; M=[add(q[i],d[i],L[i]*A[i]) for i in range(n)]
        for i in range(n):
            J=(i,(i+1)%n)
            if cv[J[0]] and cv[J[1]] and any(tg[j] not in(None,1) for j in J): a,b=[(tg[j] or 1)*math.tan(min(2.3,math.acos(max(-1,min(1,d[j-1][0]*d[j][0]+d[j-1][1]*d[j][1]))))/2) for j in J]; A[i]=.5+(a/(a+b)-.5)*.9-S.low*d[i][1]; M[i]=add(q[i],d[i],L[i]*A[i])
        for i in range(n):      # 둥근 어깨(배율 1.5 넘는 것) 맞은편이 주름이면 어깨가 변을 더 많이 쓴다
            e=(i+1)%n
            if cv[i]!=cv[e] and not(cr[i] or cr[e]) and (tg[i if cv[i] else e] or 1)>=1.5: k=S.sh*(.7 if pn[i] or pn[e] else 1); A[i]=(.5+k if cv[i] else .5-k)-S.low*d[i][1]; M[i]=add(q[i],d[i],L[i]*A[i])
        for i in range(n):      # 짧은 토막은 가장 부푼 곳을 주름 쪽으로 밀어 끝을 엄지처럼 둥글게
            k=S.push*max(0,1-L[i]/t/S.near); e=(i+1)%n
            if cv[i]!=cv[e] and not(cr[i] or cr[e]): j,far=(e,(e+1)%n) if cv[i] else (i-1,i-1); k*=min(1,(L[j] if cv[far] else 1e9)/L[i])**2; A[i]+=k if cv[i] else -k; M[i]=add(q[i],d[i],L[i]*A[i])
        cp=[cv[i] and tg[i]==1 for i in range(n)]
        z=lambda i:min(1,L[i]/t/S.near)
        def Z(j):
            """주름 깊이의 몫. 옆 변이 짧을수록, 둘 다 짧으면 더, 토막이 좁을수록 얕다"""
            a,b=z(j-1) if cv[j-1] else 1,z(j) if cv[(j+1)%n] else 1; w=min(L[j-2] if cv[j-1] and cv[j-2] else 1e9,L[(j+1)%n] if cv[(j+1)%n] and cv[(j+2)%n] else 1e9)/t/S.neck
            return max(S.least,min(min(a,b)*max(a,b)**S.both,w))
        K=[1 if cv[j] else abs(tg[j]) if cr[j] else tg[j] if ab[j] else (1 if tg[j] is None else tg[j])*Z(j) for j in range(n)]
        end=[cp[i] and cp[(i+1)%n] and not(cp[i-1] and L[i-1]<L[i]-.01) and not(cp[(i+2)%n] and L[(i+1)%n]<L[i]-.01) for i in range(n)]      # 획의 끝면
        th_=[math.acos(max(-1,min(1,d[i-1][0]*d[i][0]+d[i-1][1]*d[i][1]))) for i in range(n)]; bend=[(1-4/3*math.tan(a/4)/math.tan(a/2))/.4477 if .05<a<3.1 else 1 for a in th_]
        U,T_=[None]*n,[None]*n
        for j in range(n):
            if cv[j] or pn[j]: continue
            i=j-1; k=Z(j)**S.lean; a=L[i] if cv[i] else 1e9; b=L[j] if cv[(j+1)%n] else 1e9; k=max(k,(min(a,b)/max(a,b))**S.even) if S.even else k; w=(1,k) if a<=b else (k,1); w=((1,S.iw) if abs(d[i][dr[j]-1])>.7 else (S.iw,1)) if dr[j] else w; w=(1,1) if cr[j] else w
            U[j]=unit((d[i][0]*w[0]-d[j][0]*w[1],d[i][1]*w[0]-d[j][1]*w[1])); T_[j]=add(q[j],U[j],S.cr*t*K[j])
        def half(i,j,sg):
            """변 i의 꼭대기에서 모서리 j로 가는 반쪽: 휘기 시작하는 점, 접선, 손잡이, 그 앞의 길이"""
            D=L[i]*((1-A[i]) if sg>0 else A[i]); a=j-1; dd=(d[i][0]*sg,d[i][1]*sg); B_=next(((v,R_,h_) for y,u,v,R_,h_ in S.bel if u==(N[i][1]>0) and abs(N[i][1])>.95 and abs(y-M[i][1])<S.bt),None)
            if cr[j] or pn[j]: return M[i],dd,D*.42,0
            if cv[j]:
                top=d[a][1]-d[j][1]>0
                if end[i]: k=(S.capT if top else S.capB)[2]; h=min(L[i-1],L[(i+1)%n]); return M[i],dd,(k+max(0,min(1,(1.5-h/L[i])/.9))*(S.dome-k))*D,0
                if end[a] or end[j]: tl=min(L[a] if end[a] else L[j],t*1.5); z,r,_=(S.capT if top else S.capB); z*=tl*max(.45,1-S.blunt*max(0,B_[0]/tl-S.sag[0 if top else 1])) if B_ else tl; r*=tl
                else: z,r=(S.elbT if top else S.elbB); m=tg[j] or 1; r=r/z+(S.rnd-r/z)*min(1,max(0,(m-1)/.7)); z*=t*m; o=j if i!=j else j-1; z=min(z,S.ob*L[o]*(A[o] if o==j else 1-A[o])) if tg[j] and bend[j]<.97 else z; r*=z      # 로마자의 둥근 어깨는 배율로. 둔각은 짧은 변에 맞춘다
            else: z,r=S.mo; m=.5+.5*(K[j] if cv[i if sg>0 else (i+1)%n] and L[i]<t*S.near else 1 if tg[j] is None else tg[j]); z*=t*m; r*=t*m      # 어귀는 짧은 변 쪽만 줄인다
            e=D-z
            if e>t*.12:
                g=S.sag[0] if N[i][1]>.5 else S.sag[1] if N[i][1]<-.5 else S.sag[2]; b=min(e*e/2/B_[1],B_[0]) if B_ else min(e*e/2/S.RB,g*t); b=b*(S.hip+(B_[2]-S.hip)*max(0,min(1,(L[j if i!=j else j-1]/t-1.2)/.6)) if B_ and not(end[a] or end[j]) else 1) if cv[j] else min(b,max(0,-(U[j][0]*N[i][0]+U[j][1]*N[i][1]))*S.cr*t*K[j]*(e/D)**2*.65); return add(add(M[i],dd,e),N[i],-b),unit(add(dd,N[i],-2*b/e)),r,e
            return M[i],dd,min(r,(.5*bend[j] if cv[j] else .5)*D),0
        P.moveTo(M[-1])
        for j in range(n):
            i=j-1; s,ts,r1,e1=half(i,j,1); e,te,r2,e2=half(j,j,-1)
            if e1: P.curveTo(add(M[i],d[i],e1/3),add(s,ts,-e1/3),s)
            if pn[j]:       # 허리: 곧은 옆을 양쪽 배가 만나는 주름으로 조인다. 꼬리표 -10.36이면 깊이가 굵기의 .36
                T=add(q[j],unit(add(N[i],N[j])),(tg[j]+10)*t); X1=meet(s,ts,T,rot(d[i],S.wa)); X2=meet(e,te,T,rot(d[j],-S.wa)); P.curveTo(lerp(s,X1,.6),lerp(T,X1,.5),T); P.curveTo(lerp(T,X2,.5),lerp(e,X2,.6),e)
            elif cv[j]:
                X=meet(s,ts,e,te)
                if tg[j] not in(None,1) and bend[j]>1.03: a=math.acos(max(-1,min(1,-ts[0]*te[0]-ts[1]*te[1]))); k=(1-4/3*math.tan(a/4)/math.tan(a/2))*(.64+.36*min(1,max(0,(tg[j]-1)/.7))); r1,r2=k*math.dist(X,s),k*math.dist(X,e)      # 뾰족한 어깨: 실제로 꺾이는 각에 맞춘 원호
                elif tg[j]==1:      # 배가 깊어 끝면이 줄었으면 손잡이도 그만큼 줄이고, 뾰족하게 만나는 모서리는 더 굴린다
                    p_,q_=math.dist(X,s),math.dist(X,e); ca=ts[0]*te[0]+ts[1]*te[1]; m=.2+.7*ca if ca>.04 else 0; r1,r2=(min(max(r,m*p),max(.43,m)*p) for r,p in((r1,p_),(r2,q_)))
                P.curveTo(add(X,ts,-r1),add(X,te,-r2),e)
            else:
                k_=K[j]; u,T=U[j],T_[j]; w=1 if cr[j] else min(1,max(0,(k_-.15)/.5))
                def dive(s,ts,r):
                    """변에서 주름 끝 T까지의 손잡이 둘. 끝의 방향은 현보다 더 꺾이되 주름 방향을 넘지 않는다"""
                    if cr[j]: X=meet(s,ts,T,u); return lerp(s,X,.6),lerp(T,X,.55)      # 가랑이
                    D=math.dist(s,T); ch=unit(sub(T,s)); ang=lambda a:math.atan2(cross(ts,a),ts[0]*a[0]+ts[1]*a[1]); al,be=ang(ch),ang(u); g=1 if al>0 else -1; al*=g; be*=g
                    ga=max(w*be,min(be,al*1.7)) if be>al else al
                    if ga-al<.03 or al<.004: return add(s,ts,D*.33) if al<.12 else lerp(s,T,.33),lerp(s,T,.67)
                    v=rot(ts,math.degrees(ga*g)); X=meet(s,ts,T,v); return add(X,ts,-min(r,.42*math.dist(X,s))),lerp(T,X,S.hk)
                a,b=dive(s,ts,r1); P.curveTo(a,b,T); a,b=dive(e,te,r2); P.curveTo(b,a,e)
            if e2: P.curveTo(add(e,te,-e2/3),add(M[j],d[j],-e2/3),M[j])
        P.closePath()
    return out
def fit(p,b):
    """모양을 네모 b에 꼭 맞춘다"""
    a=p.bounds; k=(b[2]-b[0])/(a[2]-a[0]); m=(b[3]-b[1])/(a[3]-a[1]); return p.transform(k,0,0,m,b[0]-a[0]*k,b[1]-a[1]*m)
def box4(x0,y0,x1,y1,c=1): return [(x0,y0,c),(x1,y0,c),(x1,y1,c),(x0,y1,c)]
def hole(x0,y0,x1,y1): return [(x0,y0),(x0,y1),(x1,y1),(x1,y0)]
# ───── 층. 겹쳐 쌓은 획은 눌린 풍선 더미다: 바깥(맨 위 o, 맨 아래 u)과 보(b)는 배를 내밀고, 사이에 낀 획(i)은 눌려 얇다. 동그라미는 m, 꼭지는 e
ROW={'ㄱ':(1,),'ㄴ':(1,),'ㄷ':(1,1),'ㄹ':(1,1,1),'ㅁ':(1,1),'ㅂ':(.75,1),'ㅅ':(1.3,),'ㅇ':(1,1),'ㅈ':(1,1.15),'ㅊ':(.53,.8,1.08),'ㅋ':(1,1),'ㅌ':(1,1,1),'ㅍ':(1,1),'ㅎ':(.53,.76,.93,.93)}      # 획마다의 굵기 몫, 위에서 아래로
UP={'ㄱ':'o','ㄴ':'o','ㄷ':'oi','ㄹ':'oii','ㅁ':'oi','ㅂ':'ii','ㅅ':'m','ㅇ':'mm','ㅈ':'oi','ㅊ':'ehi','ㅋ':'oi','ㅌ':'oii','ㅍ':'oi','ㅎ':'ehmm'}
DN={'ㄱ':'u','ㄴ':'u','ㄷ':'iu','ㄹ':'iiu','ㅁ':'iu','ㅂ':'iu','ㅅ':'m','ㅇ':'mm','ㅈ':'im','ㅊ':'ehm','ㅋ':'iu','ㅌ':'iiu','ㅍ':'iu','ㅎ':'ehmm'}
FAT=dict(o=.44,u=.44,b=.39,m=.02,i=-.16,e=.95,h=.2)                               # 가장 빽빽할 때 굵기에 더할 몫
BEL=dict(o=(.26,.17),u=(.2,.13),b=(.24,.19),m=(.1,.07),i=(.07,.06),e=(.13,.065),h=(.1,.1))      # 그때 배가 부푸는 몫(윗면, 아랫면)
HO={'ㄱ':2.2,'ㄴ':2.3,'ㄷ':1.6,'ㄹ':2.1,'ㅁ':1.35,'ㅂ':3.1,'ㅅ':2.5,'ㅇ':1.5,'ㅈ':1.35,'ㅊ':1.3,'ㅋ':2.2,'ㅌ':2.1,'ㅍ':1.35,'ㅎ':1.6}      # 속공간의 몫(가장 빽빽할 때 지킬 것)
HF={**HO,'ㄴ':1.5,'ㅋ':2.4,'ㅅ':3.4}; LEG={'ㄱ':.62,'ㄴ':.8}      # 받침. ㄱ과 ㄴ의 토막은 획으로 보일 만큼 높게(가로획 굵기에 대한 몫)
HW={'ㄱ':.7,'ㄴ':.7,'ㄷ':1,'ㄹ':1.3,'ㅁ':1.8,'ㅂ':2,'ㅅ':1,'ㅇ':1.05,'ㅈ':1,'ㅊ':1,'ㅋ':1,'ㅌ':1.05,'ㅍ':1.4,'ㅎ':1.05}
VD={'ㄲ':(2,2.2),'ㄸ':(2,2.1),'ㅃ':(3.4,1.9),'ㅆ':(3,1),'ㅉ':(3,1.1)}      # 된소리: 세로획 수와 흰 자리. 둘은 맞붙어 주름으로만 갈린다
def hw(j): return VD[j][1] if j in VD else sum(HW[c] for c in DBL.get(j,j))*(.9 if j in DBL else 1)
INW={'ㄴ':16,'ㄷ':11,'ㅌ':0,'ㅅ':3.5,'ㅈ':4.5,'ㅊ':4.5}      # ㅓ 곁줄기가 첫닿자 품으로 들어가는 깊이
class Th(float):
    """가로획 굵기. x: 빽빽한 정도(0 성김, 1 빽빽함), p: 첫닿자(l)인지 받침(t)인지"""
    def __new__(c,v,x=0.,p=''): o=float.__new__(c,v); o.x=x; o.p=p; return o
    def at(s,p): return Th(s,s.x,p)
class Puff(Han):
    X0,Y0,W,H=28,-102,894,908; ADV=950
    tv,th=270,222; gr,grx=.28,.43; slit=28; GAP=.03; fill=.9; vh=1.4; arm=.17; cho=.94; share=True; tone=.8,.87,1.13; thin=.64
    UL,UT=.25,.14; kk=.9; rise=.5; hgap=1; THCAP=1; FLEX=.65
    HS={'ㅅ':3.8,'ㅆ':4.2}; HL=3.1; TIGHT,FLEX1=0.9,0.85; stand=full=low=False      # ㅗㅛㅜㅠㅡ와 받침 사이에 눌린 첫소리 ㅅ ㅆ의 속(글슬, 굴술, 끌쓸이 갈리게. 받침이 없으면 이미 넉넉하고, 더 키우면 소와 슈가 가까워진다); 가장 빽빽한 글자(TIGHT 위)의 받침 ㄹ의 속; 그 글자들에서 획 사이를 줄이는 한도
    THM=224; BM=218            # 가로획과 ㅡ의 윗한도
    XA,XB=186,108              # 가로획이 이 굵기부터 이 굵기까지 얇아지는 동안 바깥과 안쪽의 몫이 갈린다
    even=1.2
    nk=.9                      # 곁줄기와 짧은 기둥의 목
    lay=staticmethod(lambda v:(lambda vs:((vs[0] if vs[0] in 'ㅗㅛㅜㅠㅡ' else ''),(vs[-1] if vs[-1] not in 'ㅗㅛㅜㅠㅡ' else '')))(CV.get(v,v)))
    vi=staticmethod(lambda j:VD[j][0] if j in VD else VI_(j))
    def pil(s,vv,l,x,t=''):
        """기둥 굵기의 몫. 온 키의 기둥이 혼자 짙지 않게, 둘이면 닿자에 폭을 내주게"""
        k=(.91 if t else .98) if vv=='ㅣ' else .69 if vv in 'ㅐㅒㅔㅖ' else .95; return k*(.93 if l in 'ㄹㅌ' and vv in 'ㅏㅑ' and not t else 1)*(.95 if l in DBL else .96 if last(l) in 'ㅅㅈㅊ' and vv!='ㅣ' else 1)
    # ───── 층과 너비
    def ex(s,th): return max(0,min(1,(s.XA-th)/(s.XA-s.XB)))
    def rows(s,j,th): return [float(th)*w*(1+th.x*FAT[r]) for w,r in zip(ROW[j],(DN if th.p=='t' else UP)[j])]
    def nk_(s,j,th): return max(sum(s.rows(c,th)) for c in DBL.get(j,j))
    def bt(s,th): return min(s.BM,th*(1+th.x*FAT['b']))
    def room(s,j,th):
        """속공간의 몫"""
        if th.p=='t': return 1.9-.65*th.x if last(j)=='ㅁ' else s.HL if s.full and j in 'ㄹㅌ' else (2.5 if j=='ㅆ' else 2.8) if s.low and j in 'ㅅㅆㄳ' else mx(HF,j)      # low: 것 갓 갔 났은 첫소리가 한 층뿐이라 ㅅ과 ㅆ이 절반을 넘게 자라 ㄱ을 누른다
        return s.HS[j] if s.stand and j in s.HS else mx(HO,j)
    def wh(s,j,th): return max(s.room(j,th)*s.gr*(1-.3*th.x),LEG.get(last(j),0)*(1-.22*th.x) if th.p=='t' and j not in DBL else 0)*th+(s.slit*s.hgap if last(j)=='ㅎ' else 0)
    def bel(s,th,*E):
        """층마다 배를 얼마나 내밀지. E: (아래 y, 위 y, 자리)"""
        x=th.x; h=1.15-.65*x; return tuple(q for a,b,r in E for q in((b,1,(b-a)*(.13+x*(BEL[r][0]-.13)),1500-600*x,h),(a,0,(b-a)*(.065+x*(BEL[r][1]-.065)),1500-600*x,h)))
    def bl(s,j,th,*E): return s.bel(th,*[(a,b,r) for (a,b),r in zip(E,(DN if th.p=='t' else UP)[j])])
    def plan(s,l,v,t,f=1):
        H=s.H; sl=s.slit; hv,vv=s.lay(v); under=hv=='ㅜ' and vv in('ㅓ','ㅔ')
        s.stand=bool(hv and t) and not vv; s.low=not hv and last(l) in 'ㄱㄴ'
        ty=('RT' if t else 'R') if not hv else ('BT' if t else 'U' if hv in 'ㅜㅠ' else 'B') if not vv else ('MT' if t else 'MU' if hv=='ㅜ' else 'M')
        post={'ㅗ':.68 if t else .6,'ㅛ':.6,'ㅜ':.6,'ㅠ':.6}.get(hv,0) if not under else 0
        if hv in('ㅗ','ㅛ') and l in 'ㄱㅋㅅㅈㅊ' and not vv: post=.55 if t and hv=='ㅗ' else .2
        nsl=(1 if hv else 0)+(1 if t else 0)+(1 if hv and hv in 'ㅜㅠ' and t else 0)+(.7 if under else 0); cap=min(s.th*f*s.THCAP,s.THM)
        def tot(q): e=Th(q,s.ex(q),'l'); g=e.at('t'); return s.nk_(l,e)+s.wh(l,e)+(s.nk_(t,g)+s.wh(t,g) if t else 0)+(s.bt(e) if hv else 0)+(.86*q if under else 0)+post*q+nsl*sl
        if tot(cap)<=H: th=cap
        else:
            a,b=20,cap
            for _ in range(24):
                m=(a+b)/2
                if tot(m)>H: b=m
                else: a=m
            th=a*min(1,f)**.9      # 짙은 글자는 가로획도 덜어 속공간으로 돌린다
        th=Th(th,s.ex(th),'l'); mt,mb=s.margins(l,ty,100*th/H); mt*=H/100; mb*=H/100; A=H-mt-mb; need=lambda c:s._stack(l,hv,t,ty,th,c,under,last(l) in 'ㄱㅋㅅㅈㅊ')
        for _ in range(50):
            if need(0)['sum']<=A: break
            q=th*.98; th=Th(q,s.ex(q),'l'); A=H-mt-mb
        lo,hi=0,H
        for _ in range(30):
            c=(lo+hi)/2
            if need(c)['sum']>A: hi=c
            else: lo=c
        q=need(lo); y=s.Y0+H-mt; o=dict(l=l,v=v,t=t,hv=hv,vv=vv,ty=ty,th=th,under=under,open=last(l) in 'ㄱㅋㅅㅈㅊ' and l!='ㄲ',c=lo)
        o['c1']=y; y-=q['l']; o['c0']=y
        if hv:
            y-=q['stub'] if hv in 'ㅗㅛ' else q['g']; o['b1']=y; y-=s.bt(th); o['b0']=y
            if hv in 'ㅜㅠ': y-=q['stub']; o['u0']=y
        if t: y-=q['g2']; o['f1']=y; o['f0']=y-q['t']
        if t in ('ㄹ','ㅌ') and not s.full and th.x>s.TIGHT:
            s.full=True
            try: return s.plan(l,v,t,f)
            finally: s.full=False
        s._cols(o,f); return o
    def syl(s,l,v,t,f=1):
        """가장 빽빽한 글자에서만 획 사이를 덜 줄인다. 틈이 닫히고 획만 남지 않게"""
        k=s.slit; s.slit=k*.7
        try: x=s.plan(l,v,t,f)['th'].x
        finally: s.slit=k
        s.FLEX=s.FLEX1 if x>s.TIGHT else type(s).FLEX
        try: return super().syl(l,v,t,f)
        finally: del s.FLEX
    def _stack(s,l,hv,t,ty,th,c,under,open_l):
        """흰 공간 단위가 c일 때 각 층의 높이. 조각과 조각 사이는 늘 slit, 짧은 기둥은 그 밖에 따로 키를 갖는다"""
        sl=s.slit; H=s.H; m=min; g=th.at('t'); wh=lambda T,j,k,e:max(mx(T,j)*c*k+(sl*s.hgap if last(j)=='ㅎ' else 0),s.wh(j,e))
        kI={'RT':1.24,'MT':1.06}.get(ty,1.04 if t else 1); r={'l':s.nk_(l,th)+wh(WI,l,kI,th),'t':0,'stub':0,'g':0,'g2':0}; G=last(l) in 'ㄱㅋ'
        if t: r['t']=s.nk_(t,g)+wh(WF,t,1,g); r['g2']=sl+m(.12*c,.02*H)
        if hv and hv in 'ㅗㅛ':
            if l in('ㄱ','ㅋ') and ty[0]=='B': r['stub']=sl+(.45 if t and hv=='ㅗ' else .3 if l=='ㅋ' else .13)*th+(m(.08*c,.02*H) if t else m(.16*c,.06*H))
            elif l in 'ㅅㅈㅊ' and hv=='ㅗ' and ty[0]=='B': r['stub']=sl+(max(.55*th,m(.3*c,.09*H)) if t else m(.36*c,.13*H))      # 받침이 있어도 ㅗ의 기둥이 다리 사이로 또렷이 서야 족과 즉, 솔과 슬이 갈린다
            else: r['stub']=sl+(max((.68 if hv=='ㅗ' else .58)*th,m(.34*c,.1*H)) if t else max(.66*th,m(.4*c,.17*H)))
        elif hv and hv in 'ㅜㅠ':
            r['g']=sl+(m(.05*c,.01*H) if G else m(.2*c,.04*H))
            if under: r['stub']=th*.86+sl*.7+(max(.34*th,m(.5*c,.1*H)) if not t else m(.4*c,.05*H))
            else: r['stub']=max(.58*th,m(.36*c,s.UT*H)) if t else max(.8*th,m(.78*c,s.UL*H))
        elif hv: r['g']=sl+(m(.05*c,.01*H) if G else m(.36*c,.11*H))      # 그: ㄱ의 다리를 ㅡ 가까이까지 내린다
        r['sum']=r['l']+r['t']+r['stub']+r['g']+r['g2']+(s.bt(th) if hv else 0); return r
    def _cols(s,o,f):
        W=s.W; l,t,vv,hv,th,ty=o['l'],o['t'],o['vv'],o['hv'],o['th'],o['ty']; X0=s.X0; u=W/100; j=last(l); sl=s.slit; cap=min(s.tv*f,th*s.vh); o['cap']=cap; o['into']=0; o['win']=None
        if vv:
            two=vv in 'ㅐㅒㅔㅖ'; right=vv in 'ㅏㅑ'; inn=vv in 'ㅓㅕㅔㅖ'; narm=2 if vv in 'ㅕㅖㅑㅒ' else 1; win=s.window(o) if inn and not hv else None; g=min(sl,s.near) if two else sl; o['g']=g
            for k in range(60):
                sc=1-k*.012; tv=max(min(cap,s.tv*f),s.tv*f*(.8-.2*th.x))*sc*(s.pil(vv,l,th.x,t)*(1+.12*th.x if two else 1)); arm=max(s.arm*W,tv*.66) if right else max(s.arm*W*.9,tv*.58) if inn else 0
                s2=W*(1 if right else .995)-tv-(arm if right else 0); s1=s2-s.span(vv,tv,W)-tv if two else s2; into=0
                if inn and not hv and win and win[1]-win[0]>=th*.7*narm+(2.2*sl if narm==2 else 0): into=INW.get(j,0)*u*(.8 if two or narm==2 else 1)
                if into and j in 'ㅅㅈㅊ':
                    if l in DBL: into=0
                    else:
                        x1=s1-arm-g+into; q=s.legs(0,o['c0'],x1,o['c1']-(0 if j=='ㅅ' else th),min(cap,tv*s.cho,x1/2.4),bar=j!='ㅅ'); y1=s.Y0+s.H; O=dict(o,vv=vv,into=into,win=win); yb=min(s.armpos(O,(0,o['c0'],x1,o['c1']),o['f1']+sl if t else s.Y0,y1))-O['ha']/2
                        X=q[6][0]+(q[5][0]-q[6][0])*(q[6][1]-max(yb,q[5][1]))/(q[6][1]-q[5][1]); into=max(0,min(into,x1-X-.25*sl))
                if two and l in DBL: into=0
                if into and j in 'ㄴㄷㅌ': w=s1-arm-g+into-1.2*u; w=(w-sl)/2 if l in DBL else w; into=max(0,min(into,w-min(cap,tv*s.cho,w/2)-.1*sl))
                lim=s1-(arm if inn and not o['under'] else 0)-g+into; left=(1.2*u if j in 'ㅁㅂㄷㄹㅌㄴ' else 0); w=lim-left; tc=min(cap,tv*s.cho/(1 if not two else .9),w/(s.vi(l)+hw(l)*s.grx*1.35))
                if tc>=s.thin*tv: break
            o.update(tv=tv,s1=X0+s1,s2=X0+s2,arm=arm,two=two,xe=X0+W,into=into,win=win if into else None,cx0=X0+left,cx1=X0+lim,tc=tc,hx0=X0,hx1=X0+s1-g)
        else:
            i={'ㅅ':1,'ㅈ':1.4,'ㅊ':1.6,'ㅎ':1.6,'ㅍ':1.6,'ㅆ':.8,'ㅉ':.8}.get(l,2.8 if l not in DBL else 2)*u; w=W-2*i; o.update(tv=cap,cx0=X0+i,cx1=X0+W-i,tc=min(cap*s.cho,w/(s.vi(l)+hw(l)*s.grx)),hx0=X0,hx1=X0+W,xe=X0+W)
        if t:
            i={'ㅅ':1.6,'ㅈ':1.8,'ㅊ':2,'ㅎ':2.2,'ㅆ':1}.get(t,3 if t not in DBL else 2.2)*u; x0=X0+i; x1=X0+W-i
            if vv in('ㅏ','ㅑ'): x1=min(x1,o['s2']+o['tv']+o['arm']*.42)
            elif vv: x1=X0+W-1.2*u
            w=x1-x0; o.update(fx0=x0,fx1=x1,tf=min(cap*s.cho,o['tv'] if not(vv and o['two']) else 1e9,w/(s.vi(t)+hw(t)*s.grx)))
    near=20                    # 두 기둥 홀자와 첫닿자 사이
    def draw(s,o):
        th=o['th']; l,t=o['l'],o['t']; C=(o['cx0'],o['c0'],o['cx1'],o['c1']); out=list(s.jamo(l,C,o['tc'],th,o['ty']))
        if o['hv']: out+=s.beam(o,C)
        if o['vv']: out+=s.stem(o,C)
        if t: out+=s.jamo(t,(o['fx0'],o['f0'],o['fx1'],o['f1']),o['tf'],th.at('t'),'T')
        return s.union(out)
    def jamo(s,j,b,tv,th,pos): return super().jamo(j,b,tv,th if isinstance(th,Th) else Th(th),pos)
    def air(s,Q,tv,th,**kw): return [puff(Q,min(tv,th),**kw)]
    def pill(s,x0,y0,x1,y1,**kw): return puff([box4(x0,y0,x1,y1)],min(x1-x0,y1-y0),**kw)
    # ───── 홀자
    def span(s,vv,tv,W): return min(s.slit,14) if vv in 'ㅔㅖ' else max(tv*.4,s.slit*1.6)
    def beam(s,o,C):
        """보와 짧은 기둥. 첫닿자나 받침과는 늘 같은 틈을 둔다"""
        hv,vv,th=o['hv'],o['vv'],o['th']; x0,x1,b0,b1=o['hx0'],o['hx1'],o['b0'],o['b1']; B=s.bel(th,(b0,b1,'b' if o['t'] else 'u'))
        if hv=='ㅡ': return s.air([box4(x0,b0,x1,b1)],1e9,b1-b0,bel=B)
        q=sorted((p.bounds for p in super().beam(o,C)[1:]),key=lambda b:b[0]); nk=s.nk
        if hv=='ㅛ' and o['l'] in 'ㄱㅋ': e=s.inner(o,C); w=min(q[0][2]-q[0][0],(e-x0)*.29); q=[(c-w/2,b[1],c+w/2,b[3]) for c,b in zip((x0+(e-x0)*.345,x0+(e-x0)*.83),q)]
        elif len(q)>1: w=(q[0][2]-q[0][0])*(1.04 if o['t'] else .9); c=(q[0][0]+q[1][2])/2; d=((q[1][0]+q[1][2]-q[0][0]-q[0][2])/4)*1.12; q=[(c+k*d-w/2,b[1],c+k*d+w/2,b[3]) for k,b in zip((-1,1),q)]      # 두 기둥이 한 덩어리로 보이지 않게 벌린다
        if vv and hv=='ㅗ': w=min(q[0][2]-q[0][0],(x1-x0)*.38); c=(x0+x1)/2; q=[(c-w/2,q[0][1],c+w/2,q[0][3])]
        if o['under']: e=o['s1']-o['arm']-s.slit; w=min(q[0][2]-q[0][0],(e-x0)*.66); c=x0+(e-x0)*.52; q=[(c-w/2,q[0][1],c+w/2,q[0][3])]
        n=lambda i:.12 if len(q)>1 and i else nk      # 두 기둥 사이는 이가 돋지 않게 평평히
        if hv in 'ㅗㅛ':
            Q=[(x0,b0,1),(x1,b0,1),(x1,b1,1)]
            for i,b in enumerate(q[::-1]): r=(b[2]-b[0])*.05; Q+=[(b[2]+r,b1,n(i==1)),(b[2]-r*.3,b[3],1),(b[0]+r*.3,b[3],1),(b[0]-r,b1,n(i==0))]      # 밑동을 넓혀 목이 졸린 구슬이 되지 않게
            Q.append((x0,b1,1))
        else:
            Q=[(x1,b1,1),(x0,b1,1),(x0,b0,1)]
            for i,b in enumerate(q): Q+=[(b[0],b0,n(i==1)),(b[0],b[1],1),(b[2],b[1],1),(b[2],b0,n(i==0))]
            Q.append((x1,b0,1))
        return s.air([Q],1e9,min(th,b1-b0),into=2,bel=B)
    def reach(s,o,C,x,tv):
        """ㅗ 기둥이 올라갈 높이. ㄱㅋ은 품 안으로, ㅅㅈㅊ은 가랑이로, 나머지는 밑에서 slit만큼 떨어져 멈춘다"""
        l,th,sl,b1=o['l'],o['th'],s.slit,o['b1']; h=C[3]-C[1]
        if o['vv'] or l not in 'ㄱㅋㅅㅈㅊ' or l in 'ㅅㅈㅊ' and o['hv']=='ㅛ': return C[1]-sl
        if l in 'ㄱㅋ': R=s.rows(l,th); c=C[3]-R[0] if l=='ㄱ' else C[3]-sum(R)-(h-sum(R))*.4; return min(c-sl,b1+max((c-b1)*(s.rise+.1*bool(o['t'])),th*.55))
        return max(b1+th*.5,C[1]+min(h*.1,th*.3))
    def drop(s,o,x,tv): return super().drop(o,x,tv) if o['under'] else o['f1']+s.slit
    def window(s,o):
        w=super().window(o); return (w[0],w[1]-o['th']*.32) if w and last(o['l']) in 'ㄴㅅ' else w      # 곁줄기 위로 기둥 머리가 남게
    def armpos(s,o,C,y0,y1):
        """곁줄기의 자리와 굵기(o['ha']). 기둥이 짧거나 품이 좁으면 곁줄기도 가늘게 하여 위아래로 기둥이 남게 한다"""
        vv,th,sl=o['vv'],o['th'],s.slit; h=y1-y0; one=vv in 'ㅏㅐㅓㅔ'; ha=min(th*(.84+.2*th.x),h*(.42 if one else .26)); m=(y0+y1)/2; q=(C[1]+C[3])/2
        if o['under']: o['ha']=ha; return [o['b0']-sl-ha/2]
        lo,hi=o['win'] if o['into'] else (y0+ha*.36,y1-ha*.36)
        if not one: ha=min(ha,(hi-lo-2.2*sl)/2)
        if o['hv']: m=q if not o['t'] else q*.55+m*.45
        elif vv in 'ㅓㅕㅔㅖ': m=m*.45+q*.55
        d=0 if one else min(ha/2+max(h*.095,sl*.8),(hi-lo-ha)/2); m=min(max(m,lo+d+ha/2),hi-d-ha/2); o['ha']=ha; return [m] if one else [m+d,m-d]
    def stem(s,o,C):
        vv,tv,th=o['vv'],o['tv'],o['th']; t=o['t']; s1,s2,arm=o['s1'],o['s2'],o['arm']; y0=s.Y0; y1=s.Y0+s.H
        if t: y0=o['f1']+s.slit
        if vv=='ㅣ': return [s.pill(s2,y0,s2+tv,y1,**(dict(capT=(.95,.32,.44),capB=(.88,.28,.36)) if t else {}))]      # 받침이 있어 짧아도 위아래를 모아 방추로
        ys=sorted(s.armpos(o,C,y0,y1)); ha=o['ha']; k=s.nk*(.8 if vv in 'ㅏㅓㅔ' else 1); r=ha*.1*(len(ys)<2); T=min(tv,th*1.15)      # r: 곁줄기 밑동을 넓혀 엄지처럼
        if vv in 'ㅏㅑ':
            x=s2+tv; e=o['xe']; Q=[(s2,y0,1),(x,y0,1)]
            for y in ys: Q+=[(x,y-ha/2-r,k),(e,y-ha/2+r*.3,1),(e,y+ha/2-r*.3,1),(x,y+ha/2+r)+((.36,2,1) if len(ys)<2 else (k,))]
            return s.air([Q+[(x,y1,1),(s2,y1,1)]],T,T,push=.22,even=s.even)
        if vv in 'ㅐㅒ':
            k*=.5; a,b=s1+tv,s2; Q=[(s1,y0,1),(a,y0,1),(a,ys[0]-ha/2,k),(b,ys[0]-ha/2,k),(b,y0,1),(b+tv,y0,1),(b+tv,y1,1),(b,y1,1),(b,ys[-1]+ha/2,k),(a,ys[-1]+ha/2,k),(a,y1,1),(s1,y1,1)]
            return s.air([Q]+([hole(a,ys[0]+ha/2,b,ys[1]-ha/2)] if len(ys)>1 else []),T,T)
        e=s1-arm
        if o['under'] and ys[0]-ha/2-y0<th*.45: return s.air([[(e,y0,1),(s1+tv,y0),(s1+tv,y1,1),(s1,y1,1),(s1,y0+ha,.8),(e,y0+ha,1)]],T,T)+([s.pill(s2,y0,s2+tv,y1)] if o['two'] else [])
        Q=[(s1+tv,y0,1),(s1+tv,y1,1),(s1,y1,1)]
        for y in ys[::-1]: Q+=[(s1,y+ha/2+r)+((.36,2,1) if len(ys)<2 else (k,)),(e,y+ha/2-r*.3,1),(e,y-ha/2+r*.3,1),(s1,y-ha/2-r,k)]
        r=s.air([Q+[(s1,y0,1)]],T,T,push=.22,even=s.even); return r+[s.pill(s2,y0,s2+tv,y1)] if o['two'] else r
    # ───── 닿자
    def jg(s,b,tv,th,pos):
        x0,y0,x1,y1=b; a,=s.rows('ㄱ',th); w,h=x1-x0,y1-y0; dx=min({'R':.17,'RT':.13}.get(pos,0)*w,(h-a)*.35); s.leg=lambda y:x1-tv*.5-dx*(y1-y)/h
        return s.air([[(x0,y1,1),(x0,y1-a,1),(x1-tv-dx*a/h,y1-a),(x1-tv-dx,y0,1),(x1-dx,y0,1),(x1,y1)]],tv,a,bel=s.bl('ㄱ',th,(y1-a,y1)))
    def gg(s,b,tv,th,pos):
        """ㄲ. 뒤 ㄱ의 팔이 앞 ㄱ의 등에 맞붙는다"""
        x0,y0,x1,y1=b; A,=s.rows('ㄱ',th); w,h=x1-x0,y1-y0; tv=min(tv,w*.275); g=(w-2*tv)/2; dx=min({'R':.09,'RT':.07}.get(pos,0)*w,(h-A)*.3,g*.45); m=x0+g+tv; z=dx*A/h; s.leg=lambda y:x1-tv*.5-dx*(y1-y)/h
        return s.air([[(x0,y1,1),(x0,y1-A,1),(m-tv-z,y1-A),(m-tv-dx,y0,1),(m-dx,y0,1),(m-z,y1-A,.2 if g<tv*1.1 else .5),(x1-tv-z,y1-A),(x1-tv-dx,y0,1),(x1-dx,y0,1),(x1,y1),(m,y1,-10.36)]],tv,A,bel=s.bl('ㄱ',th,(y1-A,y1)))
    def jk(s,b,tv,th,pos):
        x0,y0,x1,y1=b; A,B=s.rows('ㅋ',th); w,h=x1-x0,y1-y0; dx=min({'R':.15,'RT':.11}.get(pos,0)*w,(h-A)*.35); s.leg=lambda y:x1-tv*.5-dx*(y1-y)/h; X=lambda y:x1-tv-dx*(y1-y)/h; g=(h-A-B)*.4; a=y1-A-g; c=a-B
        return s.air([[(x0,y1,1),(x0,y1-A,1),(X(y1-A),y1-A),(X(a),a),(x0,a,1),(x0,c,1),(X(c),c),(x1-tv-dx,y0,1),(x1-dx,y0,1),(x1,y1)]],tv,(A+B)/2,bel=s.bl('ㅋ',th,(y1-A,y1),(c,a)))
    def jn(s,b,tv,th,pos):
        x0,y0,x1,y1=b; a,=s.rows('ㄴ',th); h=y1-y0-a; lo=th.p=='t' or h<a*1.1 and x1-x0>h*2; tv=min(tv,max(150,h*1.45),(x1-x0)*.5) if lo else min(tv,(x1-x0)*.57) if x1-x0<h else tv; q=(x1-x0-tv)/a/1.15; m=(.58*min(1,q),2,1) if lo or q<1 else (min(1,h/th/1.3),)      # 토막이 짧아도 주름은 다른 글자만큼 파인다(아래로)
        return s.air([[(x0,y1,1),(x0,y0),(x1,y0,1),(x1,y0+a,1),(x0+tv,y0+a)+m,(x0+tv,y1,1)]],tv,a,bel=s.bl('ㄴ',th,(y0,y0+a)))
    jaw=.2                                     # 팔이 길수록 팔 안쪽 면을 기울여 입을 벌리는 몫(획 굵기에 대한). 귀를 크게 굴려 벌리면 끝이 부리가 된다
    def jd(s,b,tv,th,pos):
        x0,y0,x1,y1=b; A,B=s.rows('ㄷ',th); i=x0+tv; f=s.jaw*max(0,min(1,((x1-i)/B-1.2)/2)); a,c=A*f,B*f
        return s.air([[(x0,y1),(x0,y0),(x1,y0,1),(x1,y0+B-c,1),(i,y0+B),(i,y1-A),(x1,y1-A+a,1),(x1,y1,1)]],tv,(A+B)/2,bt=max(.6,(a+c)/2),bel=s.bl('ㄷ',th,(y1-A+a/2,y1),(y0,y0+B-c/2)))
    def dd(s,b,tv,th,pos):
        """ㄸ. 뒤 ㄷ의 등이 앞 ㄷ의 팔 끝에 맞붙는다"""
        x0,y0,x1,y1=b; A,B=s.rows('ㄷ',th); w=x1-x0; tv=min(tv,w*.262); g=(w-2*tv)*.33; m=x0+tv+g; i=m+tv
        return s.air([[(x0,y1),(x0,y0),(m,y0,-10.5),(x1,y0,1),(x1,y0+B,1),(i,y0+B),(i,y1-A),(x1,y1-A,1),(x1,y1,1),(m,y1,-10.5)],hole(x0+tv,y0+B,m,y1-A)],tv,(A+B)/2,bel=s.bl('ㄷ',th,(y1-A,y1),(y0,y0+B)))
    def jt(s,b,tv,th,pos):
        x0,y0,x1,y1=b; A,B,C=s.rows('ㅌ',th); m=y0+C+(y1-y0-A-C)/2; a,c=m+B/2,m-B/2; i=x0+tv
        return s.air([[(x0,y1),(x0,y0),(x1,y0,1),(x1,y0+C,1),(i,y0+C),(i,c),(x1,c,1),(x1,a,1),(i,a),(i,y1-A),(x1,y1-A,1),(x1,y1,1)]],tv,(A+B+C)/3,bel=s.bl('ㅌ',th,(y1-A,y1),(c,a),(y0,y0+C)))
    def jr(s,b,tv,th,pos):
        x0,y0,x1,y1=b; A,B,C=s.rows('ㄹ',th); m=y0+C+(y1-y0-A-C)/2; a,c=m+B/2,m-B/2
        return s.air([[(x0,y1,1),(x0,y1-A,1),(x1-tv,y1-A),(x1-tv,a),(x0,a),(x0,y0),(x1,y0,1),(x1,y0+C,1),(x0+tv,y0+C),(x0+tv,c),(x1,c),(x1,y1)]],tv,(A+B+C)/3,bel=s.bl('ㄹ',th,(y1-A,y1),(c,a),(y0,y0+C)))
    ear=staticmethod(lambda pos:(.78,.19) if pos=='R' else (.6,.07))      # ㅁㅂㅃ의 아래 겉귀. 받침은 덜 굴려야 작은 크기에서 ㅇ과 갈린다
    def jm(s,b,tv,th,pos): x0,y0,x1,y1=b; A,B=s.rows('ㅁ',th); return s.air([[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],hole(x0+tv,y0+B,x1-tv,y1-A)],tv,(A+B)/2,elbT=(.86,.21) if pos=='R' else (.7,.1),elbB=s.ear(pos),bel=s.bl('ㅁ',th,(y1-A,y1),(y0,y0+B)))
    bowl=staticmethod(lambda pos:.42 if pos=='R' else .36)      # ㅂ 속에서 아래 방의 몫. 나머지는 윗골이다. 윗골이 깊어야 작은 크기에서 ㅁ과 갈린다
    def jb(s,b,tv,th,pos):
        x0,y0,x1,y1=b; z,B=s.rows('ㅂ',th); g=y1-y0-B-z; m=y0+B+g*s.bowl(pos); a,d=x0+tv,x1-tv
        return s.air([[(x0,y1,1),(x0,y0),(x1,y0),(x1,y1,1),(d,y1,1),(d,m+z),(a,m+z),(a,y1,1)],hole(a,y0+B,d,m)],tv,min(th,(z+B)/1.8),elbB=s.ear(pos),bel=s.bl('ㅂ',th,(m,m+z),(y0,y0+B)))
    def bb(s,b,tv,th,pos):
        """ㅃ. 가운데 두 기둥이 맞붙어 하나가 되고 위아래에 주름이 남는다. 뽀 뿌 쁘처럼 가로로 넉넉하면 두 ㅂ을 떼어 놓는다(이때 맞닿은 두 귀는 눌려 낮다)"""
        x0,y0,x1,y1=b; z,B=s.rows('ㅂ',th); w=x1-x0; h=y1-y0; c=(x0+x1)/2; g=h-B-z; m=y0+B+g*.4; E=min(th,(z+B)/1.8); V=s.bl('ㅂ',th,(m,m+z),(y0,y0+B))
        if pos[:1] not in ('B','U'):
            t=min(tv,w*.2); u=t*.85; a=1.2 if pos=='R' else None; v=min(u*.9,(y1-m-z)*.6)      # t: 바깥 기둥, u: 가운데 기둥의 반폭, v: 두 귀 사이의 골
            return s.air([[(x0,y1,1),(x0,y0,a),(c,y0,-10.45),(x1,y0,a),(x1,y1,1),(x1-t,y1,1),(x1-t,m+z),(c+u,m+z),(c+u,y1,1),(c+u*.2,y1,1),(c,y1-v,-.3),(c-u*.2,y1,1),(c-u,y1,1),(c-u,m+z),(x0+t,m+z),(x0+t,y1,1)],hole(x0+t,y0+B,c-u,m),hole(c+u,y0+B,x1-t,m)],t,E,elbB=s.ear(pos),bel=V)
        k=s.slit*1.25; t=min(tv,(w-k)*.205); u=t*.92; y=y1-(y1-m-z)*.2; o=[]
        L=[(x0,y1,1),(x0,y0),(c-k/2,y0),(c-k/2,y,1),(c-k/2-u,y,1),(c-k/2-u,m+z),(x0+t,m+z),(x0+t,y1,1)]; I=hole(x0+t,y0+B,c-k/2-u,m); X=lambda q:[(x0+x1-a[0],)+tuple(a[1:]) for a in q][::-1]
        for q,i in((L,I),(X(L),X(I))): o+=s.air([q,i],t,E,elbB=s.ear(pos),bel=V)
        return o
    def ring(s,x0,y0,x1,y1):
        """바깥은 둥글다. 가장 넓은 곳이 가운데보다 낮고 바닥이 조금 판판하다"""
        w,h=x1-x0,y1-y0; c=(x0+x1)/2; m=y0+h*.47; k=.585; j=.64; u=y1-m; v=m-y0
        return shape(('M',(x1,m)),('C',(x1,m+u*k),(c+w/2*k,y1),(c,y1)),('C',(c-w/2*k,y1),(x0,m+u*k),(x0,m)),('C',(x0,m-v*j),(c-w/2*j,y0),(c,y0)),('C',(c+w/2*j,y0),(x1,m-v*j),(x1,m)))
    def almond(s,c,n,A,B,z):
        """속공간. 긴 쪽 끝이 주름처럼 뾰족한 아몬드"""
        a,b=(B,A) if z else (A,B); Z=lambda x,y:(c+y,n+x) if z else (c+x,n+y)
        p=shape(('M',Z(-a,0)),('C',Z(-a*.78,-b*.52),Z(-a*.42,-b),Z(0,-b)),('C',Z(a*.42,-b),Z(a*.78,-b*.52),Z(a,0)),('C',Z(a*.78,b*.52),Z(a*.42,b),Z(0,b)),('C',Z(-a*.42,b),Z(-a*.78,b*.52),Z(-a,0)))
        return p
    def oval(s,b,tv,T,D,up):
        """동그라미. T, D: 위와 아래의 굵기, up: 눈을 세워도 되는지"""
        x0,y0,x1,y1=b; w,h=x1-x0,y1-y0; tv=min(tv,w*.36); k=min(1,h*.72/(T+D)); T*=k; D*=k; A,B=w/2-tv,(h-T-D)/2; e=min(tv,T,D)*.36; o=s.ring(*b)
        z=up and B>A*1.3; A,B=(A,B+e) if z else (A+e,B); s.almond((x0+x1)/2,(y0+D+y1-T)/2+h*.012,A,B,z).draw(o.getPen()); return [orient(o)]
    def jo(s,b,tv,th,pos): return s.oval(b,tv,*s.rows('ㅇ',th),pos in('R','A',''))
    def legs(s,x0,y0,x1,y1,tv,bar=0,th=1e9):
        """마주 기댄 두 베개의 뼈대. 다리 굵기에서 가랑이의 높이를 정하고 발끝은 다리에 직각으로 세운다. bar: 위에 줄기가 있는 ㅈ"""
        c=(x0+x1)/2; w=x1-x0; h=y1-y0; f=min(tv*1.05,w*(.385 if bar else .37)*(1+.05*max(0,min(1,h/w/.8-1.3))),(w-s.slit*1.15)/2,h*(.64 if not bar else .74)); a=min(tv*(.6 if bar else .52),w*(.255 if bar else .292)); ph=math.degrees(math.atan2((w-f)/2,h)); f0=f
        for _ in range(6):
            z=math.sin(math.radians(ph))**2; f=min(f0,f0*(1-z)+th*1.05*z); u=rot((1,0),-ph*.92); g=f*abs(u[1]); e=f*u[0]; v=unit((x0-(c-a),y0+g-y1)); k=(f*(.86 if bar else .94)-abs(v[1])*a)/abs(v[0]); k=max(h*(.16 if bar else .3),min(h*.5,k))
            ph=math.degrees(math.atan2(abs(v[0]),abs(v[1]))+math.atan2(c-x0-e,y1-k-y0))/2
        q=max(0,math.sin(math.radians(ph))**2-.35)/.65; k+=.35*min(tv,th)*.55*q      # 납작할수록 가랑이를 깊이 파서 다리 아랫면도 배가 나오게
        return [(c-a,y1,1),(x0,y0+g,1),(x0+e,y0,1),(c,y1-k,-.3-.55*q),(x1-e,y0,1),(x1,y0+g,1),(c+a,y1,1)]
    TOE=dict(capB=(.95,.2,.4),cm=1.15)      # 발끝은 획의 끝보다 둥글게
    def js(s,b,tv,th,pos): x0,y0,x1,y1=b; a,=s.rows('ㅅ',th); a/=1.3; return [fit(puff([s.legs(x0,y0,x1,y1,tv,th=a)],min(tv,a),**s.TOE),b)]
    def foot(s,f,y0):
        """발끝을 굴리면 발이 조금 뜬다. 뜬 만큼 내려 그려 바닥에 닿게"""
        y=y0
        for _ in range(3):
            r=f(y); d=r[0].bounds[1]-y0
            if abs(d)<1.5: break
            y-=d
        return r
    def jj(s,b,tv,th,pos,q=None):
        x0,y0,x1,y1=b; A,L=q[:2] if q else s.rows('ㅈ',th); w=x1-x0; B=y1-A; i=w*.01; V=q[2] if q else s.bl('ㅈ',th,(B,y1))
        def f(y): q=s.legs(x0,y,x1,B,tv,bar=1,th=L/1.15); return s.air([[(x0+i,y1,1),(x0+i,B,1),(q[0][0],B)]+q[1:6]+[(q[6][0],B),(x1-i,B,1),(x1-i,y1,1)]],tv,(A+L/1.15)/2,bel=V,**s.TOE)
        return s.foot(f,y0)
    def zig(s,x0,y0,x1,y1,tv,L,bar):
        """맞붙은 두 ㅅ의 뼈대. 다리 셋, 가랑이 둘, 사이의 골 하나를 획의 굵기에서 셈한다. 꼭대기 넷, 왼발, 가랑이, 가운데 발, 가랑이, 오른발, 골의 차례로 돌려준다"""
        w=x1-x0; h=y1-y0; c=(x0+x1)/2; f0=f=min(tv*.92,w*.21); p=x0+w*(.27 if bar else .28); o=x0+f*.5
        for _ in range(5):
            A=math.atan2(p-o,h); I=math.atan2(c-p,h); z=math.sin((A+I)/2)**2; f=min(f0,f0*(1-z)+L*z); u=(math.cos(A),math.sin(A)); g=f*u[1]*.9; o=x0+f*u[0]*.5+g*.2
        a,i=f/2/math.cos(A),f/2/math.cos(I); m,n=(p-o)/h,(c-p)/h; e=i*(.98 if bar else 1.02)      # 다리의 가로 반폭, 기울기
        k=min((a+i)/(m+n),h*.72); v=min((c-p-i)/n,h-f*.8)
        return p-a,p+i,[(x0,y0+g,1),(x0+f*u[0],y0,1),(p+a-m*k,y1-k,-.3),(c-e,y0,1),(c+e,y0,1),(x1-(p+a-m*k-x0),y1-k,-.3),(x1-f*u[0],y0,1),(x1,y0+g,1)],y1-v
    def ss(s,j,b,tv,th,pos):
        """ㅆㅉ. 좁은 자리와 받침에서는 가운데 두 다리가 맞붙어 하나가 된다. 쓰 쭈 쪽처럼 가로로 넉넉하면 두 ㅅ을 떼어 놓는다"""
        x0,y0,x1,y1=b; c=(x0+x1)/2; i=(x1-x0)*.01; X=lambda x:x0+x1-x
        if pos[:1] in ('B','U'):
            g=s.slit*.42; t=min(tv,(x1-x0)*.265)
            if j=='ㅆ': return s.js((x0,y0,c-g,y1),t,th,pos)+s.js((c+g,y0,x1,y1),t,th,pos)
            A,L=s.rows('ㅈ',th); B=y1-A
            def f(y): p=s.legs(x0,y,c-g,B,t,bar=1,th=L/1.15); q=s.legs(c+g,y,x1,B,t,bar=1,th=L/1.15); return s.air([[(x0+i,y1,1),(x0+i,B,1),(p[0][0],B)]+p[1:6]+[(p[6][0],B),(q[0][0],B)]+q[1:6]+[(q[6][0],B),(x1-i,B,1),(x1-i,y1,1)]+[(c,y1,-10.2)]],t,(A+L/1.15)/2,bel=s.bl('ㅈ',th,(B,y1)),**s.TOE)
            return s.foot(f,y0)
        if j=='ㅆ':
            L,=s.rows('ㅅ',th); L*=.85
            def lean(P,y):
                """씨 싸 써: 앞 ㅅ의 오른발이 땅에 닿지 않고 키의 3분의 1에서 뒤 ㅅ의 허리에 기댄다. 다리 넷이 나란한 M이 아니라 두 ㅅ으로 읽힌다"""
                if pos!='R': return P
                e=(P[4][0]-P[3][0])/2; l=(y1-y)*.32; cx,cy=P[2][:2]; xl=cx+(c-e-cx)*(cy-(y+l))/(cy-y)
                return P[:3]+[(xl+e*.15,y+l,1),(c-e*.35,y+l,.8),(c-e*.62,y,1),(c+e*1.2,y,1)]+P[5:]
            def f(y): a,d,P,v=s.zig(x0,y,x1,y1,tv,L,0); P=lean(P,y); return [puff([[(a,y1,1)]+P+[(X(a),y1,1),(X(d),y1,1),(c,v,-.6),(d,y1,1)]],min(tv,L),**s.TOE)]
        else:
            A,L=s.rows('ㅈ',th); L*=.85; B=y1-A
            def f(y): a,d,P,v=s.zig(x0,y,x1,B,tv,L,1); return s.air([[(x0+i,y1,1),(x0+i,B,1),(a,B)]+P+[(X(a),B),(x1-i,B,1),(x1-i,y1,1),(c,y1,-10.3)],[(d,B),(X(d),B),(c,v,-.5)]],tv,(A+L)/2,bel=s.bl('ㅈ',th,(B,y1)),**s.TOE)
        return s.foot(f,y0)
    def double(s,j,b,tv,th,pos):
        if j in 'ㄲㄸ' and pos=='R': return (s.gg if j=='ㄲ' else s.dd)(b,tv,th,pos)      # 키가 크고 좁은 자리에서만 맞붙인다
        return super().double(j,b,tv,th,pos)
    def egg(s,b,E):
        """꼭지. 가로획 위에 눌러 붙인 알. 둘은 양옆의 주름으로만 갈린다. 가로획의 윗선도 돌려준다"""
        x0,y0,x1,y1=b; w=x1-x0; c=(x0+x1)/2; e=max(w*.35,min(E*2.5,w*.64))/2; y=y1-E; return [s.ring(c-e,y-E*s.HK,c+e,y1)],y
    HK=.12                     # 꼭지가 가로획에 눌려 들어가는 깊이(꼭지 두께에 대한 몫)
    def jch(s,b,tv,th,pos):
        E,A,L=s.rows('ㅊ',th); p,y=s.egg(b,E); return p+s.jj((b[0],b[1],b[2],y),tv,Th(th),pos,(A,L/1.08*1.15,s.bel(th,(y-A,y,'h'))))
    def jh(s,b,tv,th,pos):
        x0,y0,x1,y1=b; w=x1-x0; E,A,T,D=s.rows('ㅎ',th); p,y=s.egg(b,E); B=y-A; return p+s.air([box4(x0,B,x1,y)],1e9,A,bel=s.bel(th,(B,y,'h')))+s.oval((x0+w*.03,y0,x1-w*.03,B-s.slit),tv,T,D,False)
    def jp(s,b,tv,th,pos):
        x0,y0,x1,y1=b; w=x1-x0; A,B=s.rows('ㅍ',th); q=min(1,(y1-y0)*.68/(A+B)); A*=q; B*=q; t_=(A+B)/2; z=max(0,min(1,(1.35-(y1-y0)/w)/.35)); o=min(w*(.135+.067*z),max(t_*(.6+.3*z),w*(.12+.04*z))); t=min(tv,(w-2*o)*(.385-.025*z)); a,d=x0+o,x1-o; k=.25 if t_<tv or y1-y0<t_*3.4 else 1      # 기둥이 짧으면 가로획을 얇게, 주름을 얕게 해서 구슬이 아니라 통으로 보이게
        return s.air([[(x0,y1,1),(x0,y1-A,1),(a,y1-A,k),(a,y0+B,k),(x0,y0+B,1),(x0,y0,1),(x1,y0,1),(x1,y0+B,1),(d,y0+B,k),(d,y1-A,k),(x1,y1-A,1),(x1,y1,1)],hole(a+t,y0+B,d-t,y1-A)],tv,t_,bel=s.bl('ㅍ',th,(y1-A,y1),(y0,y0+B)))

# ───── 로마자, 숫자, 부호. 한글과 같은 바람, 같은 주름으로 그린다
def flipx(q,w): return [(w-a[0],)+tuple(a[1:]) for a in q][::-1]
def flipy(q,h): return [(a[0],h-a[1])+tuple(a[2:]) for a in q][::-1]
def turn(q,w,h): return [(w-a[0],h-a[1])+tuple(a[2:]) for a in q]
def moved(q,x,y=0): return [(a[0]+x,a[1]+y)+tuple(a[2:]) for a in q]
def eye(c,m,a,tip,g=10,u=.63,v=.56,lo=.035):
    """둥근 속공간. 위아래 두 끝만 주름으로 모인다. a: 반지름, tip: 주름이 더 파고드는 길이, g: 주름 끝에서 기운 각, lo: 가장 넓은 곳이 내려온 몫"""
    o=Path(); P=o.getPen(); h=a+tip; s,k=math.sin(math.radians(g)),math.cos(math.radians(g)); w=m-a*lo; P.moveTo((c,m+h))
    for x,y in((1,1),(1,-1),(-1,-1),(-1,1)): q=[(c+x*a*u*k,m+y*(h-a*u*s)),(c+x*a,w+(m+y*a-w)*v),(c+x*a,w)]; q=q if x*y>0 else [q[1],q[0],(c,m+y*h)]; P.curveTo(*q)
    P.closePath(); return o
def band(c,ro,ri,t0,t1,ci=None,cap=(1,1)):
    """고리의 한 토막. c: 가운데, ro, ri: 바깥과 안쪽의 반지름(가로,세로), t0에서 t1까지(도, 반시계 방향), ci: 안쪽의 가운데, cap: 두 끝의 둥글기(0이면 곧게 자름)"""
    ci=ci or c; n=max(1,math.ceil((t1-t0)/60)); D=math.radians(t1-t0)/n; k=4/3*math.tan(D/4); at=lambda z,r,a:(z[0]+r[0]*math.cos(a),z[1]+r[1]*math.sin(a)); dv=lambda r,a:(-r[0]*math.sin(a),r[1]*math.cos(a)); a0=math.radians(t0); o=Path(); P=o.getPen(); A=[a0+D*i for i in range(n+1)]; P.moveTo(at(c,ro,a0))
    def end(p,q,d,z):
        """끝을 둥글게 닫는다. d: 나아가던 방향, z: 둥글기"""
        if not z: return P.lineTo(q)
        w=math.dist(p,q)/2; u=unit(d); m=add(lerp(p,q,.5),u,w*z); v=unit(sub(q,p)); P.curveTo(add(p,u,w*z*.56),add(m,v,-w*.56),m); P.curveTo(add(m,v,w*.56),add(q,u,w*z*.56),q)
    for a,b in zip(A,A[1:]): P.curveTo(add(at(c,ro,a),dv(ro,a),k),add(at(c,ro,b),dv(ro,b),-k),at(c,ro,b))
    end(at(c,ro,A[-1]),at(ci,ri,A[-1]),dv(ro,A[-1]),cap[1])
    for a,b in zip(A[::-1],A[::-1][1:]): P.curveTo(add(at(ci,ri,a),dv(ri,a),-k),add(at(ci,ri,b),dv(ri,b),k),at(ci,ri,b))
    d=dv(ro,a0); end(at(ci,ri,a0),at(c,ro,a0),(-d[0],-d[1]),cap[0]); P.closePath(); return orient(o)
def brush(C,W,n=7):
    """가운데 선 C(삼차 곡선 토막들)를 따라 그은 획. W: 처음부터 끝까지 고르게 나눈 자리의 굵기. 두 끝은 둥글다"""
    Q=[]; J=[]; N=len(C)*n; bz=lambda q,t:tuple((1-t)**3*q[0][i]+3*(1-t)**2*t*q[1][i]+3*(1-t)*t*t*q[2][i]+t**3*q[3][i] for i in(0,1)); dz=lambda q,t:tuple((1-t)**2*(q[1][i]-q[0][i])+2*(1-t)*t*(q[2][i]-q[1][i])+t*t*(q[3][i]-q[2][i]) for i in(0,1))
    for i in range(N+1): k=min(i//n,len(C)-1); t=i/n-k; Q.append(bz(C[k],t)); J.append(unit(dz(C[k],t)))
    n_=len(W); V=[W[1]-W[0]]*2 if n_<3 else [(4*W[1]-3*W[0]-W[2])/2]+[(b-a)/2 for a,b in zip(W,W[2:])]+[(3*W[-1]+W[-3]-4*W[-2])/2]
    def w(s): s*=n_-1; k=min(int(s),n_-2); s-=k; return (W[k]*(1+2*s)*(1-s)**2+V[k]*s*(1-s)**2+W[k+1]*s*s*(3-2*s)+V[k+1]*s*s*(s-1))/2      # 마디마다 기울기를 이어 굵기가 울퉁불퉁하지 않게
    side=lambda g:[add(q,(-u[1]*g,u[0]*g),w(i/N)) for i,(q,u) in enumerate(zip(Q,J))]; o=Path(); P=o.getPen()
    def run(p):
        x=lambda a,b,c:tuple(2*(b[i]-a[i])-(c[i]-a[i])/2 for i in(0,1)); y=x(p[-1],p[-2],p[-3]); T=[x(p[0],p[1],p[2])]+[tuple((b[i]-a[i])/2 for i in(0,1)) for a,b in zip(p,p[2:])]+[(-y[0],-y[1])]
        for a,b,s,e in zip(p,p[1:],T,T[1:]): P.curveTo(add(a,s,1/3),add(b,e,-1/3),b)
        return unit(T[0]),unit(T[-1])
    def end(p,q,u,a,b):      # a: p에 닿던 방향, b: q에서 떠날 방향. 옆선이 벌어지며 오므로 끝이 방울로 맺히지 않는다
        r=math.dist(p,q)/2; m=add(lerp(p,q,.5),u,r*.94); v=unit(sub(q,p)); P.curveTo(add(p,a,r*.54),add(m,v,-r*.54),m); P.curveTo(add(m,v,r*.54),add(q,b,-r*.54),q)
    R,L=side(-1),side(1)[::-1]; tn=lambda p:(lambda a,b,c:unit(tuple(2*(b[i]-a[i])-(c[i]-a[i])/2 for i in(0,1))))(*p[:3]); P.moveTo(R[0]); a=run(R); end(R[-1],L[0],J[-1],a[1],tn(L)); b=run(L); end(L[-1],R[0],(-J[0][0],-J[0][1]),b[1],a[0]); P.closePath(); return orient(o)
def bend(p,f,n=5):
    """세로로 선 모양을 가로로 휜다. f(y): 높이 y에서 옮길 거리. 토막마다 접선까지 옮겨 매끈하게 남는다"""
    r=RecordingPen(); p.draw(r); o=Path(); P=o.getPen(); F=lambda a:(a[0]+f(a[1]),a[1]); g=lambda y:f(y+.5)-f(y-.5); c=None
    for k,a in r.value:
        if k=='moveTo': c=a[0]; P.moveTo(F(c))
        elif k in('lineTo','curveTo'):
            q=[c,lerp(c,a[0],1/3),lerp(c,a[0],2/3),a[0]] if k=='lineTo' else [c,*a]; c=q[3]; B=lambda t:tuple((1-t)**3*q[0][i]+3*(1-t)**2*t*q[1][i]+3*(1-t)*t*t*q[2][i]+t**3*q[3][i] for i in(0,1)); E=lambda t:tuple(((1-t)**2*(q[1][i]-q[0][i])+2*(1-t)*t*(q[2][i]-q[1][i])+t*t*(q[3][i]-q[2][i]))/n for i in(0,1)); D=lambda t:(lambda b,d:(d[0]+g(b[1])*d[1],d[1]))(B(t),E(t))
            for i in range(n): u,v=i/n,(i+1)/n; P.curveTo(add(F(B(u)),D(u)),add(F(B(v)),D(v),-1),F(B(v)))
        elif k=='closePath': P.closePath()
    return o
def edge(p,y):
    """높이 y에서 가장 오른쪽 윤곽의 x"""
    r=RecordingPen(); p.draw(r); X=[]; c=None
    for k,a in r.value:
        if k=='curveTo':
            q=[c,*a]; B=lambda t:tuple((1-t)**3*q[0][i]+3*(1-t)**2*t*q[1][i]+3*(1-t)*t*t*q[2][i]+t**3*q[3][i] for i in(0,1)); R=[B(i/40) for i in range(41)]
            for u,v in zip(R,R[1:]):
                if (u[1]>y)!=(v[1]>y): X.append(u[0]+(v[0]-u[0])*(y-u[1])/(v[1]-u[1]))
        elif k=='lineTo' and (c[1]>y)!=(a[0][1]>y): X.append(c[0]+(a[0][0]-c[0])*(y-c[1])/(a[0][1]-c[1]))
        if a: c=a[-1]
    return max(X)
def coin(H,c,m,r,t,tip=None):
    """동그라미 테. r: 바깥 반지름, t: 옆 벽의 굵기"""
    o=H.ring(c-r,m-r,c+r,m+r); eye(c,m,r-t,t*.13 if tip is None else tip).draw(o.getPen()); return orient(o)
def latin(H):
    C,X,A,D=CAP,XH,790,-196; V,T=230,184; v,h=204,146; G={}; O=9
    def P(*Q,t=T,box=None,**k):
        """첫 모서리 목록은 바깥, 나머지는 구멍. 도는 방향은 여기서 바로잡는다. rnd: 둥근 어깨는 한글보다 둥근 네모에 가깝게 부풀려 벽을 두껍게 한다"""
        k.setdefault('rnd',.34)
        ar=lambda q:sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(q,q[1:]+q[:1])); p=puff([q if (ar(q)>0)==(i==0) else q[::-1] for i,q in enumerate(Q)],t,**k); return fit(p,box) if box else p
    def ring(x0,y0,x1,y1,a,b,e=.36,z=None):
        """둥근 고리. a, b: 세로획과 가로획의 굵기"""
        o=H.ring(x0,y0,x1,y1); A_,B=(x1-x0)/2-a,(y1-y0)/2-b; z=B>A_*1.12 if z is None else z; A_,B=(A_,B+b*e) if z else (A_+a*e,B); H.almond((x0+x1)/2,(y0+y1)/2+(y1-y0)*.012,A_,B,z).draw(o.getPen()); return orient(o)
    def lean(x0,x1,y0,y1,t,sl=0): return [(x0,y0,1),(x0+t,y0,1),(x1+t,y1,1),(x1,y1,1)]
    # ── 대문자
    def e_(w,H_,t,b,mid=.93,m=.5): c=H_*m; return [(0,H_,.8),(0,0,.8),(w,0,1),(w,b,1),(t,b),(t,c-b/2),(w*mid,c-b/2,1),(w*mid,c+b/2,1),(t,c+b/2),(t,H_-b),(w,H_-b,1),(w,H_,1)]
    G['E']=P(e_(496,C,V*.94,T*.95))
    w,c=480,C*.47; G['F']=P([(0,C,.8),(0,0,1),(V,0,1),(V,c-T/2),(w*.94,c-T/2,1),(w*.94,c+T/2,1),(V,c+T/2),(V,C-T),(w,C-T,1),(w,C,1)])
    w=452; G['L']=P([(0,C,1),(0,0,.8),(w,0,1),(w,T,1),(V,T),(V,C,1)])
    w=566; a=(w-V)/2; G['T']=P([(0,C,1),(0,C-T,1),(a,C-T),(a,0,1),(a+V,0,1),(a+V,C-T),(w,C-T,1),(w,C,1)])
    w=646; m=C*.5; b=T*.94; G['H']=P([(0,0,1),(V,0,1),(V,m-b/2),(w-V,m-b/2),(w-V,0,1),(w,0,1),(w,C,1),(w-V,C,1),(w-V,m+b/2),(V,m+b/2),(V,C,1),(0,C,1)])
    G['I']=P(box4(0,0,V*1.02,C),t=V)
    w=420; G['J']=P([(w,C,1),(w-V,C,1),(w-V,T*1.05),(0,T*1.25,1),(0,-O,1),(w,-O,1.6)])
    w=640; G['U']=P([(0,C,1),(0,-O,1.7),(w,-O,1.7),(w,C,1),(w-V,C,1),(w-V,T),(V,T),(V,C,1)])
    w=650; BOW=dict(rnd=.3); G['D']=P([(0,0,.8),(w,0,2),(w,C,2),(0,C,.8)],[a+(q,) for a,q in zip(hole(V,T,w-V,C-T),(1,1,.65,.8))],**BOW)      # BOW: 배는 둥근 네모로 부풀려 어깨의 벽을 두껍게
    w=690; G['O']=ring(0,-O,w,C+O,V,T); G['Q']=union([G['O'],P([(w*.56,T*.62,1),(w*.66,-T*.52,1),(w*1.01,-T*.52,1),(w*.9,T*.62,1)],t=T*.95)])
    # B P R: 위아래 두 배. 만나는 자리는 주름
    def waist(x0,x1,m,n=.44): return [((x0+x1)/2,m,-10-n)]      # 오른쪽 허리: 두 배가 만나는 주름
    def bowls(w,H_,t,b,m=.52): return [(0,0,.8),(w,0,1.7)]+waist(w,w-26,m*H_)+[(w-26,H_,1.7),(0,H_,.8)]
    w=596; m=C*.52; b=T*.88; a=V*.93; q=T*.94; G['B']=P(bowls(w,C,V,T),hole(a,q,w-a*.95,m-b/2),hole(a,m+b/2,w-30-a*.95,C-q))
    w=590; y=C*.37; G['P']=P([(0,0,1),(V,0,1),(V,y),(w,y,1.8),(w,C,1.8),(0,C,.8)],hole(V,y+T,w-V*.98,C-T))
    w=650; y=C*.385; x=w*.94; e=T*.36; G['R']=P([(0,0,1),(V,0,1),(V,y-6),(w-V*1.1,0,1),(w,0,1),(w-V*.56,y+T*.2,1),(x,y+T*.72,1.4),(x,C,1.7),(0,C,.8)],hole(V*.95,y+T*.92,x-V*.92,C-T*.96))
    # C G S
    def roll(x,y,b,xm,cu,up=1,r=1):
        """안으로 말린 획 끝: 속 모서리, 겉 모서리, 등. x,y: 겉 모서리 자리, xm: 등의 자리, cu: 마는 깊이, up: 위 끝 1 아래 끝 -1, r: 오른쪽 끝 1 왼쪽 끝 -1"""
        return [(x-r*cu*.2,y-up*(b+cu),1),(x+r*cu*.2,y-up*cu,1),(xm,y,1.5)]
    b=T*1.08; w=610; G['C']=P(roll(w,C+O,b,w*.6,20)+[(0,C+O,2.1),(0,-O,2.1)]+roll(w,-O,b,w*.6,16,-1)[::-1]+[(V,b-O),(V,C+O-b)])
    w=660; m=C*.53; b=T; G['G']=P(roll(w*.97,C+O,b,w*.58,20)+[(0,C+O,2.1),(0,-O,2.1),(w,-O,1.3),(w,m,1),(w*.5,m,1),(w*.5,m-b*.82,1),(w-V*.94,m-b*.82),(w-V*.94,b-O),(V,b-O),(V,C+O-b)])
    def s_(w,H_,t,b,k=22,o=O,tl=1.6,br=1.6,cut=.98,cu=26):
        m=H_/2; return roll(w*cut,H_+o,b,w*.58,cu)+[(0,H_+o,tl),(0,m-b/2+k,1.5),(w-t,m-b/2-k),(w-t,b-o)]+roll(w*(1-cut),-o,b,w*.42,cu,-1,-1)+[(w,-o,br),(w,m+b/2-k,1.5),(t,m+b/2+k),(t,H_+o-b)]
    w=560; G['S']=P(s_(w,C,V,T))
    # 빗금이 있는 글자
    def zed(w,H_,t,b,k=1.5,o=0):
        """위 가로획과 빗금은 한 모서리로 꺾는다"""
        z=w*(1-o); a=(z-t*1.12,H_-b); e=(0,b*1.12); u=unit(sub(e,a)); n=(-u[1],u[0]); q=add(a,n,t*.98); B=meet(q,u,(0,b),(1,0)); E=meet(q,u,(0,H_),(1,0)); return [(0,H_,1),(0,H_-b,1),a,e,(0,0,1),(w,0,1),(w,b,1),B,E[:2]+(k,)]
    w=570; G['Z']=P(zed(w,C,V,T),box=(0,0,w,C))
    w=692; a=V*.92; G['N']=P([(0,0,1),(a,0,1),(a,C*.58),(w-a*1.02,0,.6),(w,0,.8),(w,C,1),(w-a,C,1),(w-a,C*.42),(a*1.02,C,.6),(0,C,.8)])
    w=870; a=V*.92; G['M']=P([(0,0,1),(a,0,1),(a,C*.61),(w/2-a*.36,C*.06,1),(w/2+a*.36,C*.06,1),(w-a,C*.61),(w-a,0,1),(w,0,1),(w,C,.8),(w-a*1.05,C,.7),(w/2,C*.47,-.3),(a*1.05,C,.7),(0,C,.8)])
    TIP=dict(capT=(.95,.2,.34),RB=1000); toe=lambda f,dx,dy:(lambda u:(f*abs(u[1]),f*u[0]))(rot((1,0),-math.degrees(math.atan2(dx,dy))*.92))      # 비스듬한 획의 끝: 높이, 너비
    ARM=dict(capT=(.86,.18,.34),capB=(.9,.17,.2),RB=1500,cm=1.2)      # 팔 끝은 H의 기둥 끝처럼 판판하게 자르고 양쪽을 같이 굴린다
    def V_(w,H_,t,u,r=.52):
        """u: 가랑이의 높이. 팔은 아래로 갈수록 조금 굵어진다"""
        c=w/2; r*=t; f=t*math.hypot(1,(c-r)/H_)*.98; return P([(c-r,0,1),(c+r,0,1),(w,H_,1),(w-f,H_,1),(c,u,-.3),(f,H_,1),(0,H_,1)],t=min(t,T*1.1),**ARM)
    def W_(w,H_,t,u,d,b=.29):
        """u: 위 가랑이의 높이, d: 아래 가랑이의 높이. 꼭대기 셋이 같은 높이"""
        c=w/2; b*=w; r=t*.5; f=t*math.hypot(1,(b-r)/H_)*.96; q=t*.42; x=(f+c-q)/2+(b-f/2-r)*.12; return P([(b-r,0,1),(b+r,0,1),(c,d,-.3),(w-b-r,0,1),(w-b+r,0,1),(w,H_,1),(w-f,H_,1),(w-x,u,-.3),(c+q,H_,1),(c-q,H_,1),(x,u,-.3),(f,H_,1),(0,H_,1)],t=min(t,T*1.1),**ARM)
    G['V']=V_(676,C,V*.98,C*.4); G['W']=W_(990,C,V*.88,C*.52,C*.56)
    def A_(w,H_,t,b):
        q=H.legs(0,0,w,H_,t); c=w/2; e=q[2][0]; y=q[3][1]; b0=H_*.19; b1=b0+b*.84; X_=lambda k:c-(y-k)/y*(c-e); return [q[0],q[1],q[2],(X_(b0),b0,.35),(w-X_(b0),b0,.35),q[4],q[5],q[6]],[(X_(b1),b1),(c,y),(w-X_(b1),b1)]
    G['A']=P(*A_(736,C,V*.94,T),box=(0,0,736,C),**H.TOE)
    def X_(w,H_,t,o=0): g,e=toe(t,w-t,H_); c=w/2; y=(c-e)/(w-e)*(H_-g); x=e+(H_/2)/(H_-g)*(w-e); z=.5; return [(0,g,1),(e,0,1),(c,y,z),(w-e,0,1),(w,g,1),(x,H_/2,z),(w-o,H_-g,1),(w-o-e,H_,1),(c,H_-y,z),(e+o,H_,1),(o,H_-g,1),(w-x,H_/2,z)]
    G['X']=P(X_(700,C,V*.96,8),box=(0,0,700,C),**TIP,capB=(.95,.2,.34))
    def Y_(w,y0,H_,t,y1,u,b=.3):
        """y1: 팔이 기둥에서 갈라지는 높이, u: 가랑이의 높이"""
        c=w/2; a=t/2; f=t*math.hypot(1,(c-a)/(H_-y1))*.97; return [(c-a,y0,1),(c+a,y0,1),(c+a,y1,b),(w,H_,1),(w-f,H_,1),(c,u,-.3),(f,H_,1),(0,H_,1),(c-a,y1,b)]
    G['Y']=P(Y_(664,0,C,V*.96,C*.42,C*.62),t=T,**ARM)
    def K_(w,H_,t,f,A_,m=.5):
        g,e=toe(f,w-t-f*.6,H_*.62); x=t+(w-t)*.4; y=H_*m; return [(0,0,1),(t,0,1),(t,H_*.27),(w-e,-26,1),(w,g-26,1),(x,y),(w-10,H_-g+26,1),(w-10-e,H_+26,1),(t,H_*.7),(t,A_,1),(0,A_,1)]
    G['K']=P(K_(680,C,V,V*.94,C),box=(0,0,680,C),capB=(.86,.17,.28))
    # ── 소문자
    b=h; O2=8
    G['o']=ring(0,-O2,566,X+O2,v,h)
    def bowl(w,H_): return [(w,0,2),(w,H_,2)]
    w=560; hb_=lambda *k:[a+(q,) for a,q in zip(hole(v,h,w-v,X-h),k)]; hb=hb_(1,1,.6,.7)      # 바깥쪽 뿔만 짧게: 왼아래, 왼위, 오른위, 오른아래
    G['b']=P([(0,A,1),(0,0,.8),(w,0,2),(w,X,2),(v,X,.6),(v,A,1)],hb_(1,.7,.6,.7),**BOW); G['d']=P([(w-v,A,1),(w-v,X,.6),(0,X,2),(0,0,2),(w,0,.8),(w,A,1)],hb_(.7,.6,.7,1),**BOW)
    G['p']=P([(0,X,.8),(0,D,1),(v,D,1),(v,0,.6),(w,0,2),(w,X,2)],hb_(.7,1,.6,.7),**BOW); G['q']=P([(0,X,2),(0,0,2),(w-v,0,.6),(w-v,D,1),(w,D,1),(w,X,.8)],hb_(.7,.6,1,.7),**BOW)
    w=540; y=X-h*1.04; ARC=dict(rnd=.32,RB=560); G['n']=P([(0,0,1),(v,0,1),(v,y),(w-v,y,.8),(w-v,0,1),(w,0,1),(w,X,1.5),(0,X,.9)],**ARC); G['u']=P(flipy([(0,0,1),(v,0,1),(v,y,.8),(w-v,y),(w-v,0,1),(w,0,1),(w,X,.9),(0,X,1.55)],X),**ARC)
    G['h']=P([(0,0,1),(v,0,1),(v,y,.8),(w-v,y,.8),(w-v,0,1),(w,0,1),(w,X,1.5),(v,X,.7),(v,A,1),(0,A,1)],**ARC)
    w=826; a=v*.96; k=(w-3*a)/2; G['m']=P([(0,0,1),(a,0,1),(a,y),(a+k,y),(a+k,0,1),(2*a+k,0,1),(2*a+k,y),(w-a,y,.8),(w-a,0,1),(w,0,1),(w,X,1.4),(w/2,X,-10.24),(0,X,.9)],**ARC)
    w=390; G['r']=P([(0,0,1),(v,0,1),(v,X-h*1.12),(w,X-h*1.12,1),(w,X,1),(0,X,.9)])
    G['l']=P(box4(0,0,v*1.02,A),t=v); dot=lambda x,y,r,k=1:H.ring(x-r,y-r*k,x+r,y+r*k)
    iy=X+34; G['i']=union([P(box4(0,0,v*1.02,X),t=v),P(box4(-6,iy,v*1.02+6,iy+h*1.12),t=h)])
    w=360; G['j']=union([P([(w-v,X,1),(w-v,D+h),(0,D+h*1.15,1),(0,D-O2,1),(w,D-O2,1.6),(w,X,1)],t=h),P(box4(w-v-8,iy,w+6,iy+h*1.12),t=h)])
    b=h*1.06; w=500; G['c']=P(roll(w,X+O2,b,w*.6,16)+[(0,X+O2,2.1),(0,-O2,2.1)]+roll(w,-O2,b,w*.6,13,-1)[::-1]+[(v,b-O2),(v,X+O2-b)],t=h)
    G['s']=P(s_(468,X,v,h*.96,k=14,o=O2,cu=20),t=h)
    G['z']=P(zed(490,X,v,h),box=(0,0,490,X),t=h); G['v']=V_(572,X,v*.97,X*.42); G['w']=W_(836,X,v*.87,X*.53,X*.53); G['x']=P(X_(580,X,v*.95),box=(0,0,580,X),t=h*1.1,**TIP,capB=(.95,.2,.34))
    G['k']=P(K_(566,X,v,v*.94,A),box=(0,0,566,A),t=h*1.1,capB=(.86,.17,.28))
    w=556; e1=h*.92; g1=(X+O2*2-3*e1)*.45; m0=-O2+e1+g1; m1=m0+e1; hk_=lambda k,*b:[a+(q,) for a,q in zip(hole(*b),k)]; G['e']=P([(0,X+O2,2),(0,-O2,2),(w*.95,-O2,1),(w*.95,e1-O2,1),(v,e1-O2),(v,m0,.7),(w,m0,1),(w,X+O2,2)],hk_((.7,1,1,.7),v,m1,w-v,X+O2-e1),t=h,**BOW)      # a e g: 이음매를 사이에 두고 마주 보는 주름은 얕게(.7) 판다
    w=520; m1=e1*2+(X-3*e1)*.52; G['a']=P([(w-v,X+O2-e1),(w-v,m1,.7),(0,m1,1.6),(0,-O2,1.6),(w,-O2,.8),(w,X+O2,1.9),(w*.05,X+O2,1),(w*.05,X+O2-e1,1)],hk_((1,.7,.7,1),v*.96,e1-O2,w-v,m1-e1),t=h,**BOW)
    w=550; y=26; m1=y+h*.94; G['g']=P([(0,X+O2,2),(0,y,2),(w-v,y,.7),(w-v,D-10+h*.94),(w*.05,D-10+h*.94,1),(w*.05,D-10,1),(w,D-10,1.6),(w,X+O2,.9)],hk_((.7,1,1,.7),v,m1,w-v,X+O2-h*.94),t=h,**BOW)
    def y_(w,H_,t,D_,b,u):
        c=w/2; k=(c-t*.5)/H_; f=t*math.hypot(1,k)*.98; R_=lambda y:w-k*(H_-y); q=D_+b
        return P([(w,H_,1),(w-f,H_,1),(c,u,-.3),(f,H_,1),(0,H_,1),(k*(H_-q)-10,q),(R_(q)-f-140,q,1),(R_(q)-f-140,D_,1),(R_(D_)-26,D_,1.5)],t=h,**dict(ARM,capB=(.8,.15,.24)))
    G['y']=y_(574,X,v*.95,D-6,h,X*.4)
    x=96; w=436; t_=752; c=.55; G['t']=P([(x,t_,1),(x,X,c),(0,X,1),(0,X-h,1),(x,X-h,c),(x,-O2,1.4),(w,-O2,1),(w,h*1.02,1),(x+v,h*1.02),(x+v,X-h),(w*.98,X-h,1),(w*.98,X,1),(x+v,X,c),(x+v,t_,1)],t=h)
    x=84; w=446; G['f']=P([(x,0,1),(x+v,0,1),(x+v,X-h),(w*.95,X-h,1),(w*.95,X,1),(x+v,X),(x+v,A+O2-h),(w,A+O2-h,1),(w,A+O2,1),(x,A+O2,1.6),(x,X,c),(0,X,1),(0,X-h,1),(x,X-h,c)],t=h)
    # ── 숫자
    b=T*.98; G['0']=ring(0,-O,570,C+O,V*.96,T)
    w=378; x=w-V; G['1']=P([(x,0,1),(w,0,1),(w,C,1),(x+40,C,1.1),(0,C-196,1),(64,C-318,1),(x,C-262)])      # 깃발은 비스듬히 처지는 획. 눕히면 ㄱ으로 읽힌다
    def two(w,H_,t,b,y1=.575,y2=.44,dr=.42):
        """Z로 읽히지 않게: 왼쪽 끝은 아래로 처지고, 오른쪽은 둥근 배, 허리는 누운 빗금"""
        k=(H_*y1-b*1.1)/(w-t); f=lambda x:H_*y2-k*(w-x); B=w-(H_*y2-b)/k; return roll(0,H_+O,b,w*.47,b*dr,1,-1)[::-1]+[(w-t,H_+O-b),(w-t,H_*y1),(0,b*1.1,1.15),(0,0,.8),(w,0,1),(w,b,1),(B,b),(w,H_*y2,1.7),(w,H_+O,1.8)]
    G['2']=P(two(566,C,V*.93,T*.9))
    w=560; m=C*.52; a=V*.94; G['3']=P(roll(w*.02,C+O,b+O,w*.44,24,1,-1)[::-1]+[(w-a-10,C-b),(w-a-10,m+b*.42),(w*.24,m+b*.42,1),(w*.24,m-b*.42,1),(w-a,m-b*.42),(w-a,b)]+roll(0,-O,b+O,w*.42,20,-1,-1)+[(w,-O,1.7)]+waist(w,w-18,m)+[(w-18,C+O,1.7)])
    w=640; a=V*.9; x=w*.865-a; b0=C*.185; b1=b0+T*.86; G['4']=P([(x,0,1),(x+a,0,1),(x+a,b0,.7),(w,b0,1),(w,b1,1),(x+a,b1,.7),(x+a,C,1),(x-a*.12,C,1),(0,b1+T*.42,1),(0,b0,1),(x,b0,.7)],[(a*1.02,b1),(x,C*.76),(x,b1)])
    G['5']=P([(w*.9 if 0 else 520,C-b,1),(520,C,1),(22,C,.7),(16,C/2-b/2+18,.8),(560-V,C/2-b/2),(560-V,b-O)]+roll(0,-O,b,236,20,-1,-1)+[(560,-O,1.8),(560,C/2+b/2,1.7),(V,C/2+b/2),(V,C-b)])
    w=570; m1=b*2+(C+2*O-3*b)*.56-O; six=roll(w*.93,C+O,b,w*.6,20)+[(0,C+O,2.1),(0,-O,2.1),(w,-O,1.7),(w,m1,1.7),(V,m1),(V,C+O-b)],hole(V,b-O,w-V,m1-b); G['6']=P(*six); G['9']=P(*[turn(q,w,C) for q in six])
    w=520; G['7']=P([(0,C,1),(0,C-T,1),(w-V*1.05,C-T),(w*.2,0,1),(w*.2+V,0,1),(w,C,1.1)])
    w=584; m=C*.515; G['8']=P([(0,-O,1.8),(w,-O,1.8)]+waist(w,w-20,m)+[(w-20,C+O,1.8),(20,C+O,1.8)]+waist(0,20,m),hole(V*.95,b-O,w-V*.95,m-b*.42),hole(V*.95+8,m+b*.42,w-V*.95-8,C+O-b))
    # ── 부호
    d=196; k=176; dot=lambda x=0,y=0,z=1:P(box4(x,y,x+d*z,y+k*z),t=k*z); bar=lambda x0,y0,x1,y1:P(box4(x0,y0,x1,y1),t=min(x1-x0,y1-y0)); U=lambda *a:union(list(a)); mv=lambda p,x,y=0,z=1:p.transform(z,0,0,z,x,y); spin=lambda p,a,c=(0,0):(lambda r,i:p.transform(r,i,-i,r,c[0]-c[0]*r+c[1]*i,c[1]-c[0]*i-c[1]*r))(math.cos(math.radians(a)),math.sin(math.radians(a)))
    G['.']=dot(); G['·']=dot(0,352-k/2); G['•']=H.ring(0,352-150,300,352+150); G[':']=U(dot(),dot(0,X-k)); G['…']=U(dot(),dot(d+56),dot(2*d+112))
    tail=P([(0,k,1),(0,8,1.2),(66,-4),(20,-134,1),(104,-134,1),(d,24,1),(d,k,1)],t=k*.9); G[',']=tail; G[';']=U(tail,dot(0,X-k))
    G['!']=U(dot(5),P([(28,k+48,1),(d-18,k+48,1),(d+14,C,1),(-4,C,1)],t=d))
    w=506; a=V*.96; b=T*.88; q=C*.655; z=q-T*.74; x=w*.25; G['?']=U(dot(x),P([(w*.02,C+O,1),(w*.02,C+O-b,1),(w-a,C+O-b),(w-a,q),(x-6,q,1.2),(x-6,k+42,1),(x+d+6,k+42,1),(x+d+6,z,.7),(w,z,1.7),(w,C+O,1.8)]))
    one=P([(34,C-292,1),(126,C-292,1),(164,C,1),(-4,C,1)],t=150); G["'"]=one; G['"']=U(one,mv(one,206)); r9=mv(tail,0,C-k*.86,.86); r6=spin(r9,180,(0,C-134)); G['’']=r9; G['‘']=r6; G['”']=U(r9,mv(r9,d*.86+38)); G['“']=U(r6,mv(r6,d*.86+38))
    hy=lambda n,y=336,z=138:bar(0,y-z/2,n,y+z/2); G['-']=hy(330); G['–']=hy(520); G['—']=hy(900); G['_']=bar(0,-190,560,-62); 
    def rope(Z,t,vx=None,cc=None):
        """꺾은선 Z를 굵기 t로 부풀린 획. vx, cc: 볼록한 모서리와 오목한 모서리의 꼬리표"""
        u=[unit(sub(b,a)) for a,b in zip(Z,Z[1:])]; n=[(-a[1]*t/2,a[0]*t/2) for a in u]; o=[[],[]]
        for k,g in((0,-1),(1,1)):      # 오른쪽 옆, 왼쪽 옆
            for i,z in enumerate(Z):
                if i in(0,len(Z)-1): o[k].append(add(z,n[min(i,len(u)-1)],g)+(1,)); continue
                w=meet(add(z,n[i-1],g),u[i-1],add(z,n[i],g),u[i]); v=(cross(u[i-1],u[i])>0)==(k==0); o[k].append(w+((vx if v else cc),))
        return P(o[0]+o[1][::-1],t=t)
    G['~']=rope([(0,262),(166,420),(414,284),(580,442)],140,1.9,.16)
    G['/']=P([(0,-70,1),(176,-70,1),(446,C+60,1),(270,C+60,1)],t=170); G['\\']=G['/'].transform(-1,0,0,1,0,0); G['|']=bar(0,-170,150,860)
    def cross_(c,y,r,t): a=t/2; return [(c-a,y-r,1),(c+a,y-r,1),(c+a,y-a),(c+r,y-a,1),(c+r,y+a,1),(c+a,y+a),(c+a,y+r,1),(c-a,y+r,1),(c-a,y+a),(c-r,y+a,1),(c-r,y-a,1),(c-a,y-a)]
    m=352; pl=P(cross_(0,m,262,172),t=172); G['+']=pl; G['×']=spin(pl,45,(0,m)); G['=']=U(bar(0,m+38,500,m+188),bar(0,m-188,500,m-38)); G['÷']=U(bar(0,m-74,524,m+74),mv(dot(),262-d*.45,m+112,.9),mv(dot(),262-d*.45,m-112-k*.9,.9)); G['±']=U(mv(P(cross_(0,m,226,160),t=160),0,86),bar(-226,m-318,226,m-318+142))
    def chev(w,y0,y1,t,k=.06): c=(y0+y1)/2; g,e=toe(t,w-t,(y1-y0)/2); f=t*1.28; return [(w-e*.9,y0,1),(w,y0+g,1),(f,c,-.3),(w,y1-g,1),(w-e*.9,y1,1),(0,c+t*.34,1.3),(0,c-t*.34,1.3)]
    lt=P(chev(470,m-262,m+262,170),t=170); G['<']=lt; G['>']=lt.transform(-1,0,0,1,0,0); G['^']=P(H.legs(0,C-330,430,C,150),t=150); q=P(chev(300,m-206,m+206,150),t=150); G['‹']=q; G['«']=U(q,mv(q,262)); G['›']=q.transform(-1,0,0,1,0,0); G['»']=G['«'].transform(-1,0,0,1,0,0)
    leaf=P([(-62,C-228-24,1),(62,C-228-24,1),(80,C+20,1),(-80,C+20,1)],t=120); G['*']=U(*[spin(leaf,72*i,(0,C-228)) for i in range(5)])
    w=650; a=148; x=112; G['#']=U(P([(x-20,0,1),(x-20+a,0,1),(x+a+20,C,1),(x+20,C,1)],t=a),P([(w-x-a-20,0,1),(w-x-20,0,1),(w-x+20,C,1),(w-x-a+20,C,1)],t=a),bar(0,C*.24-a*.46,w,C*.24+a*.46),bar(0,C*.74-a*.46,w,C*.74+a*.46))
    G['$']=U(G['S'],bar(560/2-70,C-60,560/2+70,C+118),bar(560/2-70,-118,560/2+70,60)); o_=ring(0,C-384,396,C+O,148,116,.3,True); G['%']=U(o_,mv(o_,526,-(C-384)-O),P([(196,-40,1),(388,-40,1),(726,C+40,1),(534,C+40,1)],t=180))
    def moon(y0,y1,w,t,e_,a=43,b=25):
        """초승달 한 획: 가운데 굵기 t, 끝 굵기 e_. a, b: 바깥 선과 안쪽 선이 끝에서 기운 각. 왼쪽으로 배가 나온다"""
        r=e_/2; c=(y0+y1)/2; hh=(y1-y0)/2-r; T1=(w-r,hh); D=lambda g:(math.cos(math.radians(g)),math.sin(math.radians(g))); g0,g1=180-a,-b; gm=(g0+g1)/2; q=4/3*math.tan(math.radians(g0-g1)/8)*r; at=lambda g:add(T1,D(g),r)
        o,m_,i=at(g0),at(gm),at(g1); up=[((0,hh*.44),add(o,D(270-a),hh*.34),o),(add(o,D(g0-90),q),add(m_,D(gm+90),q),m_),(add(m_,D(gm-90),q),add(i,D(g1+90),q),i),(add(i,D(270-b),hh*.3),(t,hh*.4),(t,0))]
        p=Path(); n=p.getPen(); f=lambda z:(z[0],c+z[1]); g=lambda z:(z[0],c-z[1]); n.moveTo((0,c)); [n.curveTo(*map(f,s)) for s in up]; dn=[(0,0)]+[z for s in up for z in s]; dn=dn[::-1]; [n.curveTo(*map(g,dn[k+1:k+4])) for k in range(0,12,3)]; n.closePath(); return orient(p)
    G['°']=ring(0,C-296,308,C+O,96,84); G['(']=moon(-150,856,254,164,58); G['[']=P([(272,850,1),(272,760,1),(154,714,.3),(154,-8,.3),(272,-54,1),(272,-144,1),(0,-144,.9),(0,850,.9)],t=134)
    m=353; G['{']=P([(344,850,1),(344,760,1),(250,714,.3),(250,m,-10.26),(250,-8,.3),(344,-54,1),(344,-144,1),(100,-144,1.9),(100,m-130,.3),(0,m,.45),(100,m+130,.3),(100,850,1.9)],t=134)
    for a,b in('()','[]','{}'): G[b]=G[a].transform(-1,0,0,1,0,0)
    G['`']=P([(0,C,1),(76,C-190,1),(176,C-190,1),(168,C,1)],t=140)
    # 돈, 표, 화살
    def won(w=990,h=102,gap=28,ov=40):
        """W를 가로줄 둘에 붙여 두 덩이로 부풀린다. 위는 팔 셋, 아래는 발 둘이고 줄과 만나는 귀마다 주름이 팬다. 흰 틈은 두 줄 사이 하나뿐. h: 줄의 굵기, ov: 줄이 밖으로 나온 길이"""
        t=V; B=.29*w; r=t*.5; f=t*math.hypot(1,(B-r)/C)*.96; q=t*.36; c=w/2; u,d=C*.36,C*.62; x=(f+c-q)/2+(B-f/2-r)*.12; at=lambda p,z,y:p[0]+(z[0]-p[0])*(y-p[1])/(z[1]-p[1]); L=lambda y:at((B-r,0),(0,C),y); mir=lambda p:p+[(w-a[0],)+a[1:] for a in p][::-1]
        m=C/2; y1=m+gap/2; y2=y1+h; z1=m-gap/2; z2=z1-h; A_=dict(ARM,RB=1500)
        return U(P(mir([(-ov,y1,1),(-ov,y2,1),(L(y2),y2),(0,C,1),(f,C,1),(at((x,u),(f,C),y2),y2),(at((x,u),(c-q,C),y2),y2),(c-q,C,1)])[::-1],t=h,**A_),P(mir([(-ov,z1,1),(-ov,z2,1),(L(z2),z2),(B-r,0,1),(B+r,0,1),(at((B+r,0),(c,d),z2),z2)]),t=h,**A_))
    bars=lambda x0,x1,*Y,z=50:[bar(x0,y-z,x1,y+z) for y in Y]; m=C/2
    G['₩']=won(); G['℃']=U(G['°'],mv(G['C'],338)); G['€']=U(mv(G['C'],70),*bars(0,530,m+66,m-66,z=48)); G['¥']=U(G['Y'],*bars(70,594,C*.415,C*.205))
    w=560; x=112; y=C*.47; b=T*.9; a=V*.92; G['£']=P([(18,0,1),(w,0,1),(w,b,1),(x+a,b),(x+a,y-62),(w*.8,y-62,1),(w*.8,y+62,1),(x+a,y+62),(x+a,C+O-b),(w*.98,C+O-b,1),(w*.98,C+O,1),(x,C+O,1.9),(x,y+62,.6),(-10,y+62,1),(-10,y-62,1),(x,y-62,.6),(x,b,.6),(18,b,1)])
    w=440; b=132; a=158; y=[-70,-70+b+68,-70+2*b+136,-70+3*b+204]; G['§']=P([(w*.96,y[3],1),(w*.96,y[3]+b,1),(0,y[3]+b,1.6),(0,y[1],1.6),(w-a,y[1]),(w-a,y[0]+b),(w*.04,y[0]+b,1),(w*.04,y[0],1),(w,y[0],1.6),(w,y[2]+b,1.6),(a,y[2]+b),(a,y[3])],hole(a*.92,y[1]+b,w-a*.92,y[2]),t=b)
    G['™']=U(mv(G['T'],0,C*.46,.54),mv(G['M'],566*.54+34,C*.46,.54)); G['※']=U(G['×'],*[dot(x-80,y-72,.82) for x,y in((0,m+260),(0,m-275),(-266,m-6),(266,m-6))])
    # &: 고리 둘과 다리 하나
    o1=ring(66,C*.46,446,C+O,130,116); w=484; o2=H.ring(0,-O,w,C*.565); H.almond(226,C*.268,96,84,False).draw(o2.getPen()); G['&']=U(o1,orient(o2),P([(250,C*.56,1),(440,C*.56,1),(706,0,1),(466,0,1)],t=T*.9),P([(430,92,1),(724,296,1),(620,440,1),(330,236,1)],t=T*.8))
    # @: 타원 띠 속에 이 벌의 a. a의 기둥이 꼬리가 되어 테로 감아 올라가고, 테는 아래 오른쪽에서 일찍 끊는다
    y=332; c=475; k=.8; b=G['a'].bounds; x=c-(b[0]+b[2])/2*k; q=96-b[1]*k; r=x+edge(G['a'],(250-q)/k)*k; G['@']=U(band((c,y),(475,452),(334,328),0,289,(c+17,y+9),(0,1)),band((775,250),(175,166),(826-(r+826)/2,60),180,360,((r+826)/2,250),(0,0)),rect(826,248,950,y+11),mv(G['a'],x,q,k))
    # 네모, 세모, 동그라미
    m=352; r=330; bx=lambda r:[(-r,m-r),(r,m-r),(r,m+r),(-r,m+r)]; sq=dict(elbT=(.7,.1),elbB=(.6,.07)); G['■']=P(bx(r),t=T,**sq); G['□']=P(bx(r),hole(-r+122,m-r+122,r-122,m+r-122),t=130,**sq); G['●']=H.ring(-r-20,m-r-14,r+20,m+r+14); G['○']=coin(H,0,m,350,106); G['◎']=U(coin(H,0,m,350,82),coin(H,0,m,206,84))
    tr=lambda r,y:[(-r,y,1.1),(r,y,1.1),(0,y+r*1.78,1.1)]; G['▲']=P(tr(390,m-330),t=T); G['△']=P(tr(400,m-330),[(-178,m-204),(0,m+118),(178,m-204)],t=130)
    dm=lambda r:[(0,m-r,1.1),(r*.9,m,1.1),(0,m+r,1.1),(-r*.9,m,1.1)]; G['◆']=P(dm(410),t=T); G['◇']=P(dm(420),[(0,m-232),(-208,m),(0,m+232),(208,m)],t=130)
    st=lambda R1,R2,t:[(lambda a,r:(r*math.cos(a),m-14+r*math.sin(a),1.1 if i%2==0 else .75))(math.radians(90+36*i),R1 if i%2==0 else R2) for i in range(10)]; ev=dict(low=0,elbT=(.95,.27),elbB=(.95,.27)); G['★']=P(st(436,222,1),t=T,**ev); G['☆']=P(st(450,240,1),[(a[0],a[1]) for a in st(196,112,1)],t=130,**ev)
    for a,b in('▲▼','△▽'): G[b]=G[a].transform(1,0,0,-1,0,2*m)
    G['♥']=P([(0,m-356,1.15),(392,m-50,5),(392,m+314,2),(64,m+314,1.8),(0,m+140,-.3),(-64,m+314,1.8),(-392,m+314,2),(-392,m-50,5)],t=T)
    ar=[(0,m-88,1),(400,m-88),(400,m-270,1.2),(760,m-34,1.1),(760,m+34,1.1),(400,m+270,1.2),(400,m+88),(0,m+88,1)]; G['→']=P(ar,t=176); G['←']=G['→'].transform(-1,0,0,1,0,0); up=[(m-a[1],a[0]-28)+tuple(a[2:]) for a in ar]; G['↑']=P(up,t=176); G['↓']=G['↑'].transform(1,0,0,-1,0,2*m)
    b2=[(0,m,.0),(330,m-262,1.2)]; dbl=[(0,m-34,1.1),(0,m+34,1.1),(330,m+266,1.2),(330,m+84),(570,m+84),(570,m+266,1.2),(900,m+34,1.1),(900,m-34,1.1),(570,m-266,1.2),(570,m-84),(330,m-84),(330,m-266,1.2)]; G['↔']=P(dbl,t=170); G['↕']=P([(m-a[1],a[0]-98)+tuple(a[2:]) for a in dbl],t=170)
    G['⇒']=P([(0,m-140,1),(400,m-140),(400,m-296,1.2),(800,m-34,1.1),(800,m+34,1.1),(400,m+296,1.2),(400,m+140),(0,m+140,1),(0,m+40,1),(560,m,-.3),(0,m-40,1)],t=128); G['⇔']=P([(0,m-34,1.1),(0,m+34,1.1),(356,m+296,1.2),(356,m+140),(604,m+140),(604,m+296,1.2),(960,m+34,1.1),(960,m-34,1.1),(604,m-296,1.2),(604,m-140),(356,m-140),(356,m-296,1.2)],t=128); G['⇔']=op(G['⇔'],H.almond(480,m,248,38,False),PathOp.DIFFERENCE)
    # 낫표, 꺾쇠표, 쉼표: 한글 네모의 위아래에 맞춘다
    lo,hi=H.Y0,H.Y0+H.H; k1=P([(0,hi),(0,hi-470,1),(128,hi-470,1),(128,hi-128),(330,hi-128,1),(330,hi,1)],t=128); k2=U(P([(0,hi),(0,hi-520,1),(98,hi-520,1),(98,hi-98),(404,hi-98,1),(404,hi,1)],t=98),P([(126,hi-126),(126,hi-520,1),(196,hi-520,1),(196,hi-196),(404,hi-196,1),(404,hi-126,1)],t=70))      # 『는 「 둘을 겹쳐 놓은 꼴
    half=lambda p:p.transform(-1,0,0,-1,0,lo+hi); G['「']=k1; G['」']=half(k1); G['『']=k2; G['』']=half(k2); q=P(chev(300,lo,hi,150),t=140); G['〈']=q; q2=P(chev(276,lo,hi,132),t=128); G['《']=U(q2,mv(q2,222))
    G['【']=P([(0,lo),(330,lo,1),(150,(lo+hi)/2,-.3),(330,hi,1),(0,hi)],t=150,elbT=(.6,.1),elbB=(.6,.07)); G['〔']=P([(202,hi+10,1),(0,hi-200,1.7),(0,lo+200,1.7),(202,lo-10,1),(270,lo+58,1),(146,lo+214,.3),(146,hi-214,.3),(270,hi-58,1)],t=134)
    for a,b in('〈〉','《》','【】','〔〕'): G[b]=G[a].transform(-1,0,0,1,0,0)
    G['。']=(ring(0,-70,280,196,84,76),20,240); G['、']=(P([(0,140,1),(84,230,1),(300,0,1),(166,-106,1)],t=180),20,240)
    # ── 다른 나라 글자와 셈 부호. 채움.py가 잘라 붙이면 이음매가 모나는 것만 바람을 넣어 다시 그린다
    e1=h*.92; bt=X+O2; tp=A+O2; m0=-O2+e1+(X+O2*2-3*e1)*.45
    w=596; a=v*.95; m=tp*.5; k=v+62; G['ß']=P([(0,0,1),(v,0,1),(v,tp-h),(w-26-a,tp-h),(w-26-a,m+h*.42),(k,m+h*.42,1),(k,m-h*.42,1),(w-a,m-h*.42),(w-a,h-O2),(k,h-O2,1),(k,-O2,1),(w,-O2,1.7)]+waist(w,w-26,m)+[(w-26,tp,1.7),(0,tp,1.7)],t=h)
    w=650; a=V*.92; b=T*.84; m=C*.5; k=V+60; G['ẞ']=P([(0,0,1),(V,0,1),(V,C+O-b),(w-26-a,C+O-b),(w-26-a,m+b*.42),(k,m+b*.42,1),(k,m-b*.42,1),(w-a,m-b*.42),(w-a,b-O),(k,b-O,1),(k,-O,1),(w,-O,1.7)]+waist(w,w-26,m)+[(w-26,C+O,1.7),(0,C+O,1.7)])
    w=590; y0,y1=C*.17,C*.83; G['Þ']=P([(0,0,1),(V,0,1),(V,y0),(w,y0,1.8),(w,y1,1.8),(V,y1),(V,C,1),(0,C,1)],hole(V,y0+T*.92,w-V*.98,y1-T*.92)); G['þ']=P([(0,A,1),(0,D,1),(v,D,1),(v,0,.9),(560,0,2),(560,X,2),(v,X,.9),(v,A,1)],hb)
    x0=450; x1=x0+V*.94; w=930; xa=300; t_=V*1.02; b0=C*.16; b1=b0+T*.8; b=T*.92; c=C*.5; arms=lambda x,w:[(w,0,1),(w,b,1),(x,b),(x,c-b/2),(w*.96,c-b/2,1),(w*.96,c+b/2,1),(x,c+b/2),(x,C-b),(w*.99,C-b,1),(w*.99,C,1)]
    G['Æ']=P([(0,0,1),(t_,0,1),(t_+xa*b0/C,b0,.35),(x0,b0,.35),(x0,0,1)]+arms(x1,w)+[(xa,C,.8)],[(t_+xa*b1/C,b1),(x0,(x0-t_)*C/xa),(x0,b1)]); x0=V+176; x1=x0+V*.94; G['Œ']=P([(0,C,2.1),(0,0,2.1)]+arms(x1,x1+270),hole(V,T,x0,C-T))
    m1=e1*2+(X-3*e1)*.52; x0=316; x1=x0+v; w=x1+148+v; ear=lambda x0,x1,w:[(w*.97,-O2,1),(w*.97,e1-O2,1),(x1,e1-O2),(x1,m0),(w,m0,1),(w,bt,2),((x0+x1)/2,bt,-10.2)]
    G['æ']=P([(x0,bt-e1),(x0,m1),(0,m1,1.6),(0,-O2,1.6)]+ear(x0,x1,w)+[(24,bt,1),(24,bt-e1,1)],hole(v*.96,e1-O2,x0,m1-e1),hole(x1,m0+e1,w-v,bt-e1),t=h); x0=v+150; x1=x0+v*.95; w=x1+148+v; G['œ']=P([(0,bt,2),(0,-O2,2)]+ear(x0,x1,w),hole(v,h,x0,X-h),hole(x1,m0+e1,w-v,bt-e1),t=h)
    w=540; y=X-h*1.04; G['ŋ']=P([(0,0,1),(v,0,1),(v,y),(w-v,y),(w-v,D+h),(w-v-130,D+h*1.1,1),(w-v-130,D-O2,1),(w,D-O2,1.6),(w,X,1.8),(0,X,.9)]); G['η']=P([(0,0,1),(v,0,1),(v,y),(w-v,y),(w-v,D,1),(w,D,1),(w,X,1.8),(0,X,.9)])
    w=560; G['µ']=G['μ']=P([(0,X,1),(0,D,1),(v,D,1),(v,-O2,.7),(w,-O2,.9),(w,X,1),(w-v,X,1),(w-v,h*1.04),(v,h*1.04),(v,X,1)])
    w=540; b=h*.86; G['α']=P([(0,bt,2),(0,-O2,2),(w+66,-O2,1),(w+66,b,1),(w,b),(w,X-b),(w+66,X-b,1),(w+66,bt,1)],hole(v,h,w-v,X-h),t=h)
    w=560; m=405; a=v*.96; G['β']=P([(0,D,1),(v,D,1),(v,0,.9),(w,0,1.7)]+waist(w,w-30,m)+[(w-30,tp,1.7),(0,tp,1.7)],hole(a,h,w-a,m-h*.44),hole(a,m+h*.44,w-30-a,tp-h),t=h)
    G['γ']=P(Y_(590,D,X,v*.95,X*.2,X*.44),t=h,**ARM)
    y0,y1=49,623; w=640; m=332; q=V*.86; G['∝']=P([(0,y0,1.8),(m,y0+16,-10.44),(w,y0,1),(w,y0+q,1),(m+q*.36,y0+q),(m+q*.36,y1-q),(w,y1-q,1),(w,y1,1),(m,y1-16,-10.44),(0,y1,1.8)],hole(b*.98,y0+q,m-q*.36,y1-q))      # ∞에서 오른쪽 입만 벌린 꼴
    w=560; m1=X*.93; a=28+v*.96; G['δ']=P([(w*.93,tp-h,1),(w*.93,tp,1),(28,tp,1.8),(14,m1-60,-10.36),(0,-O2,1.8),(w,-O2,1.8),(w,m1,1.8),(a,m1),(a,tp-h)],hole(v,h-O2,w-v,m1-h),t=h); G['∂']=P(*[flipx(q,570) for q in six])
    w=670; x=48; a=v*.94; G['π']=P([(0,X,1),(0,X-h,1),(x,X-h),(x,0,1),(x+a,0,1),(x+a,X-h),(w-x-a,X-h),(w-x-a,0,1),(w-x,0,1),(w-x,X-h),(w,X-h,1),(w,X,1)],t=h); w=560; b=h*.94; G['σ']=P([(0,X,2),(0,-O2,2),(w,-O2,2),(w,X-b,.6),(w+96,X-b,1),(w+96,X,1)],hole(v,h-O2,w-v,X-h),t=h)
    w=826; a=v*.96; k=(w-3*a)/2; y=h*1.04; G['ω']=P([(0,X,1),(0,-O2,1.7),(w/2,-O2,-10.24),(w,-O2,1.7),(w,X,1),(w-a,X,1),(w-a,y),(2*a+k,y),(2*a+k,X*.9,1),(a+k,X*.9,1),(a+k,y),(a,y),(a,X,1)])
    def psi(w,y0,y1,yb,yt,a,q,b): c=w/2; return P([(c-a,yb,1),(c+a,yb,1),(c+a,y0),(w,y0,1.7),(w,y1,1),(w-q,y1,1),(w-q,y0+b),(c+a,y0+b),(c+a,yt,1),(c-a,yt,1),(c-a,y0+b),(q,y0+b),(q,y1,1),(0,y1,1),(0,y0,1.7),(c-a,y0)],t=b)
    G['Ψ']=psi(810,C*.22,C,0,C,V*.45,V*.86,T*.9); G['ψ']=psi(750,-O2,X,D,A,v*.45,v*.9,h)
    pi_=lambda y0,y1,w=690:P([(0,y0,1),(V,y0,1),(V,y1-T),(w-V,y1-T),(w-V,y0,1),(w,y0,1),(w,y1,.8),(0,y1,.8)]); G['Π']=pi_(0,C); G['∏']=pi_(-60,C+60,720)
    def sig(y0,y1,w=570,p=196): b=T*.94; c=(y0+y1)/2; return P([(w,y1,1),(0,y1,.8),(0,y1-b*1.1,.8),(p,c,-.3),(0,y0+b*1.1,.8),(0,y0,.8),(w,y0,1),(w,y0+b,1),(V*.98,y0+b),(p+V*1.06,c,1.2),(V*.98,y1-b),(w,y1-b,1)])
    G['Σ']=sig(0,C); G['∑']=sig(-60,C+60,610,214); w=740; G['Δ']=G['∆']=P([(0,0,1),(w,0,1),(w/2+40,C+30,1.1),(w/2-40,C+30,1.1)],[(V*1.02,T*.9),(w/2,C*.64),(w-V*1.02,T*.9)],box=(0,0,w,C)); G['∇']=G['Δ'].transform(1,0,0,-1,0,C)
    w=704; b=T*.9; x=V+58; G['Ω']=G['Ω']=P([(10,0,1),(x,0,1),(x,b*1.05,.8),(V*.98,C*.42,.35),(V*.98,C+O-T),(w-V*.98,C+O-T),(w-V*.98,C*.42,.35),(w-x,b*1.05,.8),(w-x,0,1),(w-10,0,1),(w-10,b,1),(w-104,b,.5),(w,C*.36,1.7),(w,C+O,2.1),(0,C+O,2.1),(0,C*.36,1.7),(104,b,.5),(10,b,1)])
    G['√']=P([(140,0,.8),(318,0,.8),(520,C-112),(850,C-112,1),(850,C+36,1),(396,C+36,.8),(232,C*.36,-.3),(166,C*.6,1),(0,C*.49,1)],t=150); w=486; x=150; t_=186; b=146; G['∫']=P([(w,C+80-b,1),(w,C+80,1),(x,C+80,1.7),(x,-150+b),(0,-150+b,1),(0,-150,1),(x+t_,-150,1.7),(x+t_,C+80-b)],t=132)
    w=500; b=h*1.04; G['ς']=P(roll(w,X+O2,b,w*.6,14)+[(0,X+O2,2.1),(0,-O2,1.8),(w-v*.94,-O2),(w-v*.94,D+16,1),(w,D+16,1),(w,h-O2,1.4),(v,h-O2),(v,X+O2-b)],t=h); w=566; m1=tp/2; q=h*.42; G['θ']=P([(0,-O2,2),(w,-O2,2),(w,tp,2),(0,tp,2)],hole(v,h-O2,w-v,m1-q),hole(v,m1+q,w-v,tp-h),t=h)
    w=510; m=tp*0.54; q=h*0.44; G['ξ']=P([(w*0.93,tp-h,1),(w*0.93,tp,1),(24,tp,1.7)]+waist(0,24,m)+[(0,-O2,1.8),(w-v*.88,-O2),(w-v*.88,D+16,1),(w,D+16,1),(w,h-O2,1.4),(v,h-O2),(v,m-q),(w*0.82,m-q,1),(w*0.82,m+q,1),(v+16,m+q),(v+16,tp-h)],t=h)
    w=490; G['ζ']=P([(36,tp,1),(36,tp-h,1),(w-v*1.2,tp-h),(0,X*.52,1.5),(0,-O2,1.8),(w-v*.88,-O2),(w-v*.88,D+16,1),(w,D+16,1),(w,h-O2,1.4),(v,h-O2),(v*1.02,X*.5),(w,tp-h*.8,1),(w,tp,.8)],t=h)
    w=692; a=V*.92; G['Ŋ']=P([(0,0,1),(a,0,1),(a,C*.58),(w-a,D+h*1.06),(w-a-140,D+h*1.1,1),(w-a-140,D-O2,1),(w,D-O2,1.6),(w,C,1),(w-a,C,1),(w-a,C*.42),(a*1.02,C,.6),(0,C,.8)]); G['Ð']=G['Đ']=U(G['D'],bar(-78,C*.5-56,262,C*.5+56)); ln_=lambda a,b,*W:brush([(a,lerp(a,b,1/3),lerp(a,b,2/3),b)],W); G['ð']=U(P([(560,-O2,1.9),(560,660,2.6),(130,830,1),(66,714,1),(344,512),(0,512,1.9),(0,-O2,1.9)],hole(v,h-O2,560-v,512-h),t=h),ln_((262,706),(478,816),84,106,78))
    # Ø ø: 빗금은 속공간을 막지 않을 만큼 가늘게 지나가고 바깥 끝은 짧게
    w=706; G['Ø']=U(ring(0,-O,w,C+O,V*.86,T*.92,.3),ln_((146,2),(w-146,C-2),70,86,90,86,70)); w=584; G['ø']=U(ring(0,-O2,w,X+O2,v*.84,h*.88,.3),ln_((122,-6),(w-122,X+6),62,76,80,76,62))
    def phi(w,y0,y1,yb,yt,a,q,b): c=w/2; return P([(c-a,yb,1),(c+a,yb,1),(c+a,y0),(w,y0,2),(w,y1,2),(c+a,y1),(c+a,yt,1),(c-a,yt,1),(c-a,y1),(0,y1,2),(0,y0,2),(c-a,y0)],hole(q,y0+b,c-a,y1-b),hole(c+a,y0+b,w-q,y1-b),t=b)
    G['Φ']=phi(840,C*.13,C*.87,0,C,V*.45,V*.88,T*.82); G['φ']=phi(760,-O2,bt,D,A,v*.45,v*.92,h*.94); m=352; b=134; w=480; a=V*.86
    G['∈']=P([(w,m+280-b,1),(w,m+280,1),(0,m+280,2.1),(0,m-280,2.1),(w,m-280,1),(w,m-280+b,1),(a,m-280+b),(a,m-b/2),(w*.96,m-b/2,1),(w*.96,m+b/2,1),(a,m+b/2),(a,m+280-b)],t=b); G['∋']=G['∈'].transform(-1,0,0,1,0,0)
    c=150+186/2; r=232; k=92; G['∮']=U(G['∫'],P([(c-r,m-160,2),(c+r,m-160,2),(c+r,m+160,2),(c-r,m+160,2)],hole(c-r+k,m-160+k*.9,c+r-k,m+160-k*.9),t=100)); w=520; G['¬']=P([(0,m+76,1),(0,m-66,1),(w-146,m-66),(w-146,m-270,1),(w,m-270,1),(w,m+76,.7)],t=142),16,-8; G['∠']=P([(0,56,1.25),(640,56,1),(640,196,1),(262,196,-.3),(582,566,1),(474,662,1)],t=140),22,22; q=P(chev(340,m-246,m+246,146),t=146); G['≪']=U(q,mv(q,300)); G['≫']=G['≪'].transform(-1,0,0,1,0,0); G['⌒']=brush([((0,220),(130,520),(490,520),(620,220))],(66,142,166,142,66))
    sl=P([(0,-20,1),(128,-20,1),(424,C+20,1),(296,C+20,1)],t=120)
    for a,c in('©','C'),('®','R'): G[a]=ringed(H,seated(H,G[c][0] if isinstance(G[c],tuple) else G[c],.6))
    return G if not isinstance(H,Shine) else {c:(gloss(v[0]),*v[1:]) if isinstance(v,tuple) else gloss(v) for c,v in G.items()}

def puffs(Q,t=150,**k):
    """바깥 하나와 구멍들. 도는 방향은 여기서 맞춘다"""
    ar=lambda q:sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(q,q[1:]+q[:1])); k.setdefault('rnd',.34); return puff([q if (ar(q)>0)==(i==0) else q[::-1] for i,q in enumerate(Q)],t,**k)
def pictures(H,L,A):
    """그림 글자. 모두 부푼 덩이와 주름으로만 그린다. A: 한글 칸의 너비"""
    c,m=A/2,350; X={}; U=lambda *a:union(list(a)); mv=lambda p,x,y=0,z=1:p.transform(z,0,0,z,x,y); fl=lambda q:[(A-a[0],)+tuple(a[1:]) for a in q][::-1]; B=lambda x0,y0,x1,y1,t=None:puffs([box4(x0,y0,x1,y1)],t or min(x1-x0,y1-y0)); cut=lambda p,*q:[p:=op(p,x,PathOp.DIFFERENCE) for x in q][-1]
    def rot_(p,a,z): r,i=math.cos(math.radians(a)),math.sin(math.radians(a)); return p.transform(r,i,-i,r,z[0]-z[0]*r+z[1]*i,z[1]-z[0]*i-z[1]*r)
    # 전화
    hs=puffs([[(40,462,1),(278,462,1),(278,574,.8),(A-278,574,.8),(A-278,462,1),(A-40,462,1),(A-40,762,1.5),(40,762,1.5)]],170); q=[(66,-62,1.1),(A-66,-62,1.1),(A-176,300,.9),(A-312,300),(A-312,540,1),(312,540,1),(312,300),(176,300,.9)]
    q=[(70,-62,1.2),(A-70,-62,1.2),(A-150,330,1.4),(A-310,536,1),(310,536,1),(150,330,1.4)]; body=puffs([q],170); dial=eye(c,176,136,14); X['☎']=U(hs,cut(body,dial),H.ring(c-66,110,c+66,242))
    X['☏']=U(hs,cut(body,puffs([[(168,30,1),(A-168,30,1),(A-236,316,1.2),(A-352,452,1),(352,452,1),(236,316,1.2)]],90)),coin(H,c,186,118,64))
    # 체크
    def check(x0,y0,x1,y1,x2,y2,t): return puffs([[(x0-t*.36,y0-t*.32,1),(x1+t*.1,y1-t*.66,1.35),(x2+t*.38,y2-t*.3,1),(x2-t*.42,y2+t*.34,1),(x1+t*.02,y1+t*.52,-.3),(x0+t*.4,y0+t*.38,1)]],t)
    X['✓']=check(150,300,360,90,A-140,640,150); X['✔']=check(150,310,370,110,A-150,620,230)
    bx=[(74,-40,.8),(A-74,-40,.8),(A-74,740,.8),(74,740,.8)]; box=cut(puffs([bx],150,elbT=(.7,.1),elbB=(.6,.07)),puffs([hole(196,82,A-196,618)[::-1]],120)); ck=check(250,360,430,190,A-90,760,150)
    X['☑']=U(cut(box,check(250,360,430,190,A-90,760,210)),ck)
    # 온천
    def steam(x,y0,y1,a,t):
        """김 한 줄기: ㅇ의 겉꼴을 길게 뽑아 S로 휜 것"""
        L=y1-y0; return bend(H.ring(x-t/2,y0,x+t/2,y1),lambda y:a*math.sin(2*math.pi*(y1-y)/L))
    X['♨']=U(band((c,250),(A*.45,322),(A*.45-74,150),178,362,(c,274)),steam(c-196,226,640,62,128),steam(c,196,770,70,136),steam(c+196,226,640,62,128))
    # 음표
    head=lambda x,y,k=1:rot_(H.ring(x-172*k,y-126*k,x+172*k,y+126*k),22,(x,y)); stem=lambda x,y0,y1,t=128:B(x-t/2,y0,x+t/2,y1)
    fl_=lambda x,y:brush([((x+16,y-66),(x+176,y-90),(x+274,y-250),(x+190,y-470))],(116,150,124,60))
    X['♩']=U(head(c-46,72,1.08),stem(c+66,96,790)); X['♪']=U(head(c-136,72,1.08),stem(c-24,96,760),fl_(c-24,790))
    duo=lambda y,*I:U(head(c-250,44,1),head(c+192,96,1),puffs([[(c-218,60,1),(c-94,60,1),(c-94,y),(c+236,y+54),(c+236,112,1),(c+360,112,1),(c+360,836,.8),(c-218,746,.8)],*I],126))
    X['♬']=duo(396,[(c-94,540),(c-94,618),(c+236,672),(c+236,594)]); X['♫']=duo(588)
    # 편지
    X['✉']=U(puffs([[(40,40,.8),(A-40,40,.8),(A-40,560,.7),(c,250,-.3),(40,560,.7)]],150),puffs([[(78,664,.8),(c,316,1.3),(A-78,664,.8)]],130))
    # 손
    hand=U(puffs([[(196,70,1.2),(470,70,1.2),(470,600,1.2),(196,600,1.2)]],170),B(300,452,A-26,614),*[B(330,452-122*(i+1)-2*i,640-18*i,452-122*i-2*i+6) for i in range(3)],brush([((250,500),(300,590),(410,640),(520,718))],(150,158,148,118)),B(30,62,160,622)); X['☞']=hand; X['☜']=orient(hand.transform(-1,0,0,1,A,0))
    # 카드 무늬, 내림표
    ht=mv(L['♥'][0] if isinstance(L['♥'],tuple) else L['♥'],c); in_=lambda p,k,dy=0:(lambda b:p.transform(k,0,0,k,(b[0]+b[2])/2*(1-k),(b[1]+b[3])/2*(1-k)+dy))(p.bounds); foot=puffs([[(c-168,-80,1.2),(c+168,-80,1.2),(c+40,330,1),(c-40,330,1)]],120)
    X['♡']=cut(ht,in_(ht,.64,-6)); b=ht.bounds; sp=orient(ht.transform(.96,0,0,-.96,c*.04,(b[1]+b[3])*.96/2+430)); X['♠']=U(sp,foot); X['♤']=cut(U(sp,foot),in_(sp,.62,14))
    ball=lambda r:[H.ring(x-r,y-r,x+r,y+r) for x,y in((c,556),(c-200,262),(c+200,262))]; X['♣']=U(*ball(196),B(c-120,200,c+120,460),foot); X['♧']=cut(U(*ball(196),B(c-110,190,c+110,470),foot),*ball(104))
    X['♭']=puffs([[(c-164,-40,.5),(c+168,210,1.7),(c+168,440,1.7),(c-54,440,.6),(c-54,800,1),(c-164,800,1)],[(c-54,118,.3),(c-54,330,.6),(c+52,330,.6),(c+52,226,.6)]],110)
    # 남녀
    rg=lambda x,y,r=226,t=112:coin(H,x,y,r,t); X['♀']=U(rg(c,m+176),B(c-58,m-452,c+58,m-30),B(c-176,m-318,c+176,m-206)); r=(c-74,m-96); u=math.sqrt(.5); X['♂']=U(rg(*r),rot_(B(r[0]+190,r[1]-56,r[0]+560,r[1]+56),45,r),puffs([[(c+30,m+418,1),(c+30,m+306,1),(c+238,m+306),(c+238,m+98,1),(c+350,m+98,1),(c+350,m+418,.6)]],112))
    return X
def seated(H,p,hm=.64,z=42):
    """글자를 동그라미에 들어가는 가장 큰 크기로 앉힌다. 다만 높이는 속의 hm배까지"""
    cx,m,R,t=H.ADV/2,350,H.ADV*.45,122; b=p.bounds; c=((b[0]+b[2])/2,(b[1]+b[3])/2); f=max(math.dist(c,q) for k in p.contours for q in flatten(k)); k=min((R-t-z)/f,hm*2*(R-t)/(b[3]-b[1])); return p.transform(k,0,0,k,cx-c[0]*k,m-4-c[1]*k)
def ringed(H,p):
    o=coin(H,H.ADV/2,350,H.ADV*.45,122); p.draw(o.getPen()); return o
def extra(H):
    """한글 칸에 그대로 앉히는 글자: 동그라미 속 글자"""
    L=latin(H); g=lambda c:L[c][0] if isinstance(L[c],tuple) else L[c]; A=H.ADV; cx,m=A/2,350; R,t=A*.45,122; X={}; K_=type(H)()
    def word(s,gap=64):
        o=Path(); x=0
        for c in s: p=g(c); b=p.bounds; p.transform(1,0,0,1,x-b[0],0).draw(o.getPen()); x+=b[2]-b[0]+gap
        return o
    seat=lambda p,hm=.64,z=42: seated(H,p,hm,z)
    def put(c,p): X[c]=ringed(H,p)
    def fam(ps,q=1,hm=.64,z=42):
        """한 식구를 한 크기로 앉힌다. 가장 넓은 글자가 고리에 맞는 배율을 모두에게 쓴다. q: 세로로 더 키우는 몫"""
        B=[p.bounds for p in ps]; C=[((b[0]+b[2])/2,(b[1]+b[3])/2) for b in B]; f=max(math.hypot(x-c[0],(y-c[1])*q) for p,c in zip(ps,C) for k in p.contours for x,y in flatten(k)); k=min((R-t-z)/f,hm*2*(R-t)/max(b[3]-b[1] for b in B)/q)
        return [p.transform(k,0,0,k*q,cx-c[0]*k,m-4-c[1]*k*q) for p,c in zip(ps,C)]
    for i,p in enumerate(fam([g(str(i)) for i in range(10)])+fam([word(str(i),52) for i in range(10,21)],1.22)):
        put(chr(0x245F+i) if i else '⓪',p)
        if i<11: X[chr(0x2775+i) if i else '⓿']=op(H.ring(cx-R,m-R,cx+R,m+R),p,PathOp.DIFFERENCE)
    for i in range(26): put(chr(0x24B6+i),seat(g(chr(65+i)),.6)); put(chr(0x24D0+i),seat(g(chr(97+i)),.68 if chr(97+i) in 'bdfghijklpqty' else .54))
    for i,(a,c) in enumerate(zip('ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ','가나다라마바사아자차카타파하')): put(chr(0x3260+i),seat(K_.alone(a),.6)); put(chr(0x326E+i),seat(K_.syl(*dc(c)),.68))
    put('℗',seat(g('P'),.6))
    y0,ap,x0=-16,1034,cx-455.0; s_=(cx-x0)/(ap-y0); y=y0+156; x=x0+s_*156+254; X['ㅿ']=puffs([[(x0,y0,1.5),(2*cx-x0,y0,1.5),(cx,ap,2.4)],[(x,y,0.8),(2*cx-x,y,0.8),(cx,y+(cx-x)/s_,0.6)]],150,RB=520,sag=(.45,.12,.45))      # 세모 하나를 통째로 부풀린다
    def mark(a=58,gp=44,ln=R*0.52,k=0.58):
        """케이에스 마크. 고리를 위아래 두 갈고리로 끊고 끝을 둥글게 막는다. 위 갈고리는 왼쪽 팔이 되고, 아래 것은 그것을 반 바퀴 돌린 것이다. a: 팔의 반 굵기, gp: 틈, ln: 가운데에서 팔 끝까지"""
        q=eye(cx,m,R-t,t*.13); at=lambda d,r:(cx+r*math.cos(math.radians(d)),m+r*math.sin(math.radians(d))); d0=math.degrees(math.asin((a+gp+t/2)/(R-t/2))); u=sub(at(d0,1),(cx,m)); f=[z for c in q.contours for z in flatten(c)]; i=min(f,key=lambda z:abs(cross(u,sub(z,(cx,m))))+(1e9 if z[0]<cx else 0)); r=(R-math.dist(i,(cx,m)))/2
        w=Path(); G=w.getPen(); G.moveTo((cx,m)); [G.lineTo(at(d0+(180-d0)*i/8,R*1.4)) for i in range(9)]; G.closePath(); l,e=cx-R,cx-ln; p=Path(); G=p.getPen(); G.moveTo((l,m)); G.curveTo((l,m-a*.66),(l+a*.4,m-a),(l+a*1.25,m-a*1.02)); G.curveTo((l+a*1.9,m-a*1.04),(e-a*.36,m-a*1.04),(e-a*.1,m-a*.7)); G.curveTo((e+a*.04,m-a*.44),(e+a*.04,m+a*.36),(e-a*.12,m+a*.66)); G.curveTo((e-a*.34,m+a*1.04),(e-a*.9,m+a*1.04),(l+t*.6,m+a*.98)); G.lineTo((l+t*.6,m)); G.closePath()
        h=union([minus(clip(ell(cx,m,R,R),orient(w)),orient(q)),ell(*at(d0,R-r),r,r),orient(p)]); K=g('K'); b=K.bounds; return union([h,h.transform(-1,0,0,-1,2*cx,2*m),K.transform(k,0,0,k*1.0,cx+12-(b[0]+b[2])/2*k,m-(b[1]+b[3])/2*k*1.0)])
    X['㉿']=mark()
    X.update(pictures(H,L,A)); return X

def accent(H):
    """악센트. 획의 절반 넘는 굵기(140 안팎)로 통통하게. 높이는 150 안쪽이라 대문자 위에서도 줄을 넘지 않는다"""
    g=puffs([[(0,0,1),(130,0,1),(264,152,1),(76,152,1)]],140); fx=lambda p:orient(p.transform(-1,0,0,1,0,0)); mv=lambda p,x:p.transform(1,0,0,1,x,0); dot=lambda x,w=152,h=134:puffs([box4(x,0,x+w,h)],h); hat=puffs([H.legs(0,0,344,160,124)],124); n=puffs([[(0,0,1),(112,0,1),(216,152,1),(66,152,1)]],120)
    wave=brush([((0,6),(52,96),(112,92),(168,46)),((168,46),(224,0),(284,-4),(336,86))],(76,118,122,118,76)); cup=brush([((0,96),(24,-14),(236,-14),(260,96))],(74,112,118,112,74))
    return {'´':g,'`':fx(g),'˝':union([n,mv(n,196)]),'ˆ':hat,'ˇ':orient(hat.transform(1,0,0,-1,0,0)),'˜':wave,'˘':cup,'¨':union([dot(0),dot(198)]),'˙':dot(0,176,140),'¯':puffs([box4(0,0,356,112)],112),'˚':coin(H,0,0,102,64,4)}

# ───── 둘째 벌 시험: 조각마다 왼쪽 위에 길쭉한 흰 반짝임. 굽지 않고 그림만 남겼다. 그리는 법: make.small(4,글줄,m=f4,H=f4.Shine())
def gloss(p,wd=.2,off=.27,ln=1.45,thin=80,step=6):
    """조각마다 왼쪽 위에 둘레를 따라 누운 아몬드 하나를 하얗게 판다. 서 있는 조각은 왼쪽 옆, 누운 조각은 윗면, 둥근 조각은 왼쪽 위 어깨. thin보다 얇은 조각은 그대로 둔다"""
    F=[flatten(c) for c in p.contours]; E=[(a,b,math.dist(a,b),unit(sub(b,a))) for f in F for a,b in zip(f,f[1:]+f[:1]) if a!=b]; r=p
    def ray(q,n):      # 점 q에서 안쪽 n으로 가서 처음 만나는 둘레까지
        m=1e9
        for a,b,L,u in E:
            k=cross(n,u)
            if abs(k)>1e-6:
                w=sub(a,q); t=cross(w,u)/k
                if 4<t<m and -.01<=cross(w,n)/k<=L+.01: m=t
        return m
    def near(q): return min(math.hypot(q[0]-a[0]-u[0]*t,q[1]-a[1]-u[1]*t) for a,b,L,u in E for t in(max(0,min(L,(q[0]-a[0])*u[0]+(q[1]-a[1])*u[1])),))
    for f in F:
        if area(f)<=0: continue
        L=[0]
        for a,b in zip(f,f[1:]+f[:1]): L.append(L[-1]+math.dist(a,b))
        N=max(24,int(L[-1]/step)); st=L[-1]/N; Q=[]; j=0
        for i in range(N):
            while L[j+1]<st*i: j+=1
            Q.append(lerp(f[j],f[(j+1)%len(f)],(st*i-L[j])/max(1e-9,L[j+1]-L[j])))
        d=[unit(sub(Q[(i+2)%N],Q[i-2])) for i in range(N)]; n=[(-v[1],v[0]) for v in d]; X=[a[0] for a in f]; Y=[a[1] for a in f]; W,H_=max(X)-min(X),max(Y)-min(Y)
        o=max(range(N),key=lambda i:Q[i][1]*1.2-Q[i][0]); I=lambda s:(o+int(round(s/st)))%N
        def run(sg,ax,k=.74):
            """왼쪽 위 귀에서 sg쪽으로 가며 ax 방향으로 흐르는 토막. (처음, 끝, 그 자리의 굵기)"""
            s,q,t=0,None,0
            while s<900:
                v=d[I(sg*s)]; ok=sg*(v[0]*ax[0]+v[1]*ax[1])>k
                if ok and q is None: q=s
                if q is None and s>150 or q is not None and not ok: break
                s+=st*2
            if q is None or s-q<st*3: return 0,0,0
            t=min(230,sorted(ray(Q[I(sg*(q+(s-q)*x))],n[I(sg*(q+(s-q)*x))]) for x in(.15,.35,.55))[1]); e=q
            while e<s and near(add(Q[I(sg*e)],n[I(sg*e)],off*t))>off*t*.86: e+=st*2
            return q,e,t
        a0,a1,ta=run(1,(0,-1)); b0,b1,tb=run(-1,(1,0)); la,lb=a1-a0,b1-b0
        tc=min(230,ray(Q[o],n[o])); w0=I(-tc*.5); w1=I(tc*.5); bow=abs(math.degrees(math.atan2(cross(d[w0],d[w1]),d[w0][0]*d[w1][0]+d[w0][1]*d[w1][1])))
        def free(sg,mx):      # 어깨에서 sg쪽으로 막힘 없이 갈 수 있는 길이
            s=0
            while s<mx and near(add(Q[I(sg*(s+st))],n[I(sg*(s+st))],off*tc))>off*tc*.86: s+=st
            return min(s,mx)
        fr=(free(-1,tc*ln*.56),free(1,tc*ln*.44)) if bow<52 and tc>=thin else (0,0)
        if sum(fr)>tc*.62: T=tc; s0,s1=-fr[0],fr[1]      # 둥근 조각
        elif ta>=thin and la>=ta*.85 and (la>lb*(.8 if H_>W*1.1 else 2.2 if W>H_*1.15 else 1.1) or tb<thin): T=ta; s0=a0+la*.06; s1=min(s0+ln*T,a0+la*.9)      # 선 조각
        elif tb>=thin and lb>=tb*.36: T=min(tb,lb*1.1); s1=-(b0+lb*.06); s0=max(s1-ln*T,-(b0+lb*.9))      # 누운 조각
        else: continue
        A,M,B=(add(Q[I(s)],n[I(s)],off*T) for s in(s0,(s0+s1)/2,s1)); D=math.dist(A,B)
        if D<thin*.42: continue
        v=unit(sub(B,A)); u=(-v[1],v[0]); m=sub(M,lerp(A,B,.5)); m=m[0]*u[0]+m[1]*u[1]; c=add(lerp(A,B,.5),u,2*max(-.13*D,min(.13*D,m))); e=min(wd*T,D*.24); q=Path(); G=q.getPen(); G.moveTo(A)
        for k,z in((1,B),(-1,A)): h=add(c,u,k*e); y=A if k>0 else B; G.curveTo(lerp(y,h,.62),lerp(z,h,.62),z)
        G.closePath(); r=minus(r,orient(q))
    return r
class Shine(Puff):
    """바람떡체의 뼈대와 굵기에 반짝임만 더한 벌"""
    def syl(s,*a): return gloss(super().syl(*a))
    def alone(s,*a): return gloss(super().alone(*a))
