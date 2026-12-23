# AIs that can be used without a new payment or an API key

Checked on **2026-12-23** on the providers' own pages, without signing in to any of them. Plans change often: open the page again before you rely on a row. "No number" means that the provider gives none. `[unverified]` means that the provider's page did not say it or could not be read. Signing up for any of these is the user's choice and the user does it.

**Data rule** (SKILL.md, "Hard rules"): only text the user would be willing to publish, until they have looked at the setting and turned training off. "Can be turned off" covers ordinary use only: a provider may still use chats flagged for safety or rated by the user, and terms differ by country and account. Whenever it is unclear which terms apply, treat training as on.

## Web or app chat (chat lane)

| AI | Company id | Free limit | May train on the text | Notes |
|---|---|---|---|---|
| [ChatGPT Free](https://help.openai.com/en/articles/9275245-chatgpt-free-tier-faq) | `openai` | Everyday text "unlimited" within abuse safeguards; [up to 3 file uploads a day](https://help.openai.com/en/articles/8555545-file-uploads-faq), fewer at busy times | [Yes by default](https://help.openai.com/en/articles/5722486-how-your-data-is-used-to-improve-model-performance); can be turned off | The [plan page](https://learn.chatgpt.com/docs/pricing.md) lists Codex CLI from Plus up; on Free it lists the desktop app only |
| [Claude Free](https://claude.com/pricing) | `anthropic` | Limited every 5 hours and every week, no number | [If you allow it](https://privacy.claude.com/en/articles/10023580) (Settings, Privacy; default [unverified]). Also, without that choice, conversations flagged for safety review, and conversations you rate with the thumbs buttons | Claude Code is not included |
| [Gemini app](https://support.google.com/gemini/answer/16275805) | `google` | "Standard limits", no number | [Yes, and people review some chats](https://support.google.com/gemini/answer/13594961); training can be turned off, but people may still read some chats | |
| [Google AI Studio](https://ai.google.dev/gemini-api/terms) | `google` | No number | Yes on unpaid use, and people may read it; the terms name **no way to turn it off**. The paid data terms (not used to improve products) apply instead in the EEA, Switzerland and the UK, and to an account with a Cloud project with active billing or a Workspace enterprise account | The terms ask for age 18 or over, are for developers with a professional or business purpose, not consumer use, and say not to submit sensitive, confidential or personal information |
| [Grok](https://grok.com/pricing) | `xai` | "Limited", no number | [Possible](https://grok.com/help/security-and-privacy/privacy). That page describes its coding tool; the setting for the chat is [unverified] | Free use of its command-line tool [unverified] |
| [Meta Muse](https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/) | `meta` | "Usage limit", no number | Set by the user; default [unverified] | [Open in South Korea since December 10, 2026](https://about.fb.com/ko/news/2026/12/meta-muse-launch-in-korea/); basic features free, paid plans for heavier use |
| [Mistral Vibe](https://mistral.ai/pricing/) (was Le Chat) | `mistral` | "Limited", no number | [On by default](https://help.mistral.ai/en/articles/455207-can-i-opt-out-of-my-input-or-output-data-being-used-for-training); can be turned off | Stored in the EU by default. Its command-line tool needs an API key for one-shot calls |
| [DeepSeek app](https://www.deepseek.com/en/download/) | `deepseek` | No number | [Yes](https://cdn.deepseek.com/policies/en-US/deepseek-privacy-policy.html); the policy gives a right to opt out, how is [unverified] | Stored in China |
| [Kimi](https://www.kimi.com/en/help/others/chat-issues) | `moonshot` | A limit per period, no number | [Possible](https://www.kimi.com/en/help/others/data-usage); turned off by e-mail to support, who check who you are and then take 1 to 5 working days; until they say it is done, treat it as on | Stored in China |
| [Z.ai chat](https://chat.z.ai/) (GLM) | `zhipu` | No number; no page read says plainly that it is free [unverified] | [Yes, after removing identifiers](https://docs.z.ai/legal-agreement/privacy-policy); can be turned off | Processed in Singapore |
| [Upstage Solar playground](https://console.upstage.ai/docs/models/solar-pro-4) | `other-upstage` | "Free to try", no number | [Possible](https://www.upstage.ai/privacy-policy) | A Korean company; browser only |

Not confirmed, so not listed as free: Qwen Chat (its pages could not be read), MiniMax, Amazon Nova, LG ChatEXAONE.

## Command line (cli lane)

| Tool | Company id | Free limit | Notes |
|---|---|---|---|
| [Antigravity CLI](https://antigravity.google/pricing/) (`agy -p`) | `google` | A weekly quota, no number | The free plan has lighter Gemini models, not the top one. Whether interactions are used, and the switch for it, is not on the linked page [unverified]: look in its settings, and until it is seen off treat it as on |
| [opencode free models](https://opencode.ai/docs/zen) (`opencode run`) | the company that trained the chosen model | "Limited time", no number | Free use without an account [unverified]; do not add billing or auto top-up for it. Whether text is used for training differs per model: read its line. Its plan agent can still run shell commands, so it does not block writes |
| [Kiro](https://kiro.dev/pricing/) | the company that trained the chosen model, often `anthropic` | 50 credits a month | Adds no new family if that company is already on the roster. Free use of the command line [unverified] |

## On the user's own computer (local lane)

| Tool | What it costs | Notes |
|---|---|---|
| [Ollama](https://docs.ollama.com/faq) | Free, no limit for local use | Its FAQ says prompts are not seen by Ollama when run locally. Tags ending in `cloud` are **not** local. Open-weight models from OpenAI (gpt-oss), Google (Gemma), Meta (Llama), Mistral, Alibaba (Qwen), DeepSeek, Microsoft (Phi), LG (EXAONE) and others. [gpt-oss 20b](https://ollama.com/library/gpt-oss) is a 14 GB download and needs about 16 GB of memory |
| [LM Studio](https://lmstudio.ai/docs/app/offline) | Free for personal and work use | Works offline once a model is downloaded. With LM Link on, another of your devices may answer: turn it off before private text (`cli-recipes.md`). 16 GB of memory recommended |

## Do not count these as a new company

- **GitHub Copilot Free, Microsoft Copilot, Perplexity Free**: they run other companies' models or choose the model themselves, and the free plans do not let you pick it. Without knowing who trained the model that answered, they cannot score; use them for research.
- **A model tuned on another lab's open weights** belongs to the lab that trained the original.

## No longer free, or needs a key

- **Gemini CLI with a personal Google account**: [ended June 18, 2026](https://github.com/google-gemini/gemini-cli/discussions/28017).
- **Qwen Code free sign-in**: ended April 15, 2026 (Qwen Code documentation, "Terms and Privacy" page).
- **OpenRouter free models, LG K-EXAONE API, Mistral Vibe one-shot calls**: these need an API key. Use them only if the user already has one and wants to.
