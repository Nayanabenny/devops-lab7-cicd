# DevOps Lab 7: CI/CD with Jenkins and GitHub Actions

Canteen Rush app (from [docker-k8s-zero-to-hero](https://github.com/vellankikoti/docker-k8s-zero-to-hero/tree/main/apps/canteen)) built, tested and deployed by two pipelines.

| Pipeline | File | Stages | Deploys to |
|---|---|---|---|
| Jenkins | `Jenkinsfile` | Checkout → Build → Test → Deploy → Smoke test | Docker container on `localhost:8090` |
| GitHub Actions | `.github/workflows/ci-cd.yml` | build-test → push (GHCR) → deploy | kind Kubernetes cluster in the runner |

```bash
python -m unittest discover -s tests -v                 # tests
docker compose -f jenkins/docker-compose.yml up -d --build   # Jenkins on http://localhost:8080 (admin / admin123)
```
