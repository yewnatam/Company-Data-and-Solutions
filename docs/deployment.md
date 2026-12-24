# Build, refresh and publish

## Preview a branch

Use Node.js 26 LTS to run `node scripts/package.mjs` from the repository root. Open `public/index.html`. The script checks the input digest and the decompressed HTML against the [manifest](../release/manifest.json). The file works locally without PostgreSQL. The saved list belongs to the browser and site origin. A local file or another domain has separate storage.

## Rebuild the package

Follow the [PostgreSQL setup](../README.md#rebuild-and-test). After changing files under `data`, `cds`, `web` or `sql`, run these commands from a clean checkout with the development database connected.

```sh
python -m cds build
python -m unittest discover -s tests
CDS_PREBUILT=1 node --test tests/web.test.cjs
node scripts/package.mjs --pack
node scripts/package.mjs
cmp public/index.html dist/index.html
```

Commit both files in `release/` with their corresponding sources. The pull request check repeats the database build and compares its output with the packaged HTML.

## Check for new reports

For a local check, set `SEC_USER_AGENT` in the environment to the project name and a monitored contact email. Run `python -m cds build`, then `python -m cds.refresh`. Inspect `.build/refresh.json` for errors, gaps, unmatched periods and earnings exhibits requiring review. Use `python -m cds.refresh --apply` to write additions locally, then rebuild and test as above. Keep credentials and local audit files out of Git.

After the workflow reaches the default branch, set the repository Actions secret `SEC_USER_AGENT`. Run **Actions → Refresh CDS reports → Run workflow** on `main` with **Save verified reports** unchecked. This stages changes on a temporary runner. Review the **refresh-audit** artifact within ten days. An issuer error stops the update. A gap holds back the affected series while other valid additions can proceed.

### Opt in to publishing changes

Checking **Save verified reports** on a manual run enables publication for that run. To also allow weekday updates at 09:37 UTC, set the Actions repository variable `CDS_ENABLE_REFRESH` to `true`. Remove the variable or set it to `false` to stop scheduled updates. Manual runs stay available.

The workflow uses a temporary PostgreSQL 17.11 service. After validation and tests pass, the job commits changed editions and their package directly to `main` and calls the Pages workflow for that commit. No changes means no commit. This requires permission for the workflow to write to the branch. If branch rules require pull requests, leave automatic saving off and submit local updates through a reviewed branch.

## Hosting

- **GitHub Pages** uses GitHub Actions as the Pages source. A push to `main` runs **Publish website**. The job verifies the export and publishes only `public/`. Opening a pull request runs the checks separately.
- **Vercel** can import the repository with its root at the project root. [vercel.json](../vercel.json) sets the build command to `node scripts/package.mjs` and output directory to `public`. The [Node.js setting](../package.json) selects the latest 26.x patch. A Vercel project connection and its production branch are configured on the host. The static site needs no database or SEC secrets.

## Recovery

If validation fails, inspect the job log and refresh audit before retrying. If publication fails after the data commit, verify the current main revision and rerun **Publish website** on main. For an incorrect update, pause the schedule, revert the affected records and matching package together on a branch, rerun checks and review the corrective pull request.
