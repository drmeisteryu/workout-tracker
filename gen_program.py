# -*- coding: utf-8 -*-
"""상/하체 2분할 12주 × 주4회 프로그램 생성 → program_seed.json  (2027 1블록)

구성: 하체A(스쿼트) / 상체A(가슴·등) / 하체B(힙힌지) / 상체B(어깨·등·팔)  권장 요일: 월·화·목·금
세션: 준비 10분 → 근력 60분(6종목) → 가벼운 유산소 20분
진행: 정한 횟수를 여유 있게 채우면 다음 번에 증량. 최대 중량은 시도하지 않는다.
세션 id는 예전 프로그램(UA1, LA1 …)의 기록과 겹치지 않게 N으로 시작한다.
"""
import json

def s(reps, rpe, load):
    return {"reps": str(reps), "rpe": rpe, "load": load}

# ── 종목: (이름, 종류, 목표 횟수(범위의 맨 위), 범위 표기, W1 중량, 주당 증가, 반올림 단위) ──
# 계획 중량은 출발점일 뿐, 앱이 실제 기록으로 다음 중량을 추천하고 운동 중에 바꿀 수 있다.
DAYS = {
    "NLA": ("하체 A · 스쿼트", "lower", [
        ("Barbell Back Squat",   "main", 10, "8~10",  40,   1.25, 2.5),
        ("Romanian Deadlift",    "comp", 10, "8~10",  45,   1.25, 2.5),
        ("Leg Press",            "comp", 12, "10~12", 80,   2.5,  5),
        ("Lying Leg Curl",       "iso",  15, "10~15", 30,   1.25, 2.5),
        ("Standing Calf Raise",  "iso",  15, "12~15", 40,   1.25, 2.5),
        ("Plank",                "core", 45, "40~60초", None, 0,  1),
    ]),
    "NUA": ("상체 A · 가슴·등", "upper", [
        ("Flat Bench Press",        "main", 10, "8~10",  47.5, 0.625, 2.5),
        ("Seated Cable Row",        "comp", 12, "10~12", 40,   1.25,  2.5),
        ("Incline Dumbbell Press",  "comp", 12, "10~12", 14,   0.5,   1),
        ("Lat Pull-Down",           "comp", 12, "10~12", 40,   1.25,  2.5),
        ("Face Pull",               "iso",  15, "15",    15,   0.625, 2.5),
        ("Triceps Rope Pushdown",   "iso",  15, "12~15", 17.5, 0.625, 2.5),
    ]),
    "NLB": ("하체 B · 힙힌지", "lower", [
        ("Conventional Deadlift",  "main", 8,  "6~8",   55,   1.25, 2.5),
        ("Dumbbell Split Squat",   "comp", 10, "10",    8,    0.5,  1),
        ("Hip Thruster",           "comp", 12, "10~12", 40,   2.5,  2.5),
        ("Leg Extension",          "iso",  15, "12~15", 30,   1.25, 2.5),
        ("Seated Leg Curl",        "iso",  15, "12~15", 30,   1.25, 2.5),
        ("Pallof Press",           "core", 10, "10",    10,   0,    2.5),
    ]),
    "NUB": ("상체 B · 어깨·등·팔", "upper", [
        ("Neutral Grip Lat Pull-Down",  "main", 10, "8~10",  40,   1.25,  2.5),
        ("High Incline Dumbbell Press", "comp", 12, "10~12", 10,   0.5,   1),
        ("One-Arm Dumbbell Row",        "comp", 12, "10~12", 16,   0.5,   1),
        ("Flat Machine Press",          "comp", 12, "10~12", 35,   1.25,  2.5),
        ("Dumbbell Side Lateral Raise", "iso",  15, "12~15", 5,    0.25,  1),
        ("EZ Bar Curl",                 "iso",  12, "10~12", 20,   0.625, 2.5),
    ]),
}
ORDER = ["NLA", "NUA", "NLB", "NUB"]
REST = {"main": "휴식 2~3분", "comp": "휴식 90초~2분", "iso": "휴식 60~90초", "core": "휴식 60초"}
MIN_PER_SET = {"main": 3.5, "comp": 2.75, "iso": 2.0, "core": 1.75}
UNILATERAL = {"Dumbbell Split Squat": 3.5, "One-Arm Dumbbell Row": 3.25, "Pallof Press": 2.5}
EXTRA_NOTE = {
    "Plank": "초로 적기 · 중량 칸은 비워 둠",
    "Dumbbell Split Squat": "한쪽씩 · 덤벨 한 개 무게",
    "Pallof Press": "한쪽씩 · 가볍게",
    "One-Arm Dumbbell Row": "한쪽씩",
    "High Incline Dumbbell Press": "등받이 60~70도 · 머리 위로 미는 동작 대신",
    "Lat Pull-Down": "가슴 앞으로 당기기",
    "Neutral Grip Lat Pull-Down": "손바닥 마주 보게",
    "Face Pull": "가볍게",
}
RAMP_MIN = 4

MOBILITY = [("자전거 가볍게", "3분"), ("폼롤러에 등 대고 젖히기", "1분"),
            ("벽에 등 대고 팔 올렸다 내리기", "10"), ("밴드 벌리기", "15"), ("밴드 바깥으로 돌리기", "15")]
CARDIO = ("유산소 · 경사 걷기 / 자전거", "20분", "말은 되는데 노래는 못 할 강도")

START = (2027, 1, 4)  # 1주차 월요일

def phase(w):
    """주차별 단계. sets: 세트 수, rpe: 목표, mult: 중량 배수"""
    if w <= 2:
        return dict(name="적응", sets=3, rpe="@7", tip="3회 더 할 수 있을 때 멈춤", mult=1.0)
    if w <= 5:
        return dict(name="쌓기 1", sets=3, rpe="@8", tip="2회 더 할 수 있을 때 멈춤", mult=1.0)
    if w == 6:
        return dict(name="가볍게", sets=2, rpe="@6", tip="2세트만 · 무게 10% 낮춤", mult=0.9)
    if w <= 11:
        return dict(name="쌓기 2", sets=3, rpe="@8~9", tip="1~2회 더 할 수 있을 때 멈춤", mult=1.0)
    return dict(name="가볍게 + 측정", sets=2, rpe="@6", tip="2세트만 · 무게 10% 낮춤", mult=0.9)

def prog_weeks(w):
    """증량 주 수: 가볍게 하는 주(6, 12)는 올리지 않는다."""
    return w - 1 if w <= 5 else (4 if w == 6 else (w - 2 if w <= 11 else 9))

def load_at(base, step, grid, w, mult):
    if base is None:
        return "-"
    v = (base + step * prog_weeks(w)) * mult
    return round(round(v / grid) * grid, 2)

def week_range(w):
    import datetime
    d0 = datetime.date(*START) + datetime.timedelta(days=7 * (w - 1))
    d1 = d0 + datetime.timedelta(days=6)
    return f"{d0.month}/{d0.day}~{d1.month}/{d1.day}"

def build_day(key, w):
    title, kind, exs_def = DAYS[key]
    p = phase(w)
    exs = [{"name": nm, "type": "warmup", "sets": [s(r, None, "-" if "분" in r else "BW")]} for nm, r in MOBILITY]
    exs.append({"name": "첫 종목 준비세트", "type": "warmup",
                "sets": [s("빈 바×10 → 50%×5 → 75%×3", None, "-")]})
    est = RAMP_MIN
    for nm, k, reps, rng, base, step, grid in exs_def:
        n_sets = p["sets"]
        est += n_sets * UNILATERAL.get(nm, MIN_PER_SET[k])
        note = f"{rng}{'' if '초' in rng else '회'} · {REST[k]}"
        if nm in EXTRA_NOTE:
            note += " · " + EXTRA_NOTE[nm]
        exs.append({"name": nm, "type": "work", "note": note,
                    "sets": [s(reps, p["rpe"], load_at(base, step, grid, w, p["mult"])) for _ in range(n_sets)]})
    exs.append({"name": CARDIO[0], "type": "cardio", "note": CARDIO[2], "sets": [s(CARDIO[1], None, "-")]})
    sid = f"{key}{w}"                     # 고유 세션 id: NLA1, NUA1, NLB1, NUB1, NLA2 ...
    return {"label": f"{sid} ({title})", "est": round(est), "exercises": exs}

weeks = []
for w in range(1, 13):
    p = phase(w)
    weeks.append({"id": f"W{w}", "title": f"{w}주 · {p['name']} ({week_range(w)})", "tip": p["tip"],
                  "days": [build_day(key, w) for key in ORDER]})

if __name__ == "__main__":
    json.dump({"weeks": weeks}, open("program_seed.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    tot = sum(len(x["days"]) for x in weeks)
    print(f"생성 완료: {len(weeks)}주 / {tot}세션")
    worst = max((d["est"], d["label"], wk["id"]) for wk in weeks for d in wk["days"])
    print(f"최장 세션(웨이트만): {worst[0]}분 - {worst[2]} {worst[1]}")
    assert worst[0] <= 62, "근력 구간이 60분을 크게 넘습니다"
    for wk in (weeks[0], weeks[5], weeks[10]):
        for d0 in wk["days"]:
            print(f"{wk['title']} · {d0['label']} · 약 {d0['est']}분")
            for e in d0["exercises"]:
                if e["type"] == "work":
                    st = e["sets"][0]
                    print(f"  - {e['name']:28s} {len(e['sets'])}세트 x {st['reps']} {st['rpe']} @ {st['load']}")
