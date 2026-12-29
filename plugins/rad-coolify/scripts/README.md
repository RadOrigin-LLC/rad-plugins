# RAD Coolify validators

These four scripts provide file-based checks for the `coolify-review` skill. Each can also run as a standalone command.

| Script | Checks |
| --- | --- |
| `lint-dockerfile.py` | Image tags, users, ports, health checks, secret-shaped build values, stages, and copy scope |
| `lint-compose.py` | Health checks, restart policy, secret-shaped values, privileges, volumes, and port conflicts |
| `check-coolify-env.py` | Environment files, ignore rules, secret-shaped values, examples, and Nixpacks version pins |
| `audit-cicd.py` | Deploy requests, exposed tokens, image tags, test gates, and status checks |

From the `rad-coolify` plugin directory, set `$project` to your application directory. The environment check requires a directory. The other checks also accept an individual file of the relevant type.

```powershell
$project = 'C:\work\my-app'
python .\scripts\lint-dockerfile.py "$project" --json
python .\scripts\lint-compose.py "$project" --json
python .\scripts\check-coolify-env.py "$project" --json
python .\scripts\audit-cicd.py "$project" --json
```

Exit code `0` means there were no critical findings or warnings. Read the output for suggestions. Code `1` indicates a critical finding or warning. Code `2` indicates an input problem, such as a missing path or required file.

The scripts do not build containers, start services, call the Coolify API, or prove that a deployment will work. Their results are evidence for review.
