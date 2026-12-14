# TrustMeBro<sup>[1]</sup> · Nano 182K

> **Source?** Trust me, bro.

*Intelligence is optional. Grammar is mandatory.*

A tiny bilingual Transformer for Chinese and English absurdist prose. It writes confidently about things like the academic qualifications of rain. Use it for creative writing or to study a small decoder trained from scratch. Its output is deliberately unreliable.

> 沉思之后我们发现，所谓海底邮局，其实是怀疑与雨水的学历之间的较量。更值得注意的是，雨水的学历往往会出租怀疑。也正因如此，按照本季度的指导原则，我们只好重新定义海底邮局。

> Through the telescope, the only evidence for the night train is a ceremonial bowl of distance. In practice, a ceremonial bowl of distance may reimburse the signal. By way of a solution, in spite of the disputed schedule, the only remedy is to recruit a pension for lost afternoons.

## Running the model

Use Python with NumPy for topic insertion, paragraph generation and all five styles. Download the files together, install the dependency from `requirements.txt` and run this in the project directory. The Chinese style keys work in either output language.

```python
from infer import generate

print(generate("海底邮局", style="哲学", length=3, absurd=100,
               conflict=0, seed=42, lang="zh")["text"])
print(generate("the night train", style="科学", length=3, absurd=100,
               conflict=0, seed=42, lang="en")["text"])
```

The full [source code, training pipeline and local UI](https://github.com/loadingsquirrel/TrustMeBro-LM) are available as a separate project. The native weights use NumPy NPZ. The project uses a custom phrase vocabulary and inference code. A standard Transformers chat pipeline cannot interpret these checkpoints directly.

## Architecture and training

- 182,272 trainable parameters, 784 shared vocabulary entries, two decoder blocks, four attention heads and hidden width 64. RoPE, RMSNorm with fixed unit scales and SwiGLU. No third-party pretrained weights.
- The first model was trained for 3,600 updates from random initialization on independently authored synthetic Chinese and English sentences. Stage 2 added 6,600 CPU updates on paragraphs, including an extra loss weight for referring back to a previously mentioned noun phrase. Stage 2 sampled 1,549,955 Chinese and 1,549,371 English target tokens.
- The training buffer holds 44 positions. The native decoder uses an opening sentence, a continuation and a conclusion, with control tokens between them. Each paragraph has its own context. The renderer ranks five sampled candidates per paragraph for variety and continuity. It substitutes the supplied topic into a generated slot. It does not reason about the meaning of a new topic.
- The F32 GGUF export uses the llama architecture with 64 positions declared for runtime compatibility. The sentence prompts `<zh><science><A1><C1>` and `<en><academic><A1><C0>` show the required control syntax. A and C are binary absurdity and contradiction flags. A raw completion may contain the literal slot `<主题>`. Four greedy first sentences matched the NumPy model in llama.cpp b13170. This test does not cover the full Python paragraph renderer.

## Evaluation and limitations

| Stage 2 measure | Chinese | English |
|---|---:|---:|
| Held-out negative log likelihood per target phrase | 0.986 | 1.042 |
| Correct next reference with an intact prefix | 239/239 | 243/243 |
| Correct next reference after shuffling the first sentence | 15/239 | 12/243 |
| Generated sentences found verbatim in training after topic masking | 13.17% | 15.50% |

The reference test evaluates local copying on a restricted synthetic subset with the correct preceding text supplied. It does not measure general reasoning or fluency. The exact-match test uses 600 sentences per language from 100 six-sentence articles across five topics, five styles and four control combinations. Training and held-out examples share vocabulary and constructions. English three-word repetition rose from 13.03% in the parent to 14.52% in Stage 2. Chinese modifiers can become crowded. Use singular noun phrases in English. No independent human grammaticality scores are available.

## License

MIT applies to the original code, documentation, synthetic examples, vocabulary and model weights in this release. Third-party runtimes retain their own licenses.

## Ollama adapter

The separate TrustMeBro-Nano-182K-Ollama.gguf export includes 256 untrained byte fallback entries using copies of the padding vectors to support server retokenization. The original learned arrays are unchanged. Use the supplied Modelfile. Ollama 0.40.22 on Windows CPU matched the four greedy first-sentence checks after removing stop punctuation. The Ollama runtime does not insert the topic for you.

---

[1] Trust me, bro. This footnote is a joke. See the evaluation results for measured claims.
