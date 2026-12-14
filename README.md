# Atlassing / Atlas

`atlassing/atlas` owns the platform Atlas responsibility: quality signals, maturity/readiness assessment, documentation coverage, component profiles, dashboard payloads, and host-application surfaces.

This repository is separated from `documentating/documentation`:

- `documentating/documentation` owns static Adoc/Antora documentation and exports documentation indexes.
- `atlassing/atlas` consumes documentation indexes and builds Atlas quality/readiness surfaces.
- `interfacing` links to Atlassing surfaces or consumes Atlassing contracts instead of duplicating Atlas state.

## Ownership contract

Atlassing is the canonical owner of Atlas assessment lifecycle and state.

- Atlassing owns scoring contracts, metric catalogs, probe families, repository registry, assessment schedules, snapshots, generated Atlas payloads, and Atlas API surfaces.
- Documentating may publish static documentation derived from Atlas outputs, but it does not own the scoring lifecycle.
- Interfacing may expose interface-level navigation or links to Atlas, but it does not own Atlas scoring state.
- For the Smart Responder consumer domain, the public Atlas contour is expected to live under `atlass.smartresponsor.com` when deployed as an own site.

## Modes

1. Standalone Symfony-oriented component mode.
2. Symfony bundle mode inside a host application.
3. Payload producer mode for CRUDing + Viewing + Interfacing.

Current runtime note: this repository supports both Symfony bundle integration and its own standalone console shell.

The assessment workflow should prefer `php bin/console` in this repository and keep the transitional Python engine under `tools/atlas/python-engine/` as a controlled fallback.

## Standalone CLI quick start

Install dependencies:

```powershell
composer install
```

List available Atlas commands:

```powershell
php bin/console list atlas
```

Run the minimal CLI-first assessment cycle for a single component:

```powershell
php bin/console atlas:assessment:cycle --component documentating --mode dry-run
```

Inspect current Atlas state after the cycle:

```powershell
php bin/console atlas:status --component documentating
```

## Reproduce a local installation from the lock

Atlassing is a Symfony component. Prepare an isolated checkout with PHP 8.4,
Composer 2, Git, and the PHP extensions required by the lock. Do not run this
check in the production checkout or start an assessment. The local build does
not depend on GitHub Actions.

1. Check out the exact Atlassing revision being verified. Keep its committed
   `composer.json` and `composer.lock` unchanged.
2. Run the following from that checkout to list the first-party package paths
   and revisions required by the lock, including development packages:

   ```bash
   php -r '
   $lock = json_decode(file_get_contents("composer.lock"), true, 512, JSON_THROW_ON_ERROR);
   foreach (array_merge($lock["packages"], $lock["packages-dev"]) as $pkg) {
       $dist = $pkg["dist"] ?? [];
       if (($dist["type"] ?? null) === "path") {
           printf("%s\t%s\t%s\n", $pkg["name"], $dist["url"], $dist["reference"] ?? "");
       }
   }'
   ```

   For each row, prepare that exact commit from an existing authorized local
   clone. The destination paths are relative to Atlassing and case-sensitive.
   Use clean pinned checkouts, or export the Git tree into a fresh sibling
   directory (example; substitute values from the lock):

   ```bash
   set -euo pipefail
   src=/path/to/authorized/local/clone
   ref=LOCKED_GIT_COMMIT
   dest=../ExactCaseSiblingName
   git -C "$src" cat-file -e "$ref^{commit}"
   mkdir -- "$dest"                     # fails rather than overwriting a sibling
   git -C "$src" archive "$ref" | tar -x -C "$dest"
   test -r "$dest/composer.json"
   ```

   Stop if a locked first-party commit is unavailable. Do not fall back to a
   moving branch, run `composer update`, store credentials in a script, or
   change system-wide Git trust. The number of path dependencies may change
   with the lock; use the list, not a hard-coded count.
3. Verify the clean CLI without running assessments:

   ```bash
   composer --no-plugins --no-scripts install --no-interaction --no-progress --prefer-dist
   APP_ENV=test php bin/console list atlas
   ```

   Composer can still download locked third-party packages from their normal
   sources. An offline run requires a populated Composer cache; it is not
   guaranteed by the first-party exports. This is a local path bootstrap, not a
   hosted workflow fix. A hosted runner still needs an explicitly authorized,
   pinned way to obtain the sibling sources before it invokes `bin/console`.

## Generate the Atlas portfolio dataset

With Python 3 and PyYAML installed, generate a preview from the existing
Atlassing registry and snapshots without running assessments:

```sh
python3 tools/atlas/python-engine/generate_quality_atlas_portfolio.py --output /tmp/atlassing-portfolio.json
```

Without an explicit destination, the command writes
`var/atlas/generated/portfolio-dataset.json`. It does not require an Antora
checkout, modify navigation, or publish a site.

## Canon

- Composer package: `atlassing/atlas`.
- Autoload root: `App\Atlassing\`.
- Business class prefix: `Atlas*`.
- Database table prefix: `atlas_`.
- API owner root: `/api/atlassing/...`.
- Web owner root: `/atlassing/...`.
- No `/src/Domain/`.
- No Port/Adapter pattern.
- Controllers must not render Atlas UI directly; payload is returned to Viewing.

## Import zone

Previous Quality Atlas materials exported from `documentating/documentation` belong under:

```text
import/documentating-export/
```

They are source material for migration, not final runtime UI ownership.

## W01 Atlas engine import

This cumulative slice includes the clean Atlas engine state exported from Documentating/GitHub sync.

Canonical Atlas runtime/state paths:

```text
var/atlas/contract/
var/atlas/repository/
var/atlas/schedule/
var/atlas/card/
var/atlas/component/
var/atlas/generated/
```

Transitional engine path:

```text
tools/atlas/python-engine/
```

The old `.sync/quality-atlas` path is not the target owner path for Atlassing. Documentating should consume Atlas exports for static Antora publication, not own scoring lifecycle.

