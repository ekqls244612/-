import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import cm
import numpy as np
from adjustText import adjust_text

plt.rcParams['font.family']='Malgun Gothic'
plt.rcParams['axes.unicode_minus']=False

months=['202501','202502','202503','202504','202505','202506','202507','202508','202509','202510','202511','202512','202601','202602','202603','202604','202605','202606']
files={f'{m[2:4]}/{int(m[4:6])}':f'data/설비별부하율_{m}.xls' for m in months}
files['26/7']='data/설비별부하율_20260726.xls'

def read_any(f):
    try:
        return pd.read_excel(f,header=2,engine='xlrd')
    except Exception:
        return pd.read_html(f,header=2)[0]

data={}
for m,f in files.items():
    df=read_any(f).iloc[:,1:]
    equip=df.iloc[:,0].astype(str).str.strip()
    mask=equip.str.startswith('TF')
    data[m]=pd.Series(df.iloc[:,8][mask].values,index=equip[mask].values)

result=pd.DataFrame(data).mean(axis=1)

월별=pd.DataFrame(data)
변동계수=(월별.std(axis=1)/월별.mean(axis=1)).sort_values(ascending=False)
변동큰설비=변동계수.head(10).index

print("\n=== 부하율 변동 큰 설비 (변동계수 상위 10) ===")
for e in 변동큰설비:
    월값=월별.loc[e].dropna()
    print(f"\n[{e}] 변동계수 {변동계수[e]:.2f}  평균 {월값.mean():.1f}")
    for m,v in 월값.items():
        print(f"  {m}: {v:.1f}")

df=pd.read_csv("data/전처리완료2.csv",encoding="utf-8-sig",low_memory=False)
전체분=df.groupby("설비")[["가동분","정지분"]].sum().sum(axis=1)
계획비가동률=(df[(df["구분"]=="정지")&(df["중분류"]=="계획정지")].groupby("설비")["정지분"].sum()/전체분*100).dropna()
대상=계획비가동률[계획비가동률>=50].index

print("\n계획정지 비가동률 50%↑ & 평균부하율 50%↑ 설비")
print(result[result.index.isin(대상)&(result>=50)])

print("\n계획정지 비가동률 50%↑ & 평균부하율 50%↓ 설비")
print(result[result.index.isin(대상)&(result<50)])

import os
os.makedirs('output',exist_ok=True)
최근months=['26/4','26/5','26/6','26/7']
엑셀=월별.copy()
엑셀['전체평균부하율']=월별.mean(axis=1)
엑셀['26/4~7평균부하율']=월별[최근months].mean(axis=1)
엑셀['계획정지_비가동률']=계획비가동률
엑셀.to_excel('output/설비별평균부하율.xlsx')

order={
    "생산1팀":["TF03","TF85","TF83","TF06","TF105","TF95","TF98","TF71","TF09","TF01","TF101","TF84","TF05","TF64","TF103","TF86","TF10","TF73","TF02","TF63","TF93","TF04","TF97","TF91","TF66","TF07","TF74","TF89"],
    "생산2팀":["TF77","TF21","TF65","TF87","TF104","TF75","TF70","TF94","TF26","TF96","TF72","TF22","TF109","TF81","TF88","TF17","TF82","TF67","TF68","TF24","TF20","TF14","TF61","TF102","TF107","TF106","TF15","TF99","TF69","TF33","TF18","TF62","TF90"]
}
tab_colors=plt.get_cmap('tab10').colors
for i,(team,eqs) in enumerate(order.items()):
    vals=[result.get(e,0) for e in eqs]
    plt.figure(figsize=(18,4))
    plt.bar(eqs,vals,color=tab_colors[i])
    plt.axhline(80,color='red',linestyle='--')
    plt.title(f"{team} 설비별 평균 부하율",fontsize=20,fontweight='bold')
    plt.xlabel("설비",fontsize=13)
    plt.ylabel("평균 부하율(%)",fontsize=13)
    plt.xticks(rotation=45,fontsize=11)
    plt.yticks(fontsize=13)
    plt.xlim(-0.5,len(eqs)-0.5)
    plt.tight_layout()
    plt.savefig(f'부하율_{team}.png',dpi=150)
    plt.show()

소분류_순서 = ["1시프트", "생관요청", "식사", "설비지원", "인원결원", "해외파견", "계획없음(TF77)", "계획년차"]
소분류_color = {c: cm.tab10(i) for i, c in enumerate(소분류_순서)}

for target in [["TF64","TF83","TF95","TF104"],["TF77","TF21","TF03","TF85","TF65","TF105","TF09","TF98","TF05"]]:
    jehoek = df[(df["구분"] == "정지") & (df["중분류"] == "계획정지") & (df["설비"].isin(target))]
    sub = jehoek.groupby(["설비", "소분류"])["정지분"].sum().unstack(fill_value=0).reindex(index=target, columns=소분류_순서, fill_value=0)
    sub = sub.div(전체분.reindex(target), axis=0) * 100
    전체계획정지비율 = jehoek.groupby("설비")["정지분"].sum().reindex(target, fill_value=0) / 전체분.reindex(target) * 100
    sub["기타"] = 전체계획정지비율 - sub.sum(axis=1)

    plt.figure(figsize=(max(8,len(target)*1.2), 5))
    bottom = np.zeros(len(sub))
    for col in 소분류_순서:
        plt.bar(sub.index, sub[col], bottom=bottom, label=col, color=소분류_color[col])
        bottom += sub[col].values
    plt.bar(sub.index, sub["기타"], bottom=bottom, label="기타", color="lightgray")
    plt.title("설비별 계획정지 비가동률", fontsize=20, fontweight="bold")
    plt.xlabel("설비", fontsize=13)
    plt.ylabel("비가동률(%)", fontsize=13)
    plt.xticks(rotation=45, fontsize=11)
    plt.yticks(fontsize=13)
    plt.xlim(-0.5, len(sub) - 0.5)
    plt.legend(title="소분류", fontsize=11, title_fontsize=12, bbox_to_anchor=(1.01, 1), loc="upper left")
    plt.tight_layout()
    plt.show()

    plt.figure(figsize=(max(8,len(target)*1.2), 5))
    plt.bar(target, [result.get(e, 0) for e in target], color=tab_colors[0])
    plt.title("설비별 평균 부하율", fontsize=20, fontweight="bold")
    plt.xlabel("설비", fontsize=13)
    plt.ylabel("평균 부하율(%)", fontsize=13)
    plt.xticks(rotation=45, fontsize=11)
    plt.yticks(fontsize=13)
    plt.xlim(-0.5, len(target) - 0.5)
    plt.axhline(50, color='orange', linestyle='--')
    plt.tight_layout()
    plt.show()

그룹={
    "물량부족 설비":["TF77","TF21","TF03","TF85","TF65","TF105","TF09","TF98","TF05"],
    "인원부족 설비":["TF95","TF104","TF64","TF83"],
    "저활용 설비": ["TF10", "TF22", "TF01", "TF06", "TF73"]
}
for team,eqs in 그룹.items():
    부하=[result.get(e,0) for e in eqs]
    비가동=[계획비가동률.get(e,0) for e in eqs]
    x=np.arange(len(eqs))
    fig,ax1=plt.subplots(figsize=(16,3.5 if team=="물량부족 설비" else 4.5))
    ax2=ax1.twinx()
    ax1.bar(x-0.2,부하,0.4,color=tab_colors[0],label='평균 부하율')
    ax2.bar(x+0.2,비가동,0.4,color='tab:orange',label='계획정지 비가동률')
    ax1.set_title(f"{team} 평균 부하율 및 계획정지 비가동률",fontsize=16,fontweight='bold')
    ax1.set_ylabel("평균 부하율(%)",fontsize=13)
    ax2.set_ylabel("계획정지 비가동률(%)",fontsize=13)
    ax1.set_xticks(x)
    ax1.set_xticklabels(eqs,fontsize=11)
    ax1.set_xlim(-0.5,len(eqs)-0.5)
    ax1.set_ylim(0, 100)
    ax2.set_ylim(0, 100)
    ax1.tick_params(axis='y', labelsize=11)
    ax2.tick_params(axis='y', labelsize=11)
    lines1,labels1=ax1.get_legend_handles_labels()
    lines2,labels2=ax2.get_legend_handles_labels()
    ax2.legend(lines1+lines2,labels1+labels2,loc='upper right',fontsize=11)
    plt.tight_layout()
    plt.show()

xy=pd.DataFrame({'부하율':월별[최근months].mean(axis=1),'비가동률':계획비가동률}).dropna()
def 분류(r):
    if r['비가동률']>=50: return '인원부족 설비' if r['부하율']>=50 else '물량부족 설비'
    return '저활용 설비' if r['부하율']<50 else '정상 설비'
xy['구분']=xy.apply(분류,axis=1)
색={'인원부족 설비':'red','물량부족 설비':'royalblue','저활용 설비':'dimgray','정상 설비':'lightgray'}
plt.figure(figsize=(13,6))
texts=[]
texts2=[]
for g,c in 색.items():
    d=xy[xy['구분']==g]
    plt.scatter(d['부하율'],d['비가동률'],color=c,label=g,s=70)
    if g in ('인원부족 설비','물량부족 설비'):
        for e in d.index:
            texts.append(plt.text(d.loc[e,'부하율'],d.loc[e,'비가동률'],e,fontsize=11,ha='center'))
    if g == '저활용 설비':
        for e in d.index:
            texts2.append(plt.text(d.loc[e, '부하율'], d.loc[e, '비가동률'], e, fontsize=11, ha='center', va='top'))
adjust_text(texts,only_move={'text':'y+'})
adjust_text(texts2,only_move={'text':'y-'})
plt.axhline(50,color='gray',linestyle='--')
plt.axvline(50,color='gray',linestyle='--')
plt.title("설비별 평균 부하율∙계획정지 비가동률 분포",fontsize=16,fontweight='bold')
plt.xlabel("평균 부하율(%)",fontsize=13)
plt.ylabel("계획정지 비가동률(%)",fontsize=13)
plt.xticks(fontsize=11)
plt.yticks(fontsize=11)
ax=plt.gca()
xmin,xmax=ax.get_xlim();ymin,ymax=ax.get_ylim()
ax.fill_between([50,xmax],50,ymax,color='pink',alpha=0.2,zorder=0)
ax.fill_between([xmin,50],50,ymax,color='skyblue',alpha=0.2,zorder=0)
ax.fill_between([xmin,50],ymin,50,color='whitesmoke',zorder=0)
ax.set_xlim(xmin,xmax);ax.set_ylim(ymin,ymax)
plt.tight_layout()
plt.show()

import os
os.makedirs('output/월별부하율',exist_ok=True)
폭=(월별.max(axis=1)-월별.min(axis=1)).max()*1.1
for e in 월별.index:
    월값=월별.loc[e].dropna()
    if 월값.empty: continue
    plt.figure(figsize=(12,4))
    plt.plot(월값.index,월값.values,marker='o',color=tab_colors[0])
    plt.axhline(월값.mean(),color='red',linestyle='--')
    plt.ylim(0,max(100,월값.max()*1.05))
    plt.title(f"{e} 월별 부하율",fontsize=20,fontweight='bold')
    plt.xlabel("월",fontsize=13)
    plt.ylabel("부하율(%)",fontsize=13)
    plt.xticks(fontsize=11)
    plt.yticks(fontsize=11)
    plt.tight_layout()
    plt.savefig(f'output/월별부하율/{e}.png',dpi=150)
    plt.close()

최근months=['26/4','26/5','26/6','26/7']
최근평균=월별[최근months].mean(axis=1)
전체평균=월별.mean(axis=1)
차이=(최근평균-전체평균).dropna()
상위10=차이.abs().sort_values(ascending=False).head(20).index

print("\n=== 26/4~7 평균과 전체(25/1~26/7) 평균 차이 큰 설비 상위 10 ===")
for e in 상위10:
    print(f"[{e}] 26/4~7 평균 {최근평균[e]:.1f}  전체평균 {전체평균[e]:.1f}  차이 {차이[e]:+.1f}")