# 새 결제나 API 키 없이 쓸 수 있는 AI

**2026-12-23**에 각 회사의 공식 안내 페이지로 확인했다. 가입하거나 로그인해서 써 본 것은 아니다. 요금제는 자주 바뀌니 쓰기 전에 페이지를 다시 연다. "숫자 없음"은 회사가 숫자를 밝히지 않았다는 뜻이다. `[미확인]`은 공식 페이지에 없거나 그 페이지를 읽지 못했다는 뜻이다. 가입할지는 사용자가 정하고, 가입도 사용자가 한다.

**자료 규칙**(SKILL.md "늘 지키는 규칙"): 사용자가 설정을 직접 보고 학습을 끄기 전에는 인터넷에 공개해도 괜찮은 글만 보낸다. "끌 수 있다"는 보통 때의 이야기다. 안전 문제로 표시된 대화나 사용자가 평가한 대화는 그래도 쓸 수 있고, 약관은 나라와 계정에 따라 다르다. 어느 약관이 적용되는지 분명하지 않으면 학습이 켜진 것으로 본다.

## 웹이나 앱 채팅 (chat 길)

| AI | 회사 아이디 | 무료 한도 | 글을 학습에 쓰나 | 참고 |
|---|---|---|---|---|
| [ChatGPT 무료](https://help.openai.com/en/articles/9275245-chatgpt-free-tier-faq) | `openai` | 일상 글 대화는 남용 방지 범위에서 "무제한", [파일은 하루 3개까지](https://help.openai.com/en/articles/8555545-file-uploads-faq), 붐비면 더 적게 | [기본으로 쓴다](https://help.openai.com/en/articles/5722486-how-your-data-is-used-to-improve-model-performance). 끌 수 있다 | [요금제 페이지](https://learn.chatgpt.com/docs/pricing.md)에는 Codex CLI가 Plus부터 나오고, 무료에는 데스크톱 앱만 나온다 |
| [Claude 무료](https://claude.com/pricing) | `anthropic` | 5시간과 한 주 단위로 제한, 숫자 없음 | [허락하면 쓴다](https://privacy.claude.com/en/articles/10023580)(설정의 개인정보. 기본값 [미확인]). 허락하지 않아도 안전 검토로 표시된 대화와, 엄지 버튼으로 평가한 대화는 쓸 수 있다 | Claude Code는 들어 있지 않다 |
| [Gemini 앱](https://support.google.com/gemini/answer/16275805) | `google` | "표준 한도", 숫자 없음 | [쓰고, 일부는 사람이 읽는다](https://support.google.com/gemini/answer/13594961). 학습은 끌 수 있지만, 그래도 일부 대화는 사람이 읽을 수 있다 | |
| [Google AI Studio](https://ai.google.dev/gemini-api/terms) | `google` | 숫자 없음 | 무료로 쓰면 쓰고, 사람이 읽을 수 있다. 약관에 **끄는 방법이 없다**. 유럽경제지역, 스위스, 영국에서 쓰거나, 결제가 켜진 Cloud 프로젝트가 있는 계정이나 Workspace 기업 계정이면 유료 쪽 자료 규칙(제품 개선에 쓰지 않음)이 적용된다 | 약관은 18세 이상만, 소비자용이 아니라 일이나 사업 목적의 개발자용이라고 하고, 민감하거나 비밀인 정보와 개인정보를 넣지 말라고 한다 |
| [Grok](https://grok.com/pricing) | `xai` | "제한", 숫자 없음 | [쓸 수 있다](https://grok.com/help/security-and-privacy/privacy). 이 페이지는 코딩 도구를 설명한 것이고, 채팅에서 끄는 설정은 [미확인] | 명령줄 도구를 무료로 쓸 수 있는지는 [미확인] |
| [Meta Muse](https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/) | `meta` | "사용 한도", 숫자 없음 | 사용자가 정한다. 기본값 [미확인] | [한국에는 2026년 12월 10일에 나왔다](https://about.fb.com/ko/news/2026/12/meta-muse-launch-in-korea/). 기본 기능은 무료, 많이 쓰면 유료 요금제 |
| [Mistral Vibe](https://mistral.ai/pricing/)(옛 Le Chat) | `mistral` | "제한", 숫자 없음 | [기본으로 켜져 있다](https://help.mistral.ai/en/articles/455207-can-i-opt-out-of-my-input-or-output-data-being-used-for-training). 끌 수 있다 | 기본으로 EU에 저장한다. 명령줄 무인 호출에는 API 키가 필요하다 |
| [DeepSeek 앱](https://www.deepseek.com/en/download/) | `deepseek` | 숫자 없음 | [쓴다](https://cdn.deepseek.com/policies/en-US/deepseek-privacy-policy.html). 방침에 거부할 권리는 나오지만 방법은 [미확인] | 중국에 저장한다 |
| [Kimi](https://www.kimi.com/en/help/others/chat-issues) | `moonshot` | 기간마다 한도, 숫자 없음 | [쓸 수 있다](https://www.kimi.com/en/help/others/data-usage). 고객 지원에 메일을 보내 끈다. 본인 확인 뒤 영업일로 1~5일이 걸리므로, 됐다는 답이 올 때까지는 켜진 것으로 본다 | 중국에 저장한다 |
| [Z.ai 채팅](https://chat.z.ai/)(GLM) | `zhipu` | 숫자 없음. 무료라고 분명히 적은 페이지는 찾지 못했다 [미확인] | [식별 정보를 지운 뒤 쓴다](https://docs.z.ai/legal-agreement/privacy-policy). 끌 수 있다 | 싱가포르에서 처리한다 |
| [업스테이지 솔라 플레이그라운드](https://console.upstage.ai/docs/models/solar-pro-4) | `other-upstage` | "무료로 써 보기", 숫자 없음 | [쓸 수 있다](https://www.upstage.ai/privacy-policy) | 한국 회사. 브라우저에서만 된다 |

확인하지 못해 무료로 적지 않은 것: Qwen Chat(페이지를 읽지 못함), MiniMax, Amazon Nova, LG ChatEXAONE.

## 명령줄 (cli 길)

| 도구 | 회사 아이디 | 무료 한도 | 참고 |
|---|---|---|---|
| [Antigravity CLI](https://antigravity.google/pricing/)(`agy -p`) | `google` | 한 주 단위 한도, 숫자 없음 | 무료에는 최상위가 아닌 가벼운 Gemini 모델이 들어 있다. 대화를 활용하는지, 어디서 끄는지는 연결한 페이지에 없다 [미확인]. 설정에서 찾아보고, 꺼진 것을 볼 때까지는 켜진 것으로 다룬다 |
| [opencode 무료 모델](https://opencode.ai/docs/zen)(`opencode run`) | 고른 모델을 학습시킨 회사 | "한정된 기간", 숫자 없음 | 계정 없이 무료로 되는지는 [미확인]. 이것 때문에 결제 정보나 자동 충전을 넣지 않는다. 학습에 쓰는지는 모델마다 다르니 그 모델 줄을 읽는다. 계획 모드도 셸 명령을 돌릴 수 있어 쓰기를 막지 못한다 |
| [Kiro](https://kiro.dev/pricing/) | 고른 모델을 학습시킨 회사, 흔히 `anthropic` | 한 달 50크레딧 | 그 회사가 명단에 이미 있으면 새 회사가 늘지 않는다. 명령줄을 무료로 쓸 수 있는지는 [미확인] |

## 내 컴퓨터에서 (local 길)

| 도구 | 비용 | 참고 |
|---|---|---|
| [Ollama](https://docs.ollama.com/faq) | 무료, 로컬 사용은 한도 없음 | 로컬로 돌리면 Ollama가 글을 보지 않는다고 안내한다. 태그가 `cloud`로 끝나는 모델은 로컬이 **아니다**. OpenAI(gpt-oss), Google(Gemma), Meta(Llama), Mistral, Alibaba(Qwen), DeepSeek, Microsoft(Phi), LG(EXAONE) 등의 공개 모델이 있다. [gpt-oss 20b](https://ollama.com/library/gpt-oss)는 내려받는 크기가 14GB이고 메모리가 16GB쯤 필요하다 |
| [LM Studio](https://lmstudio.ai/docs/app/offline) | 개인·업무 모두 무료 | 모델을 내려받은 뒤에는 인터넷 없이 된다. LM Link를 켜 두면 내 다른 기기가 답할 수 있으니, 비공개 글을 보내기 전에 끈다(`cli-recipes.md`). 메모리 16GB를 권한다 |

## 새 회사로 세지 않는 것

- **GitHub Copilot 무료, Microsoft Copilot, Perplexity 무료**: 다른 회사 모델을 돌리거나 모델을 스스로 고르고, 무료에서는 사용자가 고를 수 없다. 답한 모델을 누가 학습시켰는지 모르면 채점할 수 없으니 조사에만 쓴다.
- **다른 연구소의 공개 모델을 더 다듬은 모델**: 원래 모델을 학습시킨 연구소의 것이다.

## 이제 무료가 아니거나 키가 필요한 것

- **개인 구글 계정으로 쓰는 Gemini CLI**: [2026년 6월 18일에 끝났다](https://github.com/google-gemini/gemini-cli/discussions/28017).
- **Qwen Code 무료 로그인**: 2026년 4월 15일에 끝났다(Qwen Code 문서의 약관·개인정보 페이지).
- **OpenRouter 무료 모델, LG K-EXAONE API, Mistral Vibe 무인 호출**: API 키가 필요하다. 사용자에게 이미 키가 있고 쓰겠다고 할 때만 쓴다.
