# Korean Humanization Protocol (v3.3) — Full-Length Before/After Gallery

This standalone gallery provides full-length annotated **Before (Default LLM)** vs. **After (v3.3 Humanized)** calibration benchmarks across all five genre sub-profiles (`A1`, `A2`, `B1`, `B2`, `C`).

> **Why This Gallery Lives Outside `KOREAN_HUMANIZATION_PROTOCOL.md`:**
> Embedding 3,500+ characters of full showcase essays inside a system prompt causes cold-start LLMs to echo example-specific props (subway lines, timestamps, spreadsheet functions) into unrelated user prompts. Moving full-length showcases here keeps [`KOREAN_HUMANIZATION_PROTOCOL.md`](../KOREAN_HUMANIZATION_PROTOCOL.md) lean (159 lines) and leak-free while giving developers and graders full reference exemplars compliant with v3.3 rules, `한글 맞춤법 제47항` (verified on Daum Korean Spellchecker), and block-level stylometry.

---

## Pair 1 — `A1` Reflective Book Report (`독후감`: 알베르 카뮈 『이방인』)

### ❌ BEFORE (Default LLM — Canonical Plot Rail, Calque Commas & Moralizing Bow)
> 알베르 카뮈의 소설 『이방인』은 현대 사회에서 개인이 겪는 소외와 부조리의 본질을 깊이 있게 탐구하는 작품이다. 주인공 뫼르소는 어머니의 장례식에서 눈물을 흘리지 않으며, 사회적 관습과 규범에 무관심한 태도를 보인다. 이러한 뫼르소의 태도는 독자들에게 처음에는 낯설고 차갑게 다가올 수 있다. 그러나, 작품을 면밀히 살펴보면 그가 단순히 감정이 결여된 인물이 아니라, 자신의 감정에 솔직하고 위선을 거부하는 인물이라는 점을 깨달을 수 있다.
>
> 특히, 뫼르소가 해변에서 강렬한 태양 빛에 압도되어 아랍인을 살해하는 장면과 그 이후의 재판 과정은 매우 깊은 인상을 남긴다. 재판 과정에서 법정은 살인 사건 자체의 본질보다 그가 어머니의 장례식에서 보인 태도에 초점을 맞추어 그를 도덕적 괴물로 규정한다. 이를 통해 카뮈는 사회가 규정한 도덕적 기준이 얼마나 자의적이고 위선적일 수 있는지를 날카롭게 비판하고 있다. 결론적으로, 『이방인』은 우리에게 타인의 시선과 사회적 통념에 얽매이지 않고 진실된 삶을 살아가는 것의 중요성을 일깨워 준다.

- **Forensic Diagnosis:** Encyclopedic SparkNotes opener (`소설 『이방인』은 ~을 탐구하는 작품이다`); English-calque commas (`그러나,`, `특히,`, `결론적으로,`); flat sentence rhythm (`CV 0.206`); translationese & modal spam (`이러한`, `~할 수 있다`, `이를 통해`, `단순히 A가 아니라 B`); grand moralizing closer.

### ✅ AFTER (`A1` v3.0 — Non-Canonical Focus, Implicit Topic Chaining & Spellchecker-Clean `제47항`)
> 『이방인』에서 유독 머릿속에 걸린 건 옆집 살라마노 영감이었다. 피부병이 옮아 털이 군데군데 빠진 스패니얼을 끌고 다닐 때마다 온갖 욕설을 퍼붓고 목줄을 홱 잡아채던 노인인데, 막상 개를 잃어버리니 좁은 복도 끝에서 방 문턱에 이마를 대고 훌쩍이던 장면이 왠지 자꾸 밟혔다. 마렝고 양로원으로 가던 버스 안 휘발유 냄새나 문지기 영감이 따라 준 밀크커피 같은 자잘한 묘사는 정작 줄거리 요약본에 한 줄도 안 나온다.
>
> 1부 중반까지는 별 사건도 없었다. 레몽의 편지를 대신 써 주고 마종 별장으로 놀러 가기 전까지는 해수욕하고 밥 먹는 얘기뿐이라 과제 마감 이틀 앞두고 전철 안에서 읽다가 몇 번이나 졸 뻔했다. 그런데 해변에서 아랍인 칼날에 햇빛이 번쩍 튀는 순간 갑자기 문장이 숨 막히게 바짝 조여 들었다. 방아쇠를 한 번 당기고 멈췄다가 네 발을 더 쏘는 대목에서는 굳이 거기까지 쏠 이유가 있었나 싶어 앞장을 두 번이나 다시 들춰봤다.
>
> 재판정 풍경은 생각보다 훨씬 기괴했다. 배심원들이 더워서 부채질하는 소리와 검사 목소리가 겹치는데, 사건 경위보다 장례식 날 커피 마신 일에 더 열을 올리는 모양새가 영 낯설더라. 나도 시험 기간에 벼락치기하다가 창밖 가로등만 멍하니 쳐다본 적이 있어서인지, 변호사 말을 흘려듣고 아이스크림 장수 나팔 소리에 넋을 놓는 대목은 어쩐지 남 일 같지 않았다. 거창한 철학서를 예상하고 폈다가 지독하게 눈부시던 여름날의 법정 기록만 들여다보다 덮은 셈이다.

- **v3.0 Upgrades Demonstrated:**
  - **Deep Discourse Levers:** Skips plot-summary setup; strips v2.0's paragraph-final literary bows (`~선명하게 남는다`, `~기분만 남았다`) in favor of concrete facts/actions; chains 뫼르소 actions in Paragraphs 2–3 via implicit Korean subject omission (`주어 생략 연쇄`).
  - **Orthography (`한글 맞춤법 제47항`):** Eliminates v2.0's prohibited `*대필해주고` error (`대신 써 주고` / `대필해 주고`), spaces bound nouns (`한 줄`, `몇 번이나`, `졸 뻔했다`, `한 번`, `두 번이나`, `남 일`, `본 적이`, `덮은 셈이다`), keeps single words closed (`들춰봤다`, `들여다보다`), and preserves organic `CV` without theatrical 1-word staccato fragments.

---

## Pair 2 — `A1` Personal / Campus Opinion Essay (`대학 과제와 생성형 AI`)

### ❌ BEFORE (Default LLM — `첫째/둘째/셋째` Triad & Hanja Inflation)
> 최근 생성형 인공지능의 급속한 발전은 대학 교육 현장에 전례 없는 변화를 가져오고 있다. 많은 학생들이 리포트 작성에 AI 도구를 활용하고 있으나, 무분별한 사용은 비판적 사고력을 저하시킬 수 있다는 심각한 우려를 낳고 있다. 첫째, AI에 의존할 경우 스스로 문제를 정의하는 과정을 생략하게 된다. 둘째, 환각 현상으로 인한 오류가 포함될 수 있어 학문적 신뢰성을 훼손할 위험이 존재한다. 셋째, 평가의 공정성 측면에서도 AI 사용 여부를 가려내기 어렵다는 문제가 부각되고 있다. 따라서, 대학 당국은 단순히 AI 사용을 금지하기보다는 올바른 가이드라인을 수립하고 평가 방식을 혁신하는 방안을 강구해야 한다.

### ✅ AFTER (`A1` v3.0 — Single Concrete Incident + Practical Proposal + Clean Spacing)
> 지난 학기 경영학 팀 과제 단톡방에 새벽 두 시쯤 자료 조사본이 올라왔다. 문장이 워낙 매끈해서 처음엔 조원이 일찍 끝내 줬구나 싶었다. 그런데 각주에 달린 2019년 학회지 논문 제목을 학술 데이터베이스에 쳐 보니 아예 없는 글이더라. 저자 이름도 그럴듯하고 쪽수까지 'pp. 44-59'라고 붙어 있는데 몽땅 생성형 AI가 지어낸 가짜였다. 발표 당일 아침 아홉 시 직전에 빈 강의실에 모여 셋이서 부랴부랴 참고문헌을 새로 뜯어고치느라 혼났다.
>
> 그 일을 겪고 나니 학교에서 AI 금지 공지를 띄워 봤자 별 소용이 없겠다는 쪽으로 생각이 기울었다. 막는다고 안 쓰나. 영문 초록의 대략적인 맥락을 파악하거나 파이썬 문법 오류를 잡을 때 도움받는 것까지 막을 이유도 없다. 정작 껄끄러운 건 자기가 제출하는 글에 무슨 근거가 들어갔는지 한 번도 확인해 보지 않고 그대로 복사해 옮기는 습관이다.
>
> 채점 방식을 살짝 비트는 편이 훨씬 현실적이다. 리포트 세 장 받고 끝내는 대신, 제출 다음 주 수업 시간에 무작위로 몇 명만 뽑아 본인이 인용한 자료 두 개를 3분씩 설명해 보라고 하면 된다. 직접 읽고 쓴 학생이면 더듬거리더라도 핵심 논지는 대충 입에서 나오기 마련이니까. 금지 규정 열 줄 늘리는 것보다 짧은 구술 확인 한 번이 더 확실하게 먹힌다.

- **v3.0 Upgrades Demonstrated:** Fixes v2.0's orthography risks (`일찍 끝내 줬구나`, `띄워 봤자`, `별 소용이 없겠다는`, `확인해 보지 않고`, `설명해 보라고`), eliminates `"자체가 아니라"` antithesis, and pairs crisp short single-clause beats (`막는다고 안 쓰나.`) with 70-character multi-clause sentences.

---

## Pair 3 — `A2` Academic & Analytical Term Report (`배달 플랫폼 무료배달 경쟁과 비용 전가 구조`)

### ❌ BEFORE (Default LLM — Broad Preface, Balanced clichés & Passive Hanja)
> 최근 배달 플랫폼 시장에서의 무료배달 경쟁은 소비자 후생과 자영업자의 수익성 측면에서 심각한 사회적 논쟁으로 대두되고 있다. 무료배달 서비스의 도입은 소비자의 배달비 부담을 완화시켜 주문 빈도를 증가시키는 긍정적인 영향을 미칠 수 있다. 그러나, 이러한 비용 구조의 변화는 영세 자영업자들에게 수수료 인상이라는 부담으로 작용할 수 있다는 문제점이 부각되고 있다. 따라서, 플랫폼 기업과 소상공인이 상생할 수 있는 다각도의 수수료 개선 방안을 강구해야 할 것이다.

### ✅ AFTER (`A2` v3.0 — Zero Casual Scars, Narrow Incentive Mechanism & Boundary Qualification)
> 배달앱 점유율 경쟁이 '무료배달' 정액제로 옮겨 가면서 외식업 점주가 떠안는 정산 구조도 크게 뒤바뀌었다. 소비자 결제 화면에서만 배달비가 0원으로 찍힐 뿐이다. 기존에는 거리나 기상 할증에 따라 고객과 나누어 내던 건당 배달 단가가 요금제 개편 이후 점주 정산금에서 고정액으로 먼저 빠지는 데다, 중개 수수료율까지 할인 전 매출 총액에 매겨지면서 주문량이 늘어도 순이익은 오히려 깎인다.
>
> 영세 매장이 수수료 부담을 피하려고 자체 배달이나 포장 전용 요금제로 돌아서기도 쉽지 않다. 무료배달 배지가 달리지 않은 가게는 앱 첫 화면 기본 필터에서 후순위로 밀려나 저녁 피크 시간대 신규 주문 유입 자체가 사실상 끊기기 때문이다. 개별 점주에게 요금제 선택권이 없는 셈이다. 결국 객단가가 낮은 소형 매장은 건당 고정 차감액을 메우려고 홀 가격보다 앱 메뉴 가격을 따로 올리는 이중 가격제로 내몰린다.
>
> 중개 수수료율 상한만 묶어 두면 플랫폼이 차액을 정액 배달비나 상단 노출 광고 단가로 옮겨 매기면 그만이라 약발이 먹히기 어렵다. 정산 명세서에서 중개료와 실비 배달 원가를 분리 공시하지 않는 한 비용 전가는 형태만 바꾼 채 되풀이될 수밖에 없다.

- **v3.0 Upgrades Demonstrated:** Pure analytical `해라체` (`0` personal anecdotes, `0` `-더라/-거든`, `0` fragments); active Korean analytical predicates (`뒤바뀌었다`, `깎인다`, `밀려나 ~ 끊기기 때문이다`, `내몰린다`, `되풀이될 수밖에 없다`); asymmetric 3-paragraph layout; explicit policy boundary condition instead of `"상생 방안을 강구해야 할 것이다"`.

---

## Pair 4 — `B1` Narrative Cover Letter (`자기소개서`: 물류 스타트업 발주 정산 경험)

### ❌ BEFORE (Default LLM — Empty Virtue Claims & Translationese Causatives)
> 지난 여름 물류 스타트업에서의 인턴십을 통해 실무 역량과 문제 해결 능력을 크게 함양할 수 있었습니다. 다양한 거래처의 데이터를 통합하는 과정에 있어 빈번한 오류가 발생하였으나, 면밀한 원인 분석을 통해 엑셀 프로세스를 개선시켜 업무 효율성을 크게 제고하는 데 기여하였습니다. 이러한 경험을 바탕으로 입사 후에도 혁신적인 자세로 조직의 시너지 창출에 이바지하겠습니다.

### ✅ AFTER (`B1` v3.3 — High-Burstiness `합쇼체`, Operational Artifacts, Zero Fragments & Present-Tense Closer)
> 작년 여름 물류 스타트업에서 두 달 남짓 발주 정산 아르바이트를 맡았습니다. 마감은 매일 오후 네 시였죠. 첫 주에는 거래처 열두 곳에서 제각각 보내오는 엑셀 시트를 일일이 복사해 옮기다가 수량 오기를 두 번이나 냈습니다. 냉장 품목의 박스와 낱개 단위가 뒤섞여 들어오는 날에는 마감 30분 전까지 창고 담당자분께 확인 전화를 세 통씩 돌려야 했거든요.
>
> 원인은 뜻밖에 단순하더군요. 둘째 주 주말에 기존 정산표를 하나씩 뜯어보다 보니 거래처별 품목 코드 끝에 눈에 잘 띄지 않는 공백 한 칸이 끼어 있어 VLOOKUP 함수가 연달아 #N/A 오류를 뱉고 있었습니다. 월요일 아침에 출근하자마자 TRIM 함수로 공백부터 지워 두고 단위 변환 열을 왼쪽에 따로 빼서 현장 반장님께 검수를 받았습니다. 거창한 자동화까지는 아니어도 그 주 수요일부터는 세 시 반 전에 정산이 끝나기 시작했지요.
>
> 비로 배송이 밀린 날에는 메일 회신만 기다리다간 출고 시각을 놓칠 듯해 곧바로 통화해 변경 수량을 받아 적고 야간 조에 인계해 두었습니다. 그 뒤로 지금도 새 거래처 파일을 받으면 집계 수식부터 걸지 않고 품목 코드 뒤 공백과 단위 열부터 먼저 훑어봅니다.

- **v3.3 Upgrades Demonstrated:** Enforces the v3.3 **`B1` Burstiness Floor** (crisp `10–22ch` polite pivots: `마감은 매일 오후 네 시였죠.`, `원인은 뜻밖에 단순하더군요.`), caps consecutive `-습니다` at **max 2** via `-였죠 / -거든요 / -더군요 / -이지요`, eliminates both nominal fragments and `"입사 후 ~하겠습니다"` pledge closers in favor of a present-tense concrete work habit, and maintains **0 spellchecker errors** (`복사해 옮기다가`, `검수를 받았습니다`, `받아 적고`).

---

## Pair 5 — `B2` Workplace Business Email (`비즈니스 이메일`: 정산 API 테스트 환경 전달 지연 및 우회 검증 안내)

### ❌ BEFORE (Default LLM — Stiff Epistolary Clichés & Vague Apologies)
> 안녕하세요. 귀사의 무궁한 발전을 기원합니다. 다름이 아니오라 금주 수요일로 예정되어 있던 분기 정산 대시보드 API 업데이트 전달에 관하여 일정 지연이 발생하게 되어 안내드리고자 합니다. 내부 보안 검토 절차에 있어 추가적인 시간이 소요될 수 있는 점 너그러운 양해 부탁드립니다. 조속히 작업을 마무리하여 업무에 차질이 없도록 최선의 노력을 다하겠습니다. 감사합니다.

### ✅ AFTER (`B2` v3.3 — Folded Colleague Opener, `14–25ch` Contrast, Max-2 `-니다` & Zero Apology Boilerplate)
> 최윤성 팀장님, 정산플랫폼팀 김도현입니다. 수요일 오전 열 시로 잡았던 3분기 정산 대시보드 신규 API 테스트 엔드포인트 전달이 금요일 오후 두 시로 이틀 밀려 먼저 말씀드립니다.
>
> 어제 보안성 심의에서 세금계산서 식별자 마스킹 규격이 바뀌었습니다. 응답 스키마 수정에만 이틀이 꼬박 걸리네요. 금요일 오픈 전까지 화면 연동 로직부터 미리 맞춰 보실 만하도록 바뀐 필드 규격이 반영된 샘플 JSON 파일 세 건과 상태 코드표를 함께 첨부해 드렸으니 우선 참고해 주십시오. 첨부 문서 2쪽 표의 세 번째 열을 기준으로 파서 매핑부터 확인해 두시면 본서버 연결이 훨씬 수월합니다.
>
> 샘플 파일을 먼저 적용해 보시다가 필드 타입이 안 맞거나 추가로 필요한 항목이 있으면 언제든 회신해 주세요.

- **v3.3 Upgrades Demonstrated:** Uses the v3.3 **Colleague Folded Opener** (no stiff two-part `안녕하세요. ~입니다.` template and zero customer-service apology clichés like `불편을 드리게 된 점 사과드립니다`/`양해 부탁드립니다`), embeds a crisp `14–25ch` sentence (`응답 스키마 수정에만 이틀이 꼬박 걸리네요.`), caps consecutive `-니다` at **max 2**, illustrates the natural working-level **Peer `합쇼체 + 해요체`** blend (for formal executive/external notices, swap `-네요`/`-해 주세요` to `-입니다`/`-해 주십시오`), and keeps **0 spellchecker errors** (`첨부해 드렸으니`, `확인해 두시면`, `적용해 보시다가`).

---

## Pair 6 — `C` Casual Blog & Community Review (`일상/리뷰`: 주말 카페 방문기)

### ❌ BEFORE (Default LLM — Brochure Adjectives & `전반적으로` Summary)
> 최근 성수동에 새로 오픈한 카페에 방문해 보았습니다. 전반적으로 깔끔하고 세련된 인테리어가 매우 인상적이었으며, 시그니처 라떼 역시 깊은 풍미를 느낄 수 있었습니다. 다만, 주말에는 웨이팅이 다소 길 수 있다는 점은 아쉬웠습니다. 그럼에도 불구하고, 분위기 좋은 공간을 찾으시는 분들께 적극 추천드리고 싶습니다.

### ✅ AFTER (`C` v3.0 — Lived Associative Flow, Sensory Friction & Zero Fake-Slang Wallpaper)
> 토요일 오후 두 시쯤 성수동 골목 돌다가 다리 아파서 그냥 눈에 띈 카페 하나 들어갔어요. 간판이 손바닥만 해서 그냥 지나칠 뻔했거든요. 문 열자마자 원두 볶는 냄새보다 에어컨 냉기가 확 밀려오던데, 하필 창가 자리에 앉았더니 목 뒤로 찬 바람이 바로 꽂혀서 10분 만에 안쪽 구석 테이블로 옮겼습니다.
>
> 대표 메뉴라길래 크림 올라간 라떼를 시켜봤어요. 첫 모금은 고소하고 묵직한데, 아니 좀 더 정확히 말하면 위에 얹힌 크림만 진하고 아래쪽 커피는 얼음이 빨리 녹아서 살짝 밍밍한 편이더라고요. 진한 맛 좋아하시는 분이면 샷 추가를 미리 말씀하시는 게 나을 듯해요. 정작 기대 안 하고 곁들여 집어 온 소금빵이 바닥까지 바삭해서 다음엔 커피 말고 빵 포장하러 다시 들를까 싶습니다.

- **v3.0 Upgrades Demonstrated:** Associative lived order without `장점 / 단점 / 총평` listicle headers; natural particle ellipsis (`골목 돌다가`, `다리 아파서`, `문 열자마자`); genuine physical friction; mid-sentence spoken recalibration (`아니 좀 더 정확히 말하면`) without `솔직히` openers or `ㅋㅋ` slang wallpaper.
