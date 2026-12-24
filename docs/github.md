# GitHub review and release

1. Open a pull request into `main`. Check the commit history and the [verification workflow](../.github/workflows/checks.yml). The review build uses a disposable PostgreSQL database.
2. Follow the [review checklist](release.md#review-checklist). Inspect the [README screenshots](../README.md) and run the package locally to verify interactions.
3. After approval and successful checks, merge the reviewed revision. A merge commit preserves the individual commits. The [Pages workflow](../.github/workflows/pages.yml) publishes the verified package on a push to main.
4. Check the deployed site before creating a version tag or GitHub release. Use the [release notes](release.md) as the draft. Updating the VERSION file alone creates neither a tag nor a release.
5. Configure the [refresh workflow](deployment.md#check-for-new-reports) separately if desired. Review a dry run before permitting automated writes to main.
