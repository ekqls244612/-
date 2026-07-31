import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.font_manager as fm
from matplotlib.colors import LinearSegmentedColormap
from mpl_toolkits.axes_grid1 import make_axes_locatable
from matplotlib import cm
import numpy as np
import os

for f in fm.fontManager.ttflist:
    if "Malgun" in f.name or "맑은" in f.name:
        plt.rcParams["font.family"] = f.name
        break
plt.rcParams["axes.unicode_minus"] = False

df = pd.read_csv("data/전처리완료2.csv", encoding="utf-8-sig")
df = df[df["구분"] == "정지"]

df_all = pd.read_csv("data/전처리완료2.csv", encoding="utf-8-sig")

fixed_mid = df_all[df_all["구분"] == "정지"].groupby("중분류")["정지분"].sum().nlargest(5).index.tolist()
color_map = {c: cm.tab10(i) for i, c in enumerate(fixed_mid)}

cmap_pink = LinearSegmentedColormap.from_list('custom_pink', ['#FFE0EE', '#FFB6D9', '#FF0000'])

for team_name, team_df, figsize in [("생산1팀", df[df["부서"] == "생산1팀"], (14, 9)), ("생산2팀", df[df["부서"] == "생산2팀"], (11, 9))]:
    heatmap = team_df.groupby(["작업자", "설비"], as_index=False)["정지분"].sum()
    pivot = heatmap.pivot_table(index="설비", columns="작업자", values="정지분", aggfunc="sum", fill_value=np.nan)
    pivot = pivot.reindex(index=sorted(pivot.index, key=lambda x: int(''.join(c for c in x if c.isdigit()))))

    fig, ax = plt.subplots(figsize=figsize)
    sns.heatmap(pivot, annot=False, cmap=cmap_pink, ax=ax, cbar=False, mask=pivot.isna())
    pivot_filled = pivot.fillna(0)
    mask_zero = pivot_filled == 0
    sns.heatmap(pivot_filled, annot=False, cmap=["#F0F0F0"], ax=ax, cbar=False, mask=~mask_zero | ~pivot.isna())

    ax.set_xticklabels(ax.get_xticklabels(), fontsize=11, rotation=45, ha="right")
    ax.set_yticklabels(ax.get_yticklabels(), fontsize=12, rotation=0)
    ax.set_xlabel("", fontsize=13)
    ax.set_ylabel("", fontsize=13)
    plt.title(f"{team_name} 작업자별 설비 비가동시간 히트맵", fontsize=20, fontweight="bold")

    divider = make_axes_locatable(ax)
    cax = divider.append_axes("right", size="3%", pad=0.1)
    sm = plt.cm.ScalarMappable(cmap=cmap_pink, norm=plt.Normalize(vmin=pivot.min().min(), vmax=pivot.max().max()))
    cbar = fig.colorbar(sm, cax=cax)
    cbar.set_label("비가동시간(분)", fontsize=13)
    cbar.ax.tick_params(labelsize=13)

    plt.tight_layout()
    plt.savefig(f"output/{team_name}_작업자별_설비_히트맵.png", dpi=150)
    plt.show()

for team_name, team_df in [("생산1팀", df[df["부서"] == "생산1팀"]), ("생산2팀", df[df["부서"] == "생산2팀"])]:
    equip_df = team_df.groupby("설비", as_index=False)["정지분"].sum().rename(columns={"정지분": "비가동시간"})
    equip_df = equip_df.sort_values("비가동시간", ascending=False)

    all_mid = fixed_mid
    pivot_eq = team_df[team_df["중분류"].isin(all_mid)].groupby(["설비", "중분류"])["정지분"].sum().unstack(fill_value=0)
    pivot_eq = pivot_eq.reindex(columns=all_mid, fill_value=0)
    pivot_eq["기타"] = team_df.groupby("설비")["정지분"].sum() - pivot_eq.sum(axis=1)
    pivot_eq = pivot_eq.loc[equip_df["설비"]]

    plt.figure(figsize=(16, 4))
    bottom = np.zeros(len(pivot_eq))
    for col in all_mid:
        plt.bar(pivot_eq.index, pivot_eq[col], bottom=bottom, label=col, color=color_map[col])
        bottom += pivot_eq[col].values
    plt.bar(pivot_eq.index, pivot_eq["기타"], bottom=bottom, color="lightgray", label="기타")

    plt.title(f"{team_name} 설비별 비가동시간", fontsize=20, fontweight="bold")
    plt.xlabel("설비", fontsize=13)
    plt.ylabel("비가동시간(분)", fontsize=13)
    plt.xticks(rotation=45, fontsize=11)
    plt.yticks(fontsize=13)
    plt.xlim(-0.5, len(pivot_eq) - 0.5)
    plt.legend(title="중분류", fontsize=11, title_fontsize=12, loc="upper right")
    plt.tight_layout()
    plt.show()

for team_name, team_df in [("생산1팀", df_all[df_all["부서"] == "생산1팀"]), ("생산2팀", df_all[df_all["부서"] == "생산2팀"])]:
    total = team_df.groupby("설비")[["가동분", "정지분"]].sum()
    total["비가동률"] = total["정지분"] / (total["가동분"] + total["정지분"]) * 100
    total = total.sort_values("비가동률", ascending=False)

    stop_df = team_df[team_df["구분"] == "정지"]
    all_mid = fixed_mid
    denom = total["가동분"] + total["정지분"]
    mid_pivot = stop_df.groupby(["설비", "중분류"])["정지분"].sum().unstack(fill_value=0)
    mid_pivot = mid_pivot.reindex(columns=all_mid, fill_value=0)
    mid_pivot["기타"] = stop_df.groupby("설비")["정지분"].sum() - mid_pivot.sum(axis=1)
    mid_pivot = mid_pivot.reindex(total.index, fill_value=0)
    for col in all_mid + ["기타"]:
        mid_pivot[col] = mid_pivot[col] / denom * 100

    plt.figure(figsize=(16, 4))
    bottom = np.zeros(len(mid_pivot))
    for col in all_mid:
        plt.bar(mid_pivot.index, mid_pivot[col], bottom=bottom, label=col, color=color_map[col])
        bottom += mid_pivot[col].values
    plt.bar(mid_pivot.index, mid_pivot["기타"], bottom=bottom, label="기타", color="lightgray")

    plt.title(f"{team_name} 설비별 비가동률", fontsize=20, fontweight="bold")
    plt.xlabel("설비", fontsize=13)
    plt.ylabel("비가동률(%)", fontsize=13)
    plt.xticks(rotation=45, fontsize=11)
    plt.yticks(fontsize=13)
    plt.xlim(-0.5, len(mid_pivot) - 0.5)
    plt.legend(title="중분류", fontsize=11, title_fontsize=12, loc="upper right")
    plt.tight_layout()
    plt.show()

for month_num, month_name in [(4, "4월"), (5, "5월"), (6, "6월")]:
    month_df_all = df_all[pd.to_datetime(df_all["작업일자"]).dt.month == month_num]
    for team_name, team_df in [("생산1팀", month_df_all[month_df_all["부서"] == "생산1팀"]), ("생산2팀", month_df_all[month_df_all["부서"] == "생산2팀"])]:
        total = team_df.groupby("설비")[["가동분", "정지분"]].sum()
        total["비가동률"] = total["정지분"] / (total["가동분"] + total["정지분"]) * 100
        total = total.sort_values("비가동률", ascending=False)

        stop_df = team_df[team_df["구분"] == "정지"]
        all_mid = fixed_mid
        denom = total["가동분"] + total["정지분"]
        mid_pivot = stop_df.groupby(["설비", "중분류"])["정지분"].sum().unstack(fill_value=0)
        mid_pivot = mid_pivot.reindex(columns=all_mid, fill_value=0)
        mid_pivot["기타"] = stop_df.groupby("설비")["정지분"].sum() - mid_pivot.sum(axis=1)
        mid_pivot = mid_pivot.reindex(total.index, fill_value=0)
        for col in all_mid + ["기타"]:
            mid_pivot[col] = mid_pivot[col] / denom * 100

        plt.figure(figsize=(16, 4))
        bottom = np.zeros(len(mid_pivot))
        for col in all_mid:
            plt.bar(mid_pivot.index, mid_pivot[col], bottom=bottom, label=col, color=color_map[col])
            bottom += mid_pivot[col].values
        plt.bar(mid_pivot.index, mid_pivot["기타"], bottom=bottom, label="기타", color="lightgray")

        plt.title(f"{month_name} {team_name} 설비별 비가동률", fontsize=20, fontweight="bold")
        plt.xlabel("설비", fontsize=13)
        plt.ylabel("비가동률(%)", fontsize=13)
        plt.xticks(rotation=45, fontsize=11)
        plt.yticks(fontsize=13)
        plt.xlim(-0.5, len(mid_pivot) - 0.5)
        plt.legend(title="중분류", fontsize=11, title_fontsize=12, loc="upper right")
        plt.tight_layout()
        plt.show()

for team_name in ["생산1팀", "생산2팀"]:
    team_stop = df[df["부서"] == team_name]
    team_all = df_all[df_all["부서"] == team_name]

    daily_stop = team_stop.groupby(["설비", "작업일자"])["정지분"].sum().reset_index()
    가동일수 = team_all.groupby("설비")["작업일자"].nunique()
    daily_avg = daily_stop.groupby("설비")["정지분"].sum() / 가동일수
    daily_avg = daily_avg.sort_values(ascending=False).reset_index()
    daily_avg.columns = ["설비", "하루평균정지분"]

    plt.figure(figsize=(16, 4))
    plt.bar(daily_avg["설비"], daily_avg["하루평균정지분"])
    plt.title(f"{team_name} 설비별 하루 평균 비가동시간", fontsize=20, fontweight="bold")
    plt.xlabel("설비", fontsize=13)
    plt.ylabel("평균 비가동시간(분)", fontsize=13)
    plt.xticks(rotation=45, fontsize=11)
    plt.yticks(fontsize=13)
    plt.xlim(-0.5, len(daily_avg) - 0.5)
    plt.tight_layout()
    plt.show()

    건수 = team_stop.groupby("설비")["정지분"].count()
    정지합계 = team_stop.groupby("설비")["정지분"].sum()
    per_stop = (정지합계 / 건수).sort_values(ascending=False).reset_index()
    per_stop.columns = ["설비", "건당평균정지분"]

    전체평균 = (정지합계.sum() / 건수.sum())
    print(f"\n{team_name} 전체 설비 평균 건당 비가동시간: {전체평균:.1f}분")

    plt.figure(figsize=(16, 4))
    plt.bar(per_stop["설비"], per_stop["건당평균정지분"])
    plt.title(f"{team_name} 설비별 건당 평균 비가동시간", fontsize=20, fontweight="bold")
    plt.xlabel("설비", fontsize=13)
    plt.ylabel("건당 평균 비가동시간(분)", fontsize=13)
    plt.xticks(rotation=45, fontsize=11)
    plt.yticks(fontsize=13)
    plt.xlim(-0.5, len(per_stop) - 0.5)
    plt.ylim(0, 350)
    plt.tight_layout()
    plt.show()

    target_equip = ["TF03", "TF16", "TF77", "TF100", "TF21"]
    target_df = per_stop[per_stop["설비"].isin(target_equip)].set_index("설비")
    for e in target_equip:
        if e in target_df.index:
            print(f"{team_name} {e}: {target_df.loc[e, '건당평균정지분']:.1f}분")

전체건수 = df.groupby("설비")["정지분"].count()
전체합계 = df.groupby("설비")["정지분"].sum()
print(f"\n전체 설비 평균 건당 비가동시간: {(전체합계.sum() / 전체건수.sum()):.1f}분")

os.makedirs("output/설비별 비가동률 추이", exist_ok=True)

for team_name in ["생산1팀", "생산2팀"]:
    team_all = df_all[df_all["부서"] == team_name]
    team_stop = df[df["부서"] == team_name]

    daily_denom = team_all.groupby(["설비", "작업일자"])[["가동분", "정지분"]].sum().sum(axis=1)
    daily_stop = team_stop.groupby(["설비", "작업일자"])["정지분"].sum()
    daily_rate = (daily_stop / daily_denom * 100).reset_index()
    daily_rate.columns = ["설비", "작업일자", "비가동률"]
    daily_rate["작업일자"] = pd.to_datetime(daily_rate["작업일자"]).dt.strftime("%m-%d")

    equipments = sorted(daily_rate["설비"].unique(), key=lambda x: int(''.join(c for c in x if c.isdigit())))
    for equip in equipments:
        subset = daily_rate[daily_rate["설비"] == equip].sort_values("작업일자")
        plt.figure(figsize=(16, 4))
        plt.plot(subset["작업일자"], subset["비가동률"], marker="o")
        plt.title(f"{team_name} {equip} 날짜별 비가동률", fontsize=20, fontweight="bold")
        plt.xlabel("날짜", fontsize=13)
        plt.ylabel("비가동률(%)", fontsize=13)
        plt.xticks(rotation=45, fontsize=11)
        plt.yticks(fontsize=13)
        plt.xlim(-0.5, len(subset) - 0.5)
        plt.tight_layout()
        plt.savefig(f"output/설비별 비가동률 추이/{team_name}_{equip}_비가동률추이.png", dpi=150)
        plt.close()