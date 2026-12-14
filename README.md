![TrustMeBro — Source? Trust me, bro.](brand/cover.svg)

# TrustMeBro Nano · 182K

*Intelligence is optional. Grammar is mandatory.*

据可靠消息，雨水的学历足以改变整个哲学界。<sup><a href="#source">[1]</a></sup>

What happens when a model learns how to defend a conclusion without learning whether it makes sense? This 182,272-parameter bilingual Transformer writes three-sentence arguments in Chinese or English. It runs on a CPU with Python and NumPy.

> 沉思之后我们发现，所谓海底邮局，其实是怀疑与雨水的学历之间的较量。更值得注意的是，雨水的学历往往会出租怀疑。也正因如此，按照本季度的指导原则，我们只好重新定义海底邮局。

> Through the telescope, the only evidence for the night train is a ceremonial bowl of distance. In practice, a ceremonial bowl of distance may reimburse the signal. By way of a solution, in spite of the disputed schedule, the only remedy is to recruit a pension for lost afternoons.

## Run locally

Use a fresh virtual environment. The reference environment used Python 3.14.7 and NumPy 2.5.5.

```sh
python -m venv .venv
# Windows PowerShell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe server.py --open
```

On Linux or macOS, substitute `.venv/bin/python` for `.venv\Scripts\python.exe`. Open http://127.0.0.1:18765/ if a browser does not open. Press Ctrl+C to stop the foreground server. Windows users can also use Start.cmd and Stop.cmd after installing dependencies. The UI has independent interface and output languages. Generation is local and does not require an AI service.

### Generate the examples

```python
from infer import generate

print(generate("海底邮局", style="哲学", length=3, absurd=100,
               conflict=0, seed=42, lang="zh")["text"])
print(generate("the night train", style="科学", length=3, absurd=100,
               conflict=0, seed=42, lang="en")["text"])
```

Style keys are 学术 (academic), 哲学 (philosophy), 经济 (economics), 科学 (science) and 纯荒诞 (absurd). Use 3–18 sentences, 0–100 for each control, and 0.5–1.4 for temperature. A seed fixes the sampling sequence for a given environment. The controls set the rounded number of sentences carrying each flag.

## What the network learns

The model predicts a sequence of phrases, including a topic slot. Its attention spans a paragraph. It can carry a noun phrase from one sentence to the next. The renderer inserts the topic verbatim and ranks sampled paragraphs for continuity and variety. The vocabulary comes from two separately authored synthetic generators. They do not run during inference. Free-form chat, factual answers and semantic understanding of arbitrary topics are outside the scope of this experiment.

See the [model card](MODEL_CARD.md), [paired examples](SAMPLES.md), [comparison results](comparisons.json) and [reference tests](metrics.json). The slogan states a goal. Awkward modifiers and repeated English phrases still occur.

## Reproduce the training

In the activated environment, run `python reproduce.py --retrain-parent --output-dir reproduction` from this directory. Choose a new directory. The script regenerates the synthetic splits, trains the parent from random initialization, runs the three continuation rounds, exports GGUF and evaluates the results. Omit `--retrain-parent` to start from the bundled parent checkpoint. The script writes to a separate workspace. Exact weights may vary across BLAS versions and processors. The original checkpoints and evaluation logs are included. Standalone training scripts write into their working directory.

## GGUF and Ollama

Use `TrustMeBro-Nano-182K.gguf` for llama.cpp and `TrustMeBro-Nano-182K-Ollama.gguf` with the included Modelfile. The latter adds byte fallback entries. To import locally, run these commands in this directory with Ollama running.

```sh
ollama create trustmebro:nano -f Modelfile
ollama run trustmebro:nano "<en><academic><A1><C0>"
ollama run trustmebro:nano "<zh><science><A1><C1>"
```

The raw runtimes generate one sentence with a literal `<主题>` slot. The Python app handles topic insertion, paragraph control markers and punctuation. The [Ollama guide](OLLAMA.md) explains the control syntax.

## 中文说明

这是一个从随机初始化开始训练的中英文微型 Transformer。它会模仿正经论证的语气，故意写出荒诞的因果关系。安装依赖后可在 Windows 双击 Start.cmd，使用完毕双击 Stop.cmd。主题建议输入名词短语。每段最多三句共享上文，模型不会理解任意新主题的含义。需要完整文章时请使用 Python 界面。

## License

[MIT](LICENSE) covers the original code, documentation, vocabulary, examples and weights. Python, NumPy, llama.cpp and Ollama are separate dependencies subject to their own licenses.


<a id="source"></a>
### References

[1] Trust me, bro.
