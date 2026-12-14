# TrustMeBro<sup>[1]</sup> · Nano 182K

> **Source?** Trust me, bro.

*Intelligence is optional. Grammar is mandatory.*

A miniature Chinese and English absurdist prose generator trained from scratch. This edition produces one sentence. It uses four adjacent control tokens instead of a chat prompt.

| Prompt | Output |
|---|---|
| `<zh><science><A1><C1>` | Chinese, scientific, absurd and contradictory |
| `<en><academic><A1><C0>` | English, academic, absurd |
| `<zh><philosophy><A1><C0>` | Chinese, philosophical, absurd |
| `<en><economics><A1><C1>` | English, economic, absurd and contradictory |

Use `<absurd>` for the fifth style. Choose A0 or A1 for absurdity, C0 or C1 for contradiction. Keep the angle brackets and omit spaces. Arbitrary chat messages are unsupported.

The literal `<主题>` is a slot for your topic. Replace it with a noun phrase. Sentence-ending punctuation is consumed by the stop rule. Use the [Python app](https://github.com/loadingsquirrel/TrustMeBro-LM) to fill the slot automatically and assemble paragraphs. Do not use generated claims as facts.

The native model has 182,272 trained parameters and a 784-entry vocabulary. The Ollama F32 export adds 256 byte fallback entries backed by copies of the padding vectors for server tokenization. These entries were not trained. Four greedy single-sentence prompts were checked on Ollama 0.40.22 for Windows CPU against NumPy output. The Ollama export implements no multi-turn dialogue.

MIT · Copyright (c) 2026 loadingsquirrel

---

[1] Trust me, bro. This footnote is a joke. See the evaluation results for measured claims.
