<p align="center">
  <a href="https://primepcb.evolvent.co/#agent-boards"><img width="100%" src="docs/figures/primepcb.svg" alt="PrimePCB: Can AI agents design a working circuit board? Copper layout of an accepted 40 × 32 mm RFID receiver."></a>
</p>

<p align="center">
  <a href="#leaderboard"><img height="30" src="docs/badges/leaderboard.svg" alt="Leaderboard"></a>
  <a href="https://primepcb.evolvent.co/"><img height="30" src="docs/badges/website.svg" alt="Website"></a>
  <a href="https://huggingface.co/datasets/EvolventAI/PrimePCB"><img height="30" src="docs/badges/dataset.svg" alt="Hugging Face dataset"></a>
  <a href="https://arxiv.org/abs/2612.31262"><img height="30" src="https://img.shields.io/badge/Paper-arXiv-112d3e?style=flat&logo=arxiv&logoColor=white" alt="Paper on arXiv"></a>
  <a href="#quickstart"><img height="30" src="docs/badges/quickstart.svg" alt="Quickstart"></a>
  <a href="LICENSE"><img height="30" src="docs/badges/license.svg" alt="License: Apache 2.0"></a>
</p>

**PrimePCB** tests whether AI agents can turn a schematic and an unrouted KiCad board into a working two-layer layout. Every manufacturing, electrical, mechanical and layout requirement counts. Even [25 µm of missing clearance](#which-board-fits-both-plugs) can rule out a design.

<a id="results" name="results"></a>

## <img align="top" src="docs/icons/leaderboard.svg" alt="">Leaderboard

The best first-attempt pass rate among 16 systems was **52%**. Even with three attempts per task, the top-ranked system left **12 of 50 tasks unsolved**. [Try the three boards no system solved →](#three-open-challenges)

<picture>
  <source media="(max-width: 650px)" srcset="docs/figures/leaderboard-mobile.svg">
  <img width="100%" src="docs/figures/leaderboard.svg" alt="All 16 systems ranked by first-attempt pass rate. GPT-6.2 Astra and GPT-6.3 Astra tie at 52% on the first try and reach 76% and 68% within three tries. Full scores follow.">
</picture>

[Compare them board by board →](#repeatability)

| # | Agent system | pass@1 | avg@3 | pass@3 | 3/3 rate |
| ---: | :--- | ---: | ---: | ---: | ---: |
| 1 | **GPT-6.2 Astra** | **52.0%** | **52.7%** | **76.0%** | 24.0% |
| 2 | GPT-6.3 Astra | **52.0%** | 46.0% | 68.0% | **26.0%** |
| 3 | GPT-6 Astra | 32.0% | 38.7% | 62.0% | 18.0% |
| 4 | Gemini 4 Neon | 30.0% | 20.7% | 46.0% | 0.0% |
| 5 | GPT-6.2 Sol | 26.0% | 21.3% | 42.0% | 6.0% |
| 6 | MiniMax M4 | 20.0% | 23.3% | 54.0% | 2.0% |
| 7 | Claude Fable 5.2 | 20.0% | 19.3% | 34.0% | 6.0% |
| 8 | Claude Opus 5.5 | 12.0% | 14.7% | 30.0% | 2.0% |
| 9 | HY4 | 12.0% | 14.0% | 28.0% | 4.0% |
| 10 | DeepSeek V4.1 Flash | 12.0% | 8.0% | 22.0% | 0.0% |
| 11 | Kimi K3.1 Pro | 4.0% | 8.0% | 18.0% | 0.0% |
| 12 | Qwen4-Max | 4.0% | 6.0% | 16.0% | 0.0% |
| 13 | Doubao Seed Evolving | 2.0% | 2.7% | 6.0% | 0.0% |
| 14 | DeepSeek V4 Pro | 0.0% | 0.0% | 0.0% | 0.0% |
| 15 | GLM 5.4 | 0.0% | 0.0% | 0.0% | 0.0% |
| 16 | GLM-5.3 | 0.0% | 0.0% | 0.0% | 0.0% |

Ranked by **pass@1** (first attempt), then **avg@3** (accepted attempts out of 150), then **pass@3** (tasks passed at least once). **3/3 rate** counts tasks passed every time. Unscored attempts and verifier errors count as zero in these aggregate rates.

[Compare all 16 systems by task ↗](https://primepcb.evolvent.co/#results) · [Download scores](https://primepcb.evolvent.co/assets/data/leaderboard.js)

## <img align="top" src="docs/icons/fit.svg" alt="">Which board fits both plugs?

Both designs passed KiCad’s design rule checks. Look at the headers along the top and left edges. Each plug and cable needs **0.300 mm** of clearance from nearby parts.

| Board A | Board B |
| :---: | :---: |
| ![Board A: C4 sits just below J1 and D1A is next to J2.](docs/figures/0037-a.webp) | ![Board B: C4 sits below J1 and D1A is farther from J2.](docs/figures/0037-b.webp) |

<details>
<summary><strong>Reveal the 3D measurements</strong></summary>

**Board B passed all 111 checks.** On A, capacitor C4 left just 0.275 mm at J1, **25 µm short**. At J2, diode D1A occupied part of the space needed by the plug.

![Illustration of the two layouts and the 3D interference at J1 and J2 on Board A.](docs/figures/connector-clearance.png)

| Plug and nearby part | A | B |
| :--- | ---: | ---: |
| J1 and capacitor C4 | 0.275 mm gap | 0.375 mm gap |
| J2 and diode D1A | 0.104 mm³ overlap | 4.530 mm gap |

These are two independent GPT-6 Astra submissions for [task 0037](tasks/0037/instruction.md). The board images are KiCad renders. The measurements come from the 3D verifier, not a physical prototype. [Read the case study →](https://primepcb.evolvent.co/cases/connector-access/)

</details>

[Try the interactive fit test →](https://primepcb.evolvent.co/#stories)

## <img align="top" src="docs/icons/repeatability.svg" alt="">Repeatability

**Both leaders scored 52% on the first try.** Across three attempts, they solved 30 tasks in common. GPT-6.2 Astra alone solved eight more, and GPT-6.3 Astra alone solved four more.

<a href="https://primepcb.evolvent.co/#results">
  <picture>
    <source media="(max-width: 650px)" srcset="docs/figures/repeatability-mobile.svg">
    <img src="docs/figures/repeatability.svg" alt="Passes per task for GPT-6.2 Astra and GPT-6.3 Astra. On task 27 the scores are zero and three respectively.">
  </picture>
</a>

Each dot is a passing attempt. On the highlighted [dual-LFO synthesizer panel](tasks/0027/instruction.md), GPT-6.2 Astra went **0/3** and GPT-6.3 Astra went **3/3**. Only five tasks passed all three times for both systems.

## <img align="top" src="docs/icons/cases.svg" alt="">What can go wrong?

<details>
<summary><strong>0017 · Amplifier</strong> — Would you accept a board that passed 274 of 275 checks?</summary>

No. Nine electrical cases passed, but the amplifier produced almost no gain at 10 Hz in the tenth. The low-gain configuration required a gain between 206.42 and 252.29. That single failed case ruled out the board.

[Read the brief](tasks/0017/instruction.md) · [Inspect the failing measurement](https://primepcb.evolvent.co/cases/electrical-closure/#case)

</details>

<details>
<summary><strong>0005 · Soil sensor</strong> — Can a shorter return path break a rule?</summary>

Yes. The task required the shortest return path to stay on one copper layer. The agent found a 21.112 mm route from U1.1 to J1.2 on the top layer. Searching both layers revealed a shorter 19.338 mm path with one forbidden layer change.

[Read the brief](tasks/0005/instruction.md) · [Trace the return paths](https://primepcb.evolvent.co/cases/return-path/#disagreement)

</details>

<details>
<summary><strong>0001 · RFID receiver</strong> — How did a label fix introduce 12 design rule errors?</summary>

Claude Fable 5.2 moved components to make labels readable. The edit introduced 12 design rule errors, one missing connection and a collision. Reverting the group move and making smaller repairs brought the board to **165/165**. The cover shows its final copper layout. The animated highlights illustrate the traces, not the order of the agent’s edits.

[Read the brief](tasks/0001/instruction.md) · [Replay the build](https://primepcb.evolvent.co/#watch-build) · [Follow the recovery](https://primepcb.evolvent.co/cases/rfid/#recovery)

</details>

## <img align="top" src="docs/icons/quickstart.svg" alt="">Quickstart

Install [Docker](https://docs.docker.com/get-docker/) with Linux containers enabled and [uv](https://docs.astral.sh/uv/getting-started/installation/). Clone the benchmark:

```bash
git clone https://github.com/evolvent-ai/PrimePCB.git
cd PrimePCB
```

**Run the reference board** for [task 0001, a 125 kHz RFID receiver](tasks/0001/instruction.md). The [Harbor](https://harborframework.com/) oracle checks the supplied solution. No model credentials are needed.

```bash
uv tool install 'harbor==0.23.0'
harbor run -p ./tasks/0001 -a oracle -e docker
```

**Check the result.** In the trial directory under `jobs/`, open `verifier/report.json`. For this reference board, expect `"status": "PASS"` and `"score": 1`. [Read a report and trace a failed check →](#reading-a-verdict)

**Run an agent** on the same task after configuring your model provider credentials.

```bash
harbor run -p ./tasks/0001 -a terminus-2 -m openai/gpt-5.2 -e docker
```

Change `./tasks/0001` to `./tasks/0046` to try the [haptic knob](#three-open-challenges), or to `./tasks` for the full suite.

## <img align="top" src="docs/icons/task.svg" alt="">Inside a task

**0001 · 125 kHz RFID receiver** &nbsp; / &nbsp; 40 × 32 mm &nbsp; / &nbsp; 36 components &nbsp; / &nbsp; 18 nets

The two connectors stay put. The agent must place the other 34 components and route every net without changing the circuit. A rib in the lid leaves **1.8 mm** above the board. With **0.3 mm** of required clearance, a 1.75 mm SOIC-8 package cannot sit under it.

| Starting board | Accepted agent layout | Reference layout |
| :---: | :---: | :---: |
| ![J1 and J2 are fixed on the board. The other components are staged to its right.](docs/figures/0001-start-staged.svg) | ![Claude Fable 5.2 placed and routed the RFID receiver.](docs/figures/0001-agent-pass.svg) | ![The supplied reference uses a different copper layout.](docs/figures/0001-reference.svg) |

**Both finished boards pass.** The verifier checks the requirements, not how closely the copper matches the reference. [Inspect the three layouts →](https://primepcb.evolvent.co/#agent-boards)

All [50 tasks](tasks/) use the same [Harbor format](https://harborframework.com/docs/task-format). Here are the files to open for this board:

| What do you want to inspect? | Files in `tasks/0001/` |
| :--- | :--- |
| What can move? | [Design brief](tasks/0001/instruction.md) · [Engineering requirements](tasks/0001/environment/app/inputs/engineering-requirements.json) |
| What does the agent receive? | [Unrouted board](tasks/0001/environment/app/design.kicad_pcb) · [Schematic](tasks/0001/environment/app/inputs/board/design.kicad_sch) · [Enclosure](tasks/0001/environment/app/inputs/board/enclosure.step) |
| What gets submitted? | [Task configuration](tasks/0001/task.toml) collects one file: `/app/design.kicad_pcb`. |
| What does the oracle do? | [Oracle script](tasks/0001/solution/solve.sh) installs the [reference board](tasks/0001/solution/reference.kicad_pcb). |
| How is the board graded? | [Verifier entry point](tasks/0001/tests/test.sh) · [Rule specification](tasks/0001/tests/spec.json) · [Scoring logic](tasks/0001/tests/rule_registry.py) |

## <img align="top" src="docs/icons/verifier.svg" alt="">Reading a verdict

**One failed check can block 162 others.** These are independent submissions for the same RFID task, rendered from the saved KiCad files.

| Claude Fable 5.2 · **PASS** | GPT-6 Astra · **FAIL** |
| :---: | :---: |
| ![The accepted RFID design rendered in KiCad.](docs/figures/0001-agent-pass-3d.webp) | ![A separate RFID submission with a change to protected U3 geometry.](docs/figures/0001-agent-fail-3d.webp) |
| **165** passed | **2** passed · **1** failed · **162** blocked |

The second board [changed protected geometry on U3](https://primepcb.evolvent.co/cases/rfid/#failure). The verifier rejected that change and skipped the checks that depended on it. Those 162 checks do **not** represent 162 additional defects.

From a trial directory under `jobs/`, use [jq](https://jqlang.org/) to find the failed rules and their evidence:

```bash
jq '{status, score, run_id, error,
     failures: [.rules[]? | select(.status == "FAIL") |
                {rule_id, reason, measurements, evidence}]}' verifier/report.json
```

Read the **top-level status** first. `PASS` scores 1 and `FAIL` scores 0. `BLOCKED` or `EVALUATOR_ERROR` at the top level means there is no trial score. Resolve each evidence path under `verifier/runs/RUN_ID/`, using the report’s `run_id`.

Passing means the saved layout met the specified checks and simulations. It does not certify a fabricated board. [See the limits of the electrical and mechanical checks →](https://primepcb.evolvent.co/cases/rfid/#scope)

## <img align="top" src="docs/icons/challenges.svg" alt="">Three open challenges

None of the 16 systems recorded a pass on these tasks in the **15 December 2026** results. The images show the supplied **reference designs**. Select a board to open its brief.

| [0041 · Suboctave generator](tasks/0041/instruction.md) | [0042 · Dual VCA](tasks/0042/instruction.md) | [0046 · Haptic knob](tasks/0046/instruction.md) |
| :--- | :--- | :--- |
| [![Reference layout of the suboctave synthesizer board.](docs/figures/0041-3d.webp)](tasks/0041/instruction.md) | [![Reference layout of the two-channel amplifier.](docs/figures/0042-3d.webp)](tasks/0042/instruction.md) | [![Reference layout with four flexure beams around the motor.](docs/figures/0046-3d.webp)](tasks/0046/instruction.md) |
| **89 components** · 61 nets | **69 components** · 50 nets | **21 components** · 15 nets |
| Rebuild three waveforms at half and quarter frequency. | Route both audio channels around ±5 V references and pass 20 electrical cases. | Copper can cross the four flexure beams. Keep movable components off them. |

**Try the 21-component strain sensor.** After [Quickstart](#quickstart), run your agent on the haptic knob:

```bash
harbor run -p ./tasks/0046 -a terminus-2 -m openai/gpt-5.2 -e docker
```

## <img align="top" src="docs/icons/citation.svg" alt="">Citation

If you use the boards or verifier, cite the **PrimePCB** paper and record the revision you evaluated. For results from this page, also specify the **15 December 2026** snapshot.

```bibtex
@misc{ren2026primepcbautonomousagentsachieve,
  title        = {PrimePCB: Can Autonomous Agents Achieve Physical Design Closure for Circuit Boards?},
  author       = {Shangxu Ren and Qiguang Chen and Yao Lai and Jinhao Liu and Liangbo Lei and Ethan Qin and Carl Che and Fanqing Meng and Mengkang Hu},
  year         = {2026},
  eprint       = {2612.31262},
  archivePrefix = {arXiv},
  primaryClass = {cs.AI},
  url          = {https://arxiv.org/abs/2612.31262}
}
```
