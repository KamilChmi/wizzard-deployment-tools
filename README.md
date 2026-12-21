# WIZZARD Deployment Tools

[![CI status](https://github.com/KamilChmi/wizzard-deployment-tools/actions/workflows/validate.yml/badge.svg?branch=main)](https://github.com/KamilChmi/wizzard-deployment-tools/actions/workflows/validate.yml) · [WIZZARD Interactive](https://github.com/KamilChmi)

I use these standalone fixtures to show how I compute a minimal patch, validate the candidate against its manifest and restore an accepted baseline if validation fails. The examples run against synthetic files in an isolated workspace.

| Entry point | What it demonstrates |
| --- | --- |
| [Incremental patch planner](python/incremental_patch.py) | Deterministic SHA-256 manifests, changed payload selection, deletions, and baseline/target guards |
| [Artifact staging](python/staged_artifacts.py) | Exact inventory, clean failure, preservation of a fixed accepted baseline |
| [PowerShell transaction](powershell/transactional_deployment_demo.ps1) | Same-directory file replacement with an injected failure and checked rollback |

[View the deployment architecture diagram](assets/engineering-preview.svg).

## Quick start

Install Python 3.11 or later for the portable fixtures. No packages beyond the standard library are required.

```sh
git clone https://github.com/KamilChmi/wizzard-deployment-tools.git
cd wizzard-deployment-tools
```

Then run from the repository root:

```sh
python python/staged_artifacts.py -v
python -m unittest discover -s tests -v
python -m python.incremental_patch
```

On Windows PowerShell 5.1, from the repository root:

```powershell
.\powershell\transactional_deployment_demo.ps1
```

The Windows fixture creates its own unique temporary folder. It takes no destination argument and neither the fixture nor the workflow modifies execution policy. The fixture retains its working folder on unexpected failure so the backup can be examined.

## Verification

The [verified workflow run](https://github.com/KamilChmi/wizzard-deployment-tools/actions/runs/50603673074) passed **12/12 Python checks on each of Ubuntu and Windows**. The [Windows PowerShell 5.1 job](https://github.com/KamilChmi/wizzard-deployment-tools/actions/runs/50603673074/job/156144068946) rejected a bad digest, restored the accepted bytes after an injected failure, and installed a valid synthetic candidate. The [tested source snapshot](https://github.com/KamilChmi/wizzard-deployment-tools/tree/473291822122c9803fdc2f6f134ecbff8429dc48) remains available separately from documentation changes. The PowerShell job tested temporary files, not a production deployment.

## Read the evidence

[Architecture and limits](docs/architecture.md) · [Verification workflow](.github/workflows/validate.yml) · [Provenance](PROVENANCE.md) · [WIZZARD4S case study](https://github.com/KamilChmi/KamilChmi/blob/main/projects/wizzard4s/README.md)

### Join the conversation

Follow the engineering behind my game updates and discuss testing, tooling and deployment in the [official WIZZARD Interactive Discord](https://discord.gg/K6xVHGqWfK).
