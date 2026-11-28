<p align="center">
  <img src="assets/memoryos_executive_banner.png" alt="MemoryOS and Jupiter Studio" width="100%" />
</p>

<h1 align="center">MemoryOS // Jupiter Studio</h1>

<p align="center"><strong>See the model. See the cost. See the route.</strong><br />A local-first AI workstation for thoughtful, hardware-aware model orchestration.</p>

<p align="center">
  <a href="https://github.com/Wilfy1979/memoryos/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/Wilfy1979/memoryos/ci.yml?branch=main&style=flat-square&label=CI" alt="CI status" /></a>
  <a href="https://github.com/Wilfy1979/memoryos/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-9b8b6b.svg?style=flat-square" alt="MIT license" /></a>
  <img src="https://img.shields.io/badge/Python-3.11%2B-34495e.svg?style=flat-square" alt="Python 3.11+" />
</p>

<p align="center">
  <img src="docs/screenshots/jupiter_studio_obsidian_glass_v2.2.1.jpg" alt="Jupiter Studio in Obsidian Graphite Glass" width="92%" />
</p>

MemoryOS brings a lightweight intent router, persistent local project memory, and multi-provider model access together in one workstation. Run locally with no provider keys, then opt into the runtimes and services you choose.

## Start here

```bash
git clone https://github.com/Wilfy1979/memoryos.git
cd memoryos
python3 -B verify.py
python3 -B apps/jupiter_studio.py
```

Open **http://127.0.0.1:7860**. Provider credentials are optional; add only the services you intend to use to a local `.env` file. See [QUICKSTART.md](QUICKSTART.md), [INSTALL.md](INSTALL.md), and [RUN_MODELS.md](RUN_MODELS.md) for setup details.

## What it does

- **Frank-v1 routing** — a compact, pure-Python intent classifier that helps select a suitable route for coding, architecture, long-form work, background tasks, memory, or resource-reclaim requests.
- **Persistent project memory** — a local SQLite vault for pinned facts and conversation context.
- **Model choice and comparison** — use compatible local runtimes or configured cloud providers, and compare responses in the Dual Arena.
- **Hardware-aware operation** — inspect available resources and choose routes that fit the machine and workload.
- **Local-first control** — the built-in experience works without API keys; external services are used only when configured and selected.

The project includes experimental and evolving components. Check [docs/ROADMAP.md](docs/ROADMAP.md) for current scope, and run the verification commands yourself rather than relying on benchmark claims alone.

## Verify and explore

```bash
python3 -B verify.py --quick  # fast smoke check
python3 -B verify.py          # full verification suite
python3 -B verify.py --json   # machine-readable report
```

- [Architecture](ARCHITECTURE.md) · [Roadmap](docs/ROADMAP.md) · [Changelog](CHANGELOG.md)
- [Benchmark methodology](docs/BENCHMARK_METHODOLOGY.md) · [Recorded baseline](docs/BENCHMARK_BASELINE.md)
- [Security and data-flow notes](SECURITY.md) · [Contributing](CONTRIBUTING.md)
- [Screenshots](docs/screenshots/) · [Release history](https://github.com/Wilfy1979/memoryos/releases)

## Repository home

This is the working MemoryOS repository under **Wilfy1979**. The earlier [JupiterIsland/memoryos](https://github.com/JupiterIsland/memoryos) repository remains available as project history and reference. Issues, releases, and ongoing work should use this repository.

## License

MIT. See [LICENSE](LICENSE).
