# AI Engineering Job Market Trends - Appendix

Detailed tables, cluster signatures, methodology, and reproduction notes for [the trends summary](07-trends.md).

## Data and methodology

11 scrapes of builtin.com, each an independent cross-section:

- Feb 4: 895 postings
- Feb 27: 870
- Mar 27: 680
- Apr 22: 645
- May 29: 919
- Jun 25: 888
- Jul 22: 846
- Aug 25: 1,222
- Sep 23: 1,086
- Nov 6: 1,709
- Dec 17: 1,495

Total: 11,255 postings. Job IDs do not overlap between scrapes, so I treat each month as a fresh sample of the market. Percentages are the share of postings (within a given denominator) whose structured skill / use-case / title fields match.

Roles are tagged ai-first (the core AI engineer), ai-support (software/ML/data roles with AI scope), ml-first (traditional ML), or unknown. The headline analyses run within ai-first unless noted, since that is where the role is actually being defined.

Extraction runs on `model: glm-5.2` with `prompt_sha: ef6fdeb19af2` in every file's `meta`, consistent across all 11 scrapes.

Skills are normalized through [canonicalize_skills.py](../job-market/_internal/analysis/canonicalize_skills.py), which collapses case, acronym, and synonym variants into one canonical form per concept and round-trips byte-stable across all 11,255 files (232,015 total skill entries). The extraction prompt in [extract_llm.py](../job-market/_internal/extract_llm.py) enforces a canonical vocabulary scoped to skills appearing more than 30 times.

The "slope" metric in the trajectory sections is the slope of an OLS line fit to the 11 monthly shares, in percentage points per scrape.

## Cluster signatures

Spherical k-means (cosine distance, k-means++ init, k=6, seed=7, implemented in numpy) on a 31-skill binary signature per posting. K-means originally split the agent-building population into two clusters (n=1,545 and n=1,373), differing almost entirely on whether `Prompt Engineering` was tagged as a skill (95% vs 0% - `Agents` and `MCP` shares were high in both). That's a skill-tagging artifact, not a distinct role, so I merged them into one Agent builder cluster below (k=5 effective).

Each cluster's top skills (share of cluster members, with lift over baseline):

- Agent builder (3,323 postings, 29.5%, ~87% ai-first). Combines the `Agents` (99%) + `MCP` (21%) cluster (1,586 postings) and the `Prompt Engineering` (95%) + `Agents` (78%) + `Function Calling` (33%) + `MCP` (24%) cluster (1,737 postings). Largest archetype.
- RAG app builder (2,892 postings, 25.7%, 96% ai-first). `LangChain` 63% (x2.9), `LangGraph` 44% (x2.8), vector databases 68% (x2.6), `Fine-Tuning` 32% (x2.2), `FastAPI`/`Flask` 23% (x2.2), AI cloud services 29% (x2.2), `OpenAI`/`Anthropic API` 40% (x2.1).
- Cloud / ML platform engineer (2,021 postings, 18.0%, 52% ai-first). `GCP` 91% (x3.0), `Azure` 77% (x2.4), `Terraform` 26% (x2.0), `AWS` 82% (x2.0), `PyTorch`/`TensorFlow` 29% (x1.6), `Kubernetes` 29% (x1.2).
- DevOps / full-stack engineer (1,550 postings, 13.8%, only 34% ai-first). `CI/CD` 74% (x1.9), `Kubernetes` 47% (x1.9), `Docker` 45% (x1.7), `Terraform` 24% (x1.9), `React`/frontend 36% (x2.3), coding tools 25% (x1.9), `AWS` 41% (x1.0) - the least AI-native group.
- ML trainer / researcher (746 postings, 6.6%, 49% ai-first). `PyTorch`/`TensorFlow` 74% (x4.1), inference/serving 55% (x3.7), `MLOps` 31% (x1.7). Still the smallest archetype.

## AI-type mix (% of all postings)

| Type | Feb 4 | May 29 | Aug 25 | Nov 6 | Dec 17 |
|---|---|---|---|---|---|
| ai-first | 71.5 | 69.2 | 70.2 | 62.6 | 72.1 |
| ai-support | 22.2 | 24.5 | 23.2 | 32.9 | 22.3 |
| ml-first | 5.9 | 4.5 | 5.0 | 3.5 | 4.2 |

Ai-first held in a tight 68-72% band across the first nine scrapes before dipping to 62.6% in November as ai-support jumped to 32.9%. In December it rebounded to 72.1% as ai-support fell back to 22.3%, so the November dip reads as a one-month blip rather than a shift.

## Integrator vs trainer (within ai-first)

First and last values:

- Trainer stack (`PyTorch`/`TensorFlow`/`Fine-Tune`/`CUDA`): 37.5% to 25.1%
- Integrator stack (`RAG`/agents/APIs): 80.0% to 90.2%
- Pure integrator: 50.9% to 67.4%
- Pure trainer: 8.4% to 2.4%
- Neither: 11.6% to 7.4%

## Agent-framework churn (share among jobs using any framework)

First and last values:

- `LangChain`: 86.3% to 74.0% - still largest, though share among framework users eased
- `LangGraph`: 37.7% to 63.0% - the fast riser, now the clear second framework
- `LlamaIndex`: 28.6% to 27.2%
- `CrewAI`: 16.6% to 21.4%
- `AutoGen`: 10.9% to 17.6%
- `Semantic Kernel`: 6.9% to 20.5% - nearly tripled share
- `DSPy`: 5.7% to 2.3%

`LangChain`'s dominance isn't disappearing so much as teams are layering orchestration frameworks alongside it - `LangGraph` most often, with `CrewAI`, `AutoGen`, and `Semantic Kernel` all taking substantial share.

## ai-first sub-archetypes (within ai-first)

First and last values:

- Has RAG skill: 43.4% to 55.2%
- Has agent skill: 63.8% to 79.0%
- Fine-tuner: 24.2% to 20.6%
- Inference / serving: 19.8% to 12.4%
- RAG and agents (both): 33.1% to 47.3% - peaking at 51.0% in November, when it was briefly a majority of ai-first jobs
- Agents but not RAG: 30.6% to 31.7%

## Use-case themes (% of postings, first to last)

- Automation / workflow: 52.2% to 57.3% (peaked at 64.6% in June)
- Agents / autonomous: 43.0% to 53.1%
- Search / retrieval: 19.8% to 24.5%
- RAG / Q&A: 13.6% to 17.5%
- Copilot / dev tools: 23.0% to 21.9%
- Document / extraction: 12.3% to 14.5%
- Analytics / BI: 18.5% to 14.0%
- Recommend / personalize: 12.8% to 4.8% - fading
- Chatbot / assistant: 12.6% to 12.1%
- Customer support: 4.4% to 2.7%

## Responsibility verbs (% of postings, first to last)

- build / develop: 97.3% to 97.1% - near-universal
- design / architect: 84.9% to 80.1%
- ship / deploy / integrate: 78.2% to 73.9%
- collaborate / partner: 77.9% to 55.3%
- evaluate / test: 68.9% to 76.5%
- train / research / optimize: 64.5% to 41.6%
- scale / performance: 62.9% to 46.2%

## Eval and LLMOps maturity (% of postings, first to last)

- LLM-native eval (any of `LangSmith`, `Langfuse`, `Guardrails`, `LLM Evaluation`): 26.7% to 36.5%
- Classic MLOps (`MLflow`, `Kubeflow`): 19.9% to 12.1%
- `Guardrails`: 10.2% to 18.7%
- `LangSmith`: 1.9% to 3.4%
- `Langfuse`: 1.9% to 3.0%
- `LLM Evaluation` (explicit): 20.3% to 26.6%
- Weights & Biases: 0.9% to 1.1%
- Infrastructure monitoring (general): 6.4% to 6.8% - flat

Eval tooling is migrating from ML-style tracking toward LLM-native evaluation and guardrails, but most postings still name no dedicated eval tool at all - "LLM Evaluation" as a bare requirement is far more common than any named product.

## GenAI skill trajectories (first to last, with slope)

Rising (slope, pp per scrape):

- `MCP`: 9.9% to 26.1%, +1.21
- `Function Calling`: 9.6% to 23.5%, +1.06
- `Guardrails`: 10.2% to 18.7%, +0.82
- Coding tools (`Claude Code`/`Copilot`/`Cursor`): 3.5% to 13.2%, +0.82
- `LLM Evaluation`: 20.3% to 26.6%, +0.75
- `Prompt Engineering`: 26.1% to 36.5%, +0.67
- `RAG`: 32.8% to 42.4%, +0.62
- `LangGraph`: 7.4% to 14.6%, +0.52
- `Agents`: 40.1% to 46.1%, +0.20

Declining:

- `Fine-Tuning`: 17.1% to 10.8%, -0.87
- `PyTorch`: 20.8% to 12.9%, -0.86
- `TensorFlow`: 12.2% to 7.6%, -0.77

Roughly flat:

- `Kubernetes`: 22.5% to 23.7%, -0.06
- `Docker`: 20.9% to 25.8%, +0.05
- `RLHF`: 0.3% to 0.2%, +0.02
- `AWS Bedrock`: 3.4% to 6.2%, 0.00

`MCP` and `Function Calling` are now the fastest-rising named skills, with `Guardrails`, coding tools, `LLM Evaluation`, and `Prompt Engineering` close behind. `SQL` is not a standout riser (11.1% to 17.5%).

## AI coding tools

AI coding tools (`Claude Code`, `GitHub Copilot`, `Cursor`, `Codex`) as a listed skill: 7.6% of postings in February to 16.9% in December. The rise is present in both segments: ai-first roles went from 5.5% to 12.2%, ai-support from 2.1% to 4.5%.

## AI infra emergence (within ai-first, %)

The dedicated AI-infra role still hasn't emerged at scale:

- Any inference/serving (`vLLM`, `Triton`, `TensorRT`, `CUDA`, `Model Deployment`): 19.8% to 12.4%
- `Model Deployment`: 18.3% to 7.3%
- `CUDA`: 0.3% to 2.3%
- `vLLM`: 1.1% to 3.7%
- `Triton`: 0.5% to 1.2%
- `TensorRT`: 0.5% to 1.1%
- `Kubernetes` (general, infra proxy): 18.6% to 23.5% - rising, absorbed into platform work

This remains a null finding on the AI-infra-as-a-standalone-role question: inference/serving work is concentrating into the platform/infra archetype rather than growing its own dedicated posting category.

## Skill co-occurrence lift

Lift = P(B given A) / P(B) across all 11,255 postings. Lift above 1 means B is over-represented in A-jobs. Top pairs by lift:

- `LangChain` pulls `LangGraph` at 51% (lift 3.5) - still the strongest pair in the dataset
- `Docker` pulls `Kubernetes` at 70% (lift 2.9)
- `MCP` pulls `Function Calling` (2.4), `LangGraph` (2.3)
- `OpenAI API` pulls `LangGraph` (2.3), `FastAPI` (2.3), `Embeddings` (2.3)
- `RAG` pulls `Embeddings` (lift 2.2), vector databases (2.0), `Function Calling` (1.9), `LangGraph` (1.9)
- `Fine-Tuning` pulls `Embeddings` (2.2), `MLOps` (2.2), `LangGraph` (2.0)
- `PyTorch` pulls `MLOps` (2.3), vector databases (1.6), `AWS` (1.4), `Kubernetes` (1.3)

Two cleanly separated stacks persist: a RAG/application stack (RAG, embeddings, vector databases, LangGraph, function calling) and a PyTorch/training-infra stack (PyTorch, MLOps, Kubernetes, AWS) - `MCP` and `Fine-Tuning` both sit closer to the application stack than the training one.

## Company stage over-index (skills)

Over/under-index versus the whole-market baseline, by funding stage. Sample sizes: early (Seed-Series A) 393, growth (Series B-F) 278, public/late 327. Baseline: ai-first 69.3%, `RAG` 40.4%, agents 57.1%, `Fine-Tuning` 13.8%, coding tools 12.1%, `PyTorch`/`TensorFlow` 16.9%, `AWS` 38.8%, `Docker`/`Kubernetes` 31.0%.

- Early-stage (Seed-Series A): over-index on ai-first (x1.16) and `Fine-Tuning` (x1.33); sharply under-index on `PyTorch`/`TensorFlow` (x0.62), `AWS` (x0.58), `Docker`/`Kubernetes` (x0.55)
- Growth (Series B-F): over-index on coding tools (x1.28) and `AWS` (x1.13); under-index on `RAG` (x0.73), `Fine-Tuning` (x0.62), `PyTorch`/`TensorFlow` (x0.47)
- Public / late-stage: over-index on `RAG` (x1.19), `Fine-Tuning` (x1.24), and `Docker`/`Kubernetes` (x1.08)

## Title predicts the stack

Title-group sizes and signatures:

| Title group | n | % ai-first | % customer-facing | Signature |
|---|---|---|---|---|
| `ai engineer` | 3,500 | 88 | 18 | 55% RAG, 71% agents, 23% PyTorch/TF |
| `software` / `backend engineer` | 2,692 | 58 | 10 | 31% RAG, 52% agents, 27% Kubernetes |
| `ml engineer` / `scientist` | 832 | 73 | 10 | 46% RAG, 47% agents, 47% PyTorch/TF |
| `applied` (excludes FDE titles) | 646 | 91 | 29 | 51% RAG, 76% agents, 12% PyTorch/TF |
| Forward Deployed / FDE | 350 | 95 | 85 | 54% RAG, 78% agents, 10% PyTorch/TF |
| `platform` / `infra` / `devops` | 1,183 | 50 | 13 | 29% RAG, 51% agents, 42% Kubernetes |
| `data engineer` | 260 | 48 | 8 | 45% RAG, 42% agents, 89% Python |

Forward Deployed / FDE is the only group that is majority customer-facing, and by a wide margin - 85% versus 8-29% everywhere else.

## Forward Deployed Engineer (FDE)

I found 350 FDE postings (3.1% of the market) using the `forward[\s-]*deploy|\bfde\b` pattern in `deep_trends2.py`. Monthly share: 2.0% in February, peaking at 4.4% in July, 3.1% in September, and 4.2% in December.

| Metric | FDE | Other ai-first |
|---|---|---|
| ai-first | 95% | 100% |
| ai-support | 5% | 0% |
| customer-facing | 85% | 15% |
| RAG | 54% | 55% |
| agents | 78% | 74% |
| PyTorch/TF | 10% | 19% |
| fine-tuning | 15% | 20% |
| Python | 67% | 76% |
| AWS | 37% | 42% |

The FDE remains a customer-facing, ship-fast generalist: RAG-and-agents fluent but lighter on research than other ai-first roles. Use cases cluster around enterprise automation, workflows, and production agent systems.

## Skill breadth is roughly flat

Average skills per posting (including umbrella terms like "LLMs" and "Machine Learning"):

- Total skills: 18.4 (Feb) to 20.5 (Dec), peaking at 22.8 in Feb 27
- GenAI skills: 4.6 to 5.7 (peaking at 5.9 in June-July)

Postings aren't accumulating requirements over time - breadth has bounced in a 18-23 skill range all year rather than trending up.

## Seniority (% of postings, first to last)

- Staff and above: 18.5% to 13.5% - the clearest decline
- Senior: 30.8% to 28.9%
- Mid: 43.9% to 48.7%
- Lead: 4.6% to 6.4%
- Management / Director: 0.7% to 1.3%
- Junior / entry-level: 1.5% to 1.2% - effectively absent throughout

The bottom rung of the posted market has been essentially closed since February, and Staff+ postings have thinned as a share of the market.

## Reproduction

The analysis scripts live in [job-market/_internal/analysis/](../job-market/_internal/analysis/). Run them with uv from the `job-market/` directory:

- `uv run python _internal/analysis/canonicalize_skills.py --check` - verify skill normalization is byte-faithful
- `uv run python _internal/analysis/trends.py` - monthly volume, ai-type mix, seniority, and per-skill share tables
- `uv run python _internal/analysis/deep_trends.py` - integrator/trainer index, framework churn, co-occurrence lift, use-case themes
- `uv run python _internal/analysis/deep_trends2.py` - clustering, company-stage over-index, infra emergence, responsibility verbs, eval maturity, skill trajectories, title-to-stack, FDE
- `uv run python _internal/analysis/charts.py` - renders the five charts in [images/](../job-market/images/)

The clustering is deterministic (seed=7) and implemented in numpy so no sklearn dependency is needed.
