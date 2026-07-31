import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from matplotlib import cm
import numpy as np
import os

for f in fm.fontManager.ttflist:
    if "Malgun" in f.name or "맑은" in f.name:
        plt.rcParams["font.family"] = f.name
        break
plt.rcParams["axes.unicode_minus"] = False

df = pd.read_csv("data/전처리완료2.csv", encoding="utf-8-sig", low_memory=False)
계획 = df[(df["구분"] == "정지") & (df["중분류"] == "계획정지")]

top8_소분류 = 계획.groupby("소분류")["정지분"].sum().nlargest(8).index.tolist()
소분류_color = {c: cm.tab10(i) for i, c in enumerate(top8_소분류)}

os.makedirs("output/설비별 계획정지", exist_ok=True)

equipments = sorted(계획["설비"].unique(), key=lambda x: int(''.join(c for c in x if c.isdigit())))

for equip in equipments:
    equip_df = 계획[계획["설비"] == equip]
    요일맵 = df[df["설비"] == equip].groupby("작업일자")["요일"].first().sort_index()
    전체일자 = equip_df.groupby("작업일자")["정지분"].sum().reindex(요일맵.index, fill_value=0)
    pivot = equip_df[equip_df["소분류"].isin(top8_소분류)].groupby(["작업일자", "소분류"])["정지분"].sum().unstack(fill_value=0)
    pivot = pivot.reindex(index=요일맵.index, columns=top8_소분류, fill_value=0)
    pivot["기타"] = 전체일자 - pivot.sum(axis=1)
    pivot.index = [f"{pd.to_datetime(d).month}/{pd.to_datetime(d).day}({요일맵[d]})" for d in pivot.index]
    plt.figure(figsize=(18, 3.5))
    bottom = np.zeros(len(pivot))
    for col in top8_소분류:
        plt.bar(pivot.index, pivot[col], bottom=bottom, label=col, color=소분류_color[col])
        bottom += pivot[col].values
    plt.bar(pivot.index, pivot["기타"], bottom=bottom, label="기타", color="lightgray")

    plt.title(f"{equip} 일자별 계획정지 비가동시간", fontsize=20, fontweight="bold")
    plt.ylabel("비가동시간(분)", fontsize=13)
    plt.xticks(rotation=45, fontsize=11)
    plt.yticks(fontsize=13)
    plt.xlim(-0.5, len(pivot) - 0.5)
    plt.ylim(0,1500)
    plt.legend(title="소분류", fontsize=11, title_fontsize=12, bbox_to_anchor=(1.01, 1), loc="upper left")
    plt.tight_layout()
    plt.savefig(f"output/설비별 계획정지/{equip}_계획정지추이.png", dpi=150)
    plt.close()


weekday_계획 = 계획.groupby(["요일", "소분류"])["정지분"].sum().unstack(fill_value=0)
weekday_계획 = weekday_계획.reindex(columns=top8_소분류, fill_value=0)
weekday_계획["기타"] = 계획.groupby("요일")["정지분"].sum() - weekday_계획.sum(axis=1)
weekday_계획 = weekday_계획.reindex(["월", "화", "수", "목", "금"])

plt.figure(figsize=(8, 4))
bottom = np.zeros(len(weekday_계획))
for col in top8_소분류:
    plt.bar(weekday_계획.index, weekday_계획[col], bottom=bottom, label=col, color=소분류_color[col])
    bottom += weekday_계획[col].values
plt.bar(weekday_계획.index, weekday_계획["기타"], bottom=bottom, label="기타", color="lightgray")

plt.title("요일별 계획정지 비가동시간", fontsize=20, fontweight="bold")
plt.xlabel("요일", fontsize=13)
plt.ylabel("비가동시간(분)", fontsize=13)
plt.xticks(fontsize=13)
plt.yticks(fontsize=13)
plt.xlim(-0.5, len(weekday_계획) - 0.5)
plt.legend(title="소분류", fontsize=11, title_fontsize=12, bbox_to_anchor=(1.01, 1), loc="upper left")
plt.tight_layout()
plt.show()

target_소분류 = ["계획년차", "퇴근", "생관요청", "1시프트", "설비지원", "인원결원"]

for col in target_소분류:
    data = 계획[계획["소분류"] == col].groupby("요일")["정지분"].sum().reindex(["월","화","수","목","금"], fill_value=0)
    plt.figure(figsize=(8, 4))
    plt.bar(data.index, data.values, color=소분류_color.get(col, "gray"))
    plt.title(f"요일별 {col} 비가동시간", fontsize=20, fontweight="bold")
    plt.xlabel("요일", fontsize=13)
    plt.ylabel("비가동시간(분)", fontsize=13)
    plt.xticks(fontsize=13)
    plt.yticks(fontsize=13)
    plt.xlim(-0.5, len(data) - 0.5)
    plt.tight_layout()
    plt.show()

계획["시작시간"] = pd.to_datetime(계획["시작"].astype(str), format="%H:%M:%S").dt.hour
hourly_계획 = 계획.groupby(["시작시간", "소분류"])["정지분"].sum().unstack(fill_value=0)
hourly_계획 = hourly_계획.reindex(columns=top8_소분류, fill_value=0)
hourly_계획["기타"] = 계획.groupby("시작시간")["정지분"].sum() - hourly_계획.sum(axis=1)
hourly_계획.index = [f"{h}시" for h in hourly_계획.index]

plt.figure(figsize=(14, 4))
bottom = np.zeros(len(hourly_계획))
for col in top8_소분류:
    plt.bar(hourly_계획.index, hourly_계획[col], bottom=bottom, label=col, color=소분류_color[col])
    bottom += hourly_계획[col].values
plt.bar(hourly_계획.index, hourly_계획["기타"], bottom=bottom, label="기타", color="lightgray")

plt.title("시간대별 계획정지 비가동시간", fontsize=20, fontweight="bold")
plt.xlabel("시간대", fontsize=13)
plt.ylabel("비가동시간(분)", fontsize=13)
plt.xticks(fontsize=13)
plt.yticks(fontsize=13)
plt.xlim(-0.5, len(hourly_계획) - 0.5)
plt.legend(title="소분류", fontsize=11, title_fontsize=12, bbox_to_anchor=(1.01, 1), loc="upper left")
plt.tight_layout()
plt.show()

for col in target_소분류:
    data = 계획[계획["소분류"] == col].copy()
    data["시작시간"] = pd.to_datetime(data["시작"].astype(str), format="%H:%M:%S").dt.hour
    data = data.groupby("시작시간")["정지분"].sum().sort_index()
    data.index = [f"{h}시" for h in data.index]
    plt.figure(figsize=(16, 4))
    plt.bar(data.index, data.values, color=소분류_color.get(col, "gray"))
    plt.title(f"시간대별 {col} 비가동시간", fontsize=20, fontweight="bold")
    plt.xlabel("시간대", fontsize=13)
    plt.ylabel("비가동시간(분)", fontsize=13)
    plt.xticks(fontsize=13)
    plt.yticks(fontsize=13)
    plt.xlim(-0.5, len(data) - 0.5)
    plt.tight_layout()
    plt.show()


highlight_map = {
    "퇴근":     {"04-10": "left", "04-23": "right", "04-24": "left", "04-30": "left"},
    "생관요청": {"04-24": "left"},
    "1시프트":  {"04-08": "right", "04-16": "left", "04-23": "left", "05-20": "left", "06-15": "right"},
    "설비지원": {"04-01": "left", "04-29": "left", "05-28": "left", "06-09": "left"},
    "인원결원": {"04-10": "left", "05-14": "right", "05-22": "right"},
}

for col in top8_소분류:
    data = 계획[계획["소분류"] == col].groupby(["작업일자", "요일"], as_index=False)["정지분"].sum()
    data["작업일자"] = pd.to_datetime(data["작업일자"]).dt.strftime("%m-%d")
    data["라벨"] = data.apply(lambda r: f"{int(r['작업일자'].split('-')[0])}/{int(r['작업일자'].split('-')[1])}({r['요일']})", axis=1)
    data = data.sort_values("작업일자").reset_index(drop=True)

    plt.figure(figsize=(12, 4))
    plt.plot(data["라벨"], data["정지분"], marker="o", color=소분류_color[col])

    highlight = highlight_map.get(col, {})
    for d, align in highlight.items():
        t = data[data["작업일자"] == d]
        if not t.empty:
            x_pos = t.index[0]
            y_val = t["정지분"].values[0]
            label = t["라벨"].values[0]
            x_text = x_pos - 1.5 if align == "right" else x_pos + 1.5
            plt.annotate(label,
                         xy=(x_pos, y_val),
                         xytext=(x_text, y_val),
                         fontsize=11, ha=align, va="center",
                         bbox=dict(boxstyle="square,pad=0.5", fc="white", ec="gray"),
                         arrowprops=dict(arrowstyle="-", color="gray"))

    plt.title(f"일자별 {col} 비가동시간", fontsize=20, fontweight="bold")
    plt.xlabel("날짜", fontsize=13)
    plt.ylabel("비가동시간(분)", fontsize=13)
    plt.xticks(rotation=45, fontsize=11)
    plt.yticks(fontsize=13)
    plt.xlim(-0.5, len(data) - 0.5)
    plt.tight_layout()
    plt.show()