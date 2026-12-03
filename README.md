# PrimePCB

PrimePCB is a benchmark for evaluating AI agents on end-to-end PCB layout. It contains 50 two-layer KiCad tasks derived from open-hardware circuits across audio, analog, power, and mixed-signal designs.

For each task, the agent receives an unrouted board, a schematic, and engineering requirements. It places components and routes copper while preserving the circuit and fixed geometry, then submits a single KiCad board file. A verifier checks manufacturability, electrical performance, mechanical fit, and layout quality. An attempt passes when it meets every applicable hard requirement.

## Quickstart

Install [Docker](https://docs.docker.com/get-docker/) with Linux containers enabled and [uv](https://docs.astral.sh/uv/getting-started/installation/). From the repository root, install [Harbor](https://harborframework.com/) and run the reference solution for task `0001`.

```bash
uv tool install 'harbor==0.23.0'
harbor run -p ./tasks/0001 -a oracle -e docker
```

With model provider credentials configured, run an agent on the same task.

```bash
harbor run -p ./tasks/0001 -a terminus-2 -m openai/gpt-5.2 -e docker
```

Use `-p ./tasks` to run the full suite.

## Task format

The [tasks](tasks/) follow the [Harbor task format](https://harborframework.com/docs/task-format). Each task includes:

- `instruction.md` and `task.toml` for the design brief and run configuration.
- `environment/` for the starting board and engineering inputs.
- `solution/` for the reference board and oracle script.
- `tests/` for the verifier, which evaluates the submitted `/app/design.kicad_pcb`.
