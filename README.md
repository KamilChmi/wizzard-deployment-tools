# WIZZARD Deployment Tools

I use these standalone fixtures to show how I compare release manifests, verify candidate bytes and recover an accepted baseline after a failed postcondition. They run only against synthetic content. No game, service or production directory is opened or activated.

| Entry point | What it demonstrates |
| --- | --- |
| [Incremental patch planner](python/incremental_patch.py) | Deterministic SHA-256 manifests, changed payload selection, deletions, and baseline/target guards |
| [Artifact staging](python/staged_artifacts.py) | Exact inventory, clean failure, preservation of a fixed accepted baseline |
| [PowerShell transaction](powershell/transactional_deployment_demo.ps1) | Same-directory file replacement with an injected failure and checked rollback |

## Reproduce

Python 3.11 or later; standard library only. Run from the repository root:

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

## Read the evidence

[Architecture and limits](docs/architecture.md) · [Verification workflow](.github/workflows/validate.yml) · [Provenance](PROVENANCE.md) · [WIZZARD4S case study](https://github.com/KamilChmi/KamilChmi/blob/main/projects/wizzard4s/README.md)
