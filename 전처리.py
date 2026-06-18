import pandas as pd
import glob, os, re

pd.set_option("display.max_columns", None)  # 열은 생략 없이 전체 출력

folder = "data"  # data 폴더 경로
str_cols = ["설비", "로트번호", "품목코드", "대분류", "중분류", "소분류", "세부사항"]

def load_one(path):
    yyyymm = re.search(r"_(\d{6})(\d{2})?\.CSV$", path).group(1)  # 파일명에서 년월(202604) 추출
    df = pd.read_csv(path, encoding="cp949", dtype=str)

    # 문자형 열: 결측치는 빈문자로
    for c in str_cols:
        df[c] = df[c].fillna("")

    # 설비/로트번호/품목코드: 빈 칸은 위 값으로 채움(ffill)
    for c in ["설비", "로트번호", "품목코드"]:
        df[c] = df[c].replace("", pd.NA).ffill()

    # 정지시작/정지끝: "01일?08:01" -> "YYYY-MM-DD HH:MM"
    year, month = yyyymm[:4], yyyymm[4:6]
    for c in ["정지시작", "정지끝"]:
        day = df[c].str.extract(r"(\d+)일")[0]
        time = df[c].str.extract(r"\?(\d{2}:\d{2})")[0]
        df[c] = pd.to_datetime(year + "-" + month + "-" + day + " " + time, format="%Y-%m-%d %H:%M")

    # 날짜: 08:00 이후는 당일, 08:00 이전(00:00~07:59:59)은 전날로 처리 (근무일 기준)
    shifted = df["정지시작"] - pd.Timedelta(hours=8)
    df["날짜"] = shifted.dt.date
    # 요일: 한글 요일(월/화/수/목/금/토/일)
    weekday_map = ["월", "화", "수", "목", "금", "토", "일"]
    df["요일"] = shifted.dt.weekday.map(lambda w: weekday_map[w])
    # 근무: 08:00~19:59:59 주간, 그 외 야간
    df["근무"] = df["정지시작"].dt.time.apply(
        lambda t: "주간" if pd.Timestamp("08:00:00").time() <= t <= pd.Timestamp("19:59:59").time() else "야간")

    # 숫자형: 소수점 1자리
    for c in ["정지분", "생산량"]:
        df[c] = pd.to_numeric(df[c], errors="coerce").round(1).astype(float)

    team = re.search(r"_(생산\d팀)_", path).group(1)  # 파일명에서 부서 추출
    df["부서"] = team

    df["__yyyymm"] = yyyymm  # 전월 파일 찾기용 임시 열
    exclude_dates = ["2026-03-31", "2026-05-01", "2026-05-02", "2026-05-03", "2026-05-04", "2026-05-05", "2026-05-25", "2026-06-03"]
    df = df[~df["날짜"].astype(str).isin(exclude_dates)]
    df = df.reset_index(drop=True)
    cols = ["부서", "설비", "로트번호", "품목코드", "날짜", "요일", "근무", "정지시작", "정지끝",
        "정지분", "생산량", "대분류", "중분류", "소분류", "세부사항", "__yyyymm"]
    df = df[cols]
    return df

def fill_first_row_from_prev_month(df, team_files, current_path):
    # 1행이 비어서 ffill 후에도 NA면, 전월 파일 마지막 행 값 사용
    if pd.isna(df.loc[0, "설비"]):
        cur_yyyymm = df.loc[0, "__yyyymm"]
        y, m = int(cur_yyyymm[:4]), int(cur_yyyymm[4:6]) - 1
        if m == 0:
            y, m = y - 1, 12
        prev_yyyymm = f"{y}{m:02d}"
        team = re.search(r"_(생산\d팀)_", current_path).group(1)
        prev_path = os.path.join(folder, f"비가동세부현황_{team}_{prev_yyyymm}.CSV")
        if os.path.exists(prev_path):
            prev_last = load_one(prev_path).iloc[-1]
            for c in ["설비", "로트번호", "품목코드"]:
                df[c] = df[c].ffill()
                df.loc[df[c].isna(), c] = prev_last[c]
    return df

files = glob.glob(os.path.join(folder, "비가동세부현황_*.CSV"))
dfs = []
for f in files:
    df = load_one(f)
    df = fill_first_row_from_prev_month(df, files, f)
    dfs.append(df.drop(columns="__yyyymm"))

result = pd.concat(dfs, ignore_index=True)
print(result)
result.to_csv(os.path.join(folder, "전처리완료.CSV"), index=False, encoding="cp949", float_format="%.1f")