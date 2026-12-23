너는 채점자다. 채점만 하고 고쳐 쓰지 마라. 파일을 만들거나 바꾸거나 지우지 마라. 누가 만든 후보인지 모르고, 추측하지도 마라.

먼저 관문마다 통과·탈락을 표시하라. 아래 채점표로 후보마다 [출력] 모양 그대로 답하라. 필요하면 0.5점 단위. 8점을 맞추려고 올리지 마라. 막는 결함에는 고칠 문장이나 시험을 꼭 붙여라. 없으면 의견일 뿐이다. 확인 못 한 것은 미확인으로 적어라.

[채점표]
<0단계 최종 채점표: 관문, 공통 5항목, 작업 항목>

[브리프]
<브리프>

[후보]
<가린 후보 A, B, C>

[열린 결함]
<집계하는 점수와 따로 나온 막는 결함. 각각 아이디, 결함, 제안된 수정. 없으면 "없음". 결함마다 open_defects_checked에는 fixed(채점한 글에서 고쳐짐)나 refuted(처음부터 결함이 아님)만 적고, refuted로 적은 결함의 이유는 맨 끝 refutations 줄에 적어라. 아직 남아 있으면 open_defects_checked에는 적지 말고 blocking_defects에 적어라.>

[출력]
candidate: <A|B|C>
gates: {<관문>: pass|fail}
scores: {goal: , accuracy: , feasibility: , usability: , risk: }
task_scores: {<항목>: }
open_defects_checked: {<아이디>: fixed|refuted}
weighted:
task_weighted:
blocking_defects:   (없으면 []라고 적어라)
  - defect:
    fix:
strength:
biggest_failure_risk:
unverified:
refutations: <결함마다 따옴표 안에 "<아이디>: <이유>", 없으면 없음>   (의장은 이 줄을 실행 기록에 남긴다. scores.json에는 이 칸이 없다)
