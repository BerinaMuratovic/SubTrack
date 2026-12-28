# Phase 2 – Database Schema: Validation

**Status:** All checks passed on 2026-12-28. Phase 2 is complete only after its pull request has been merged.

**Approved so far:** Unless stated otherwise, these approvals apply only to the instructions. V1, V2 and V2a have passed at the end of Groups 1, 2 and 3. V3, V4, V5, V6, V7 and V8 have also passed. In Group 9, the required checks were repeated and V9 was run. All of them passed on 2026-12-28, as described under "Results" at the end of this document.

- **V1:** instructions approved on 2026-12-27.
- **V2:** instructions approved on 2026-12-27. This does not approve the implementation of Group 2, which V2 requires before it may be run.
- **V2a:** instructions approved on 2026-12-27. They were revised afterwards to compare the models with the requirements, display the generated SQL and run `alembic current` with write protection. The revised instructions were approved on 2026-12-27. These approvals covered only the instructions. The implementation of Group 3 was approved separately on 2026-12-27 and completed on 2026-12-27. The V2a validation was completed afterwards and passed on 2026-12-27. The implementation approval does not authorize Group 4 or any later group.
- **V3:** instructions approved on 2026-12-27, including the separation into Groups 4, 5, 6 and 7. The migration file was approved separately on 2026-12-28, at the end of Group 4. Its application to the development database was approved separately on 2026-12-28, at checkpoint 1 in Group 7.
- **V3, the part for Group 5:** revised after the approval above. It now requires that part A of "Test database" in V6 has passed first. The revised instructions were approved on 2026-12-27. This part passed on 2026-12-28.
- **V3, the part for Group 6:** revised after the approval above and expanded, including the tests M5a and M5b. The revised instructions were approved on 2026-12-27. That revision did not change the parts for Groups 4, 5 and 7. Running the tests was approved separately, and this part passed on 2026-12-28. These approvals do not authorize Group 7, applying the migration to the development database `subtrack`, adding seed data or any later implementation.
- **V4 and V5:** instructions approved on 2026-12-27, after they were expanded together with Group 6. Running V4 and running V5 were each approved separately, and both passed on 2026-12-28. These approvals do not authorize Group 7, applying the migration to the development database `subtrack`, adding seed data or any later implementation.
- **V3, the part for Group 7:** revised after the first approval of V3. It now uses the safe migration command and checks all six tables and the applied revision. The revised instructions were approved on 2026-12-27. Revised afterwards for the connection rules and the login check directly before the command. This revision was approved on 2026-12-28 and covers only the instructions. Revised again to check all relevant files and to describe an uncertain result. This revision was approved on 2026-12-28 and covers only the instructions. Running this part was approved separately, and it passed on 2026-12-28.
- **V6, the part for Group 7, and V7:** instructions approved on 2026-12-27. In V6, this part covers the seed command and the migration command. Revised afterwards for the connection rules and the login check directly before the command. The login check in V6 was also revised: it refuses every `PG*` variable before connecting and always connects to `127.0.0.1`. These revisions were approved on 2026-12-28 and cover only the instructions. The revised login check ran for the first time in Group 7 and succeeded. Revised again with tests of the migration function and of failures during the commit, and with stop conditions for the seed command. This revision was approved on 2026-12-28 and covers only the instructions. Running these checks was approved separately, and they passed on 2026-12-28.
- **V6, the part "Test database":** instructions approved on 2026-12-27, including the review of the port protection before part A runs for the first time. This approval did not cover the implementation of Group 5 or the review of the rebuild function that part B requires. The implementation was approved separately on 2026-12-28. Part A was revised to require that a redirected connection is refused without contacting the unintended server, and this revision was approved on 2026-12-28. Part A passed on 2026-12-28. The review for part B and part B itself followed in Group 7. These approvals do not authorize Group 6, Group 7, applying the migration, adding seed data or any later implementation. The order for Group 7 was revised afterwards, and a block that repeated tests of part A was removed. This revision was approved on 2026-12-28 and covers only the instructions.
- **V8:** instructions approved on 2026-12-27, after they were expanded and revised together with Group 8. Running the checks was approved separately, and V8 passed on 2026-12-28.
- **V9:** running the checks as described was approved on 2026-12-28. V9 passed on the same day, after the human developer had confirmed its last point.

The approvals for Group 7 listed above cover only the documentation. Implementing the group, running the tests, applying the migration (checkpoint 1) and running the seed command (checkpoint 2) were each approved separately on 2026-12-28.

**Needs fresh approval:** An approval above does not cover later revisions. No approved section currently has unapproved revisions.

**Not approved yet:** No check in this document is waiting for approval. Pushing the branch, the pull request and its merge are not covered by the approvals above.

Phase 2 is ready for review only when every check below passes. These commands work only after the corresponding group in `plan.md` has been implemented.

## Notes

- The commands are for Windows PowerShell. Every command block starts in the repository root (`SubTrack`) and returns there at the end.
- Run each block completely. If you stop partway, check your location with `Test-Path docker-compose.yml`. It prints `True` in the repository root. If it prints `False` because you are still in `backend`, run `cd ..`.
- Docker Desktop must be running. Start the database with `docker compose up -d --wait`.
- The database commands assume the example user and database name `subtrack`.
- Do not use `docker compose down -v` or run `alembic downgrade` on the development database, because both delete data. The downgrade is tested only in `subtrack_test`.
- Do not record passwords or connection addresses that contain them in the results.

## V1 – Documentation before implementation

**Purpose:** Confirm that Group 1 is complete: the documentation describes the actual project, and it was committed in the correct order before implementation started (R40).

**Prerequisites**

- The documentation work of Group 1 is ready for validation, whether or not Group 1 has already been reported as finished:
  - If Group 1 has been reported as finished, both commits must exist.
  - If work or commits are still pending, V1 can still be used. The result is then decided by the rules for "Passed", "Failed" and "Not possible yet" at the end of this section.
  - A missing commit is never permission to create one. Each commit needs the human developer's explicit approval.
- The branch `feature/phase-2-database-schema` is checked out and not merged yet. After the merge, step 1 shows no commits.
- PostgreSQL, Docker and installed packages are not needed.

V1 is checked at the end of Group 1 and again in Group 9. All commands only read. They create no commits and change no files.

**Terms used in this check**

| Term | Meaning |
|---|---|
| Specification commit | The commit that adds the three Phase 2 specification files |
| Group 1 documentation commit | The commit that contains both `README.md` and `docs/roadmap.md` and makes the changes from Group 1 |
| Implementation commit | A commit that changes at least one file outside `docs`, `README.md` and `CLAUDE.md`, even if it also changes documentation |
| Later documentation commit | A commit after the Group 1 documentation commit that changes only files in `docs`, `README.md` or `CLAUDE.md` |

**Step 1 – Show the branch, the state of the relevant files and all commits:**

```powershell
git branch --show-current
git status --short -- docs/specs/phase-02-database-schema docs/roadmap.md README.md
git --no-pager diff HEAD -- docs/specs/phase-02-database-schema
git --no-pager log --topo-order --reverse --format="%h %s" --name-status main..HEAD
```

`git status` checks **only the files named in the command**, not the entire repository. If it shows nothing, other files may still have uncommitted changes.

`git diff` shows the exact uncommitted changes to specification files that have already been committed once.

The last command lists every commit of this branch, oldest first, with its files. `A` means that a file was added, and `M` that it was modified.

- [ ] The branch is `feature/phase-2-database-schema`.
- [ ] `git status` shows neither `docs/roadmap.md` nor `README.md`, and no specification file as untracked (`??`).
- [ ] `requirements.md` has no uncommitted changes.
- [ ] `plan.md` and `validation.md` either have no uncommitted changes, or `git diff` shows only expected updates: recorded approvals, progress marks (✅) and validation results.
- [ ] Any other uncommitted change to these files has been investigated and explained to the human developer. It is not accepted automatically, and this point stays open until the human developer has decided about it.
- [ ] One commit adds (`A`) `requirements.md`, `plan.md` and `validation.md` in `docs/specs/phase-02-database-schema`. It contains no other file. This is the specification commit.

**Step 2 – Identify the Group 1 documentation commit:**

This command looks at every commit that changes the roadmap, and shows only those that also contain `README.md`:

```powershell
$matchingCommits = @()
foreach ($commit in @(git log --topo-order --reverse --format=%H main..HEAD -- docs/roadmap.md)) {
    $files = @(git diff-tree --no-commit-id --name-only -r $commit)
    if (($files -contains 'README.md') -and ($files -contains 'docs/roadmap.md')) { $matchingCommits += $commit }
}
"Commits with both files: $($matchingCommits.Count)"
foreach ($commit in $matchingCommits) { git --no-pager show $commit }
```

- [ ] One of the commits shown makes the changes from Group 1: it marks Phase 1 as complete and Phase 2 as in progress in the roadmap, and replaces the outdated Phase 1 text in the README. This is the Group 1 documentation commit. If several commits are shown, their contents decide, not their order.
- [ ] This commit contains only `docs/roadmap.md` and `README.md`, and only the changes described in Group 1.
- [ ] It is not the specification commit.

If the number is `0`, use the list from step 1 to decide:

- The changes to the two files are in separate commits: V1 has failed.
- The changes have not been committed yet: the check is not possible yet, unless one of the rules at the end says that V1 has failed.

**Step 3 – Check the order:**

This command lists only the implementation commits, oldest first:

```powershell
git --no-pager log --topo-order --reverse --format="%h %s" main..HEAD -- . ':(exclude)docs' ':(exclude)README.md' ':(exclude)CLAUDE.md'
```

At both stages:

- [ ] In the list from step 1, the specification commit comes before the Group 1 documentation commit.

The remaining points depend on the stage:

| Stage | Expected list | What to check |
|---|---|---|
| End of Group 1 | Empty, because implementation has not started | An empty list confirms that no implementation commit comes before the documentation |
| Group 9 | At least one commit | The first commit in the list is the first implementation commit. Find it in the list from step 1 and compare its position with the Group 1 documentation commit |

- [ ] **At the end of Group 1:** The list is empty.
- [ ] **In Group 9:** The first implementation commit has been identified, and the Group 1 documentation commit comes before it. An empty list is not expected at this stage. In that case, stop and find the reason. The check is not possible yet.

**If implementation commits exist, but the Group 1 documentation commit does not come before all of them, V1 has failed.** This applies at both stages.

Later documentation commits do not affect the result, wherever they appear after the Group 1 documentation commit. Examples are ✅ marks in `plan.md`, results in `validation.md` and the README changes from Group 8.

**Step 4 – Check the current text:**

```powershell
Select-String -Path docs/roadmap.md -Pattern '^## Phase ', '^Status:', '^\| \d+\. ' | ForEach-Object { "$($_.LineNumber): $($_.Line)" }
Select-String -Path README.md -Pattern 'Phase 1', 'phase-1', 'merged' | ForEach-Object { "$($_.LineNumber): $($_.Line)" }
```

If the terminal does not display ✅ correctly, open the file in the editor.

The search in the README is only an aid. The same outdated statement could use other words, so **a search without matches does not prove that the text is correct**. Open `README.md` and read the sections "Current status" and "Get the code" completely.

- [ ] The roadmap marks Phase 1 as complete with ✅ in the status line of its section and in the table "Overall Progress".
- [ ] The roadmap marks Phase 2 as in progress in the same two places.
- [ ] A person has read both README sections completely, and they describe the actual state of the project.
- [ ] Neither the sections nor the matches of the search say that the project is still in Phase 1, that Phase 1 is not merged, or that the application is only on the branch `feature/phase-1-foundation`. Other mentions of Phase 1 are allowed.

**How to record the result**

| Result | Meaning | Examples |
|---|---|---|
| Passed | Every point above that applies to the current stage is confirmed | |
| Failed | The work was done, but the result is wrong | A commit contains an additional file, the order is wrong, or Phase 1 is marked in only one place |
| Not possible yet | The required work has not happened, so there is nothing to check | The specification files are not committed (`??` in `git status`), or the changes to the roadmap and README have not been committed |

- "Not possible yet" is neither passed nor failed. V1 stays open, and implementation does not start.
- If a required commit is missing although an implementation commit already exists, or although Group 1 was reported as finished, V1 has failed.
- **A missing commit is not permission to create one.** Claude stops and reports it. Each commit needs the human developer's explicit approval, as described in Group 1.
- If V1 fails, Claude stops and explains the problem. Existing commits are not changed, for example with `git commit --amend`, `git rebase` or `git reset`, without explicit approval.

## V2 – Alembic installation and configuration

**Purpose:** Confirm that Group 2 is complete: the approved Alembic version is installed, it works with the existing settings, and Group 2 has changed nothing in the database.

**Prerequisites**

- The human developer has separately approved the implementation of Group 2. **At the end of Group 2, step 2 installs packages in `backend/.venv`, so V2 must not be run before that approval.** The approval of these instructions is not enough.
- The changes from Group 2 have been made. If they have not, V2 is not possible yet.
- `backend/.venv` and `.env` exist from Phase 1.
- Steps 3, 4 and 5 need the running development database. The other steps do not.
- All steps are run in the same terminal, so that they use the same environment variables.

V2 is checked at the end of Group 2 and again in Group 9. Apart from the installation at the end of Group 2, all steps only read. They generate and apply no migrations, and create or change no tables.

**Expected state at each stage**

| Check | End of Group 2 | Group 9 |
|---|---|---|
| Packages | Installed in step 2 | Already installed. Nothing is installed again |
| Migration files | None | Only `0001_create_schema.py` |
| `alembic current` | No revision | `0001 (head)` |
| Tables in the development database | None, not even `alembic_version` | The six application tables and `alembic_version` |

**Step 1 – Check the files:**

**1a. Compare the packages with Phase 1.** The source of truth is `backend/requirements.txt` in commit `ed975bac1173569270ca94371c50278d8232148b`, the merge of Phase 1 into `main`. This commit does not change, so the comparison is valid at both stages. Empty lines and comments are ignored:

```powershell
$phase1Commit = 'ed975bac1173569270ca94371c50278d8232148b'
git --no-pager log -1 --format="%H %s" $phase1Commit
$phase1Packages = @(git show "${phase1Commit}:backend/requirements.txt" | ForEach-Object { $_.Trim() } | Where-Object { $_ -and $_ -notmatch '^#' })
$currentPackages = @(Get-Content backend/requirements.txt | ForEach-Object { $_.Trim() } | Where-Object { $_ -and $_ -notmatch '^#' })
"Packages in Phase 1: $($phase1Packages.Count)"
$phase1Packages
"Packages now: $($currentPackages.Count)"
$currentPackages
if ($phase1Packages.Count -gt 0 -and $currentPackages.Count -gt 0) {
    $differences = @(Compare-Object $phase1Packages $currentPackages -CaseSensitive)
    $removed = @($differences | Where-Object { $_.SideIndicator -eq '<=' } | ForEach-Object { $_.InputObject })
    $added = @($differences | Where-Object { $_.SideIndicator -eq '=>' } | ForEach-Object { $_.InputObject })
    "Removed or changed since Phase 1: $($removed -join ', ')"
    "Added or changed since Phase 1: $($added -join ', ')"
    "Only Alembic was added: $(($removed.Count -eq 0) -and ($added.Count -eq 1) -and ($added[0] -ceq 'alembic==1.20.1'))"
} else {
    "One of the lists is empty. The comparison is not possible. Stop."
}
```

- [ ] The first command shows the merge of the pull request for `feature/phase-1-foundation`.
- [ ] Both lists contain packages.
- [ ] `Removed or changed since Phase 1` is empty, so every package and version from Phase 1 is still there.
- [ ] `Added or changed since Phase 1` shows exactly `alembic==1.20.1`.
- [ ] `Only Alembic was added` shows `True`.

**If there is any other difference, V2 has failed.** A changed version appears in both lines, once with the old and once with the new version. Stop before step 2 and report every difference. It is not accepted without the human developer's explicit approval.

**1b. Check the other files:**

```powershell
foreach ($path in 'backend/alembic.ini', 'backend/migrations/env.py', 'backend/migrations/script.py.mako') { "$path exists: $(Test-Path $path)" }
Select-String -Path backend/app/database.py -Pattern '^POOL_TIMEOUT_SECONDS = ' -Context 2, 0
```

- [ ] All three files show `True`.
- [ ] The comment above `POOL_TIMEOUT_SECONDS` refers to Phase 3 and no longer to Phase 2. The value is `0.5`.

Other changes in `database.py` do not cause V2 to fail. V9 checks whether they belong to the approved scope.

**Step 2 – Check the installed packages:**

**2a. Only at the end of Group 2:** Install the packages. Do not run this block in Group 9:

```powershell
cd backend
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
"Exit code of the installation: $LASTEXITCODE"
cd ..
```

- [ ] **At the end of Group 2:** The exit code of the installation is `0`.
- [ ] **In Group 9:** The block was not run.

**2b. At both stages:** Compare the installed versions with `requirements.txt`, then check the dependencies and Alembic. These commands install nothing.

The Python code reads each line with `packaging`, a library that pytest already installs. It also checks packages that are requested in square brackets, such as `psycopg-binary` for `psycopg[binary]`. A line in any format other than `package==version` is reported as a problem and never skipped:

```powershell
$versionCheck = @'
import sys
from importlib.metadata import PackageNotFoundError, requires, version

from packaging.requirements import InvalidRequirement, Requirement

checked = 0
problems = 0

def report(correct, name, expected):
    global problems
    try:
        installed = version(name)
    except PackageNotFoundError:
        installed = None
    result = 'OK' if installed is not None and correct(installed) else 'DIFFERENT'
    if result != 'OK':
        problems += 1
    print(result, name, 'expected:', expected, 'installed:', installed or 'not installed')
    return installed

with open('requirements.txt', encoding='utf-8') as file:
    lines = [line.strip() for line in file]
for number, line in enumerate(lines, start=1):
    if not line or line.startswith('#'):
        continue
    checked += 1
    try:
        requirement = Requirement(line)
        pins = list(requirement.specifier)
    except InvalidRequirement:
        pins = []
    if len(pins) != 1 or pins[0].operator != '==' or '*' in pins[0].version or requirement.marker:
        problems += 1
        print('UNSUPPORTED format in line', number)
        continue
    pinned = pins[0].version
    if report(lambda found: found == pinned, requirement.name, pinned) is None:
        continue
    for text in requires(requirement.name) or []:
        extra = Requirement(text)
        if extra.marker is None or extra.marker.evaluate({'extra': ''}):
            continue
        if any(extra.marker.evaluate({'extra': name}) for name in requirement.extras):
            report(extra.specifier.contains, extra.name, extra.specifier)
print('Lines checked:', checked)
print('Problems:', problems)
sys.exit(1 if problems or not checked else 0)
'@
cd backend
.\.venv\Scripts\python.exe -c $versionCheck
"Exit code of the version check: $LASTEXITCODE"
"Lines expected: $($currentPackages.Count)"
.\.venv\Scripts\python.exe -m pip check
"Exit code of pip check: $LASTEXITCODE"
.\.venv\Scripts\python.exe -m alembic --version
cd ..
```

| Check | End of Group 2 | Group 9 |
|---|---|---|
| Installed versions | Every line from `requirements.txt` shows `OK` after the installation | The same, without a new installation |
| `pip check` | No broken requirements, exit code `0` | The same |
| Alembic | `1.20.1` | The same |

- [ ] Every package in `requirements.txt`, and `psycopg-binary`, is listed with `OK`. No line shows `DIFFERENT` or `UNSUPPORTED`.
- [ ] `Problems` is `0`, the exit code of the version check is `0`, and `Lines checked` is the same as `Lines expected`.
- [ ] `pip check` reports no broken requirements, and its exit code is `0`.
- [ ] Alembic reports version `1.20.1`.

**If Alembic 1.20.1 is not compatible, stop and report the problem.** This is the case if pip finds conflicting requirements, `pip check` reports a problem, or Alembic does not start. Do not select another version, change the version of another package or skip the dependency check. The human developer decides how to continue. A failed download is not an incompatibility, but it is also a reason to stop and report.

**If a package is missing or different in Group 9, stop and report it.** Do not install it to make the check pass, because the cause would then remain unknown. A new installation needs the human developer's approval, and the checks that have already been run must then be repeated.

**Step 3 – Check the configuration:**

**3a. Read the files.** Search the configuration for addresses and credentials, and `env.py` for the way it connects:

```powershell
Select-String -Path backend/alembic.ini -Pattern 'sqlalchemy\.url', '://', 'localhost', '127\.0\.0\.1', 'password', 'user' | ForEach-Object { "$($_.LineNumber): $($_.Line)" }
Get-ChildItem backend/migrations -Recurse -File -Include *.py, *.mako | Select-String -Pattern '://', 'localhost', '127\.0\.0\.1', 'password' | ForEach-Object { "$($_.Filename):$($_.LineNumber): $($_.Line)" }
Select-String -Path backend/migrations/env.py -Pattern 'Settings', 'create_database_engine', 'engine_from_config', 'create_engine', 'sqlalchemy\.url' | ForEach-Object { "$($_.LineNumber): $($_.Line)" }
```

The searches are only an aid. Also read `alembic.ini`, `env.py` and `script.py.mako` completely.

- [ ] `alembic.ini` contains no database address, not even as an example or a comment. Links to the Alembic documentation are allowed.
- [ ] Neither `alembic.ini` nor any file in `migrations` contains credentials. In Group 9, the column name `password_hash` in the migration file is allowed.
- [ ] Without a connection provided by the tests, `env.py` uses `Settings` and `create_database_engine`. It does not create its own engine or read an address from `alembic.ini`.

**3b. Verify the database target.** Alembic follows the application settings, while step 5 uses the database in the Docker container. Both commands could succeed with two different databases. This check therefore compares their identity: the database name, the unique identifier that PostgreSQL creates for each installation, and the start time of the server.

PostgreSQL itself converts all three values to text, with the start time in whole microseconds since 1970 in UTC. Both programs only pass this text on, so number formats and time zones cannot cause a difference. The Python code runs `alembic current` and reads the identity through the same connection that Alembic opens:

```powershell
$targetCheck = @'
from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, event

QUERY = (
    'SELECT current_database()::text, system_identifier::text, '
    '(extract(epoch FROM pg_postmaster_start_time()) * 1000000)::bigint::text '
    'FROM pg_control_system()'
)
targets = set()

def remember_target(connection):
    row = connection.exec_driver_sql(QUERY).one()
    targets.add('|'.join(row))
    connection.rollback()

event.listen(Engine, 'engine_connect', remember_target)
command.current(Config('alembic.ini'))
print('Target=' + ';'.join(sorted(targets)))
'@
cd backend
$alembicOutput = .\.venv\Scripts\python.exe -c $targetCheck
$targetExitCode = $LASTEXITCODE
cd ..
$alembicTarget = "$($alembicOutput | Where-Object { $_ -like 'Target=*' })" -replace '^Target=', ''
$dockerTarget = "$(docker compose exec -T db psql -U subtrack -d subtrack -At -c 'SELECT current_database()::text, system_identifier::text, (extract(epoch FROM pg_postmaster_start_time()) * 1000000)::bigint::text FROM pg_control_system()')"
"Exit code:             $targetExitCode"
"Used by Alembic:       $alembicTarget"
"Docker container:      $dockerTarget"
"Same database:         $(($alembicTarget -ne '') -and ($alembicTarget -ceq $dockerTarget))"
```

- [ ] The exit code is `0`. Both lines show `subtrack` and two whole numbers, separated by `|`.
- [ ] `Same database` shows `True`.

**If `Same database` shows `False`, stop.** The results of steps 3c, 4 and 5 would not describe one database. Do not change the settings or the database to make the check pass before the cause has been reported. If the container was restarted between the two queries, repeat only this check. If the database cannot be reached, start it and repeat the check. This does not mean that Alembic is configured incorrectly.

**3c. Confirm the behavior.** The first command connects to the development database and only reads. The second one uses the invalid port `0`. An existing value of `POSTGRES_PORT` in this terminal is saved before and restored afterwards, even if an error occurs:

```powershell
cd backend
.\.venv\Scripts\python.exe -m alembic current
"Exit code of alembic current: $LASTEXITCODE"
$originalPort = $env:POSTGRES_PORT
try {
    $env:POSTGRES_PORT = '0'
    .\.venv\Scripts\python.exe -m alembic current
    "Exit code with an invalid setting: $LASTEXITCODE"
} finally {
    if ($null -eq $originalPort) {
        Remove-Item Env:POSTGRES_PORT -ErrorAction SilentlyContinue
    } else {
        $env:POSTGRES_PORT = $originalPort
    }
}
"Environment restored: $($env:POSTGRES_PORT -ceq $originalPort)"
cd ..
```

- [ ] `alembic current` ends with exit code `0` and shows the state for the current stage: no revision at the end of Group 2, and `0001 (head)` in Group 9.
- [ ] With the invalid port, the exit code is not `0`. The command fails before connecting, and the error names `postgres_port`. This proves that `env.py` loads the existing `Settings`. The error does not show the password.
- [ ] `Environment restored` shows `True`. If it does not, close the terminal and use a new one before continuing.

**Step 4 – Check the logger and the pool timeout:**

The first command imports the logger that the health check of the backend uses to report database errors. It checks this logger before and after Alembic loads its configuration in the same process, and therefore needs the database. The second command creates the engine without connecting:

```powershell
$loggerCheck = @'
import logging
from alembic import command
from alembic.config import Config
from app.services.health import logger

print('Logger:', logger.name)
print('Active before Alembic:', logger.isEnabledFor(logging.ERROR))
command.current(Config('alembic.ini'))
print('Active after Alembic:', logger.isEnabledFor(logging.ERROR))
'@
cd backend
.\.venv\Scripts\python.exe -c $loggerCheck
.\.venv\Scripts\python.exe -c "from app.config import Settings; from app.database import create_database_engine; print('Pool timeout:', create_database_engine(Settings()).pool.timeout())"
cd ..
```

- [ ] The logger is `app.services.health`.
- [ ] `Active before Alembic` and `Active after Alembic` both show `True`. If the first one shows `False`, the check proves nothing. Stop and find the cause.
- [ ] The second command shows `Pool timeout: 0.5`.

**Step 5 – Check that there is no unexpected migration or table:**

Continue only if `Same database` was `True` in step 3b.

```powershell
Get-ChildItem backend/migrations -Recurse -File -Filter *.py | Select-Object -ExpandProperty Name
docker compose exec db psql -U subtrack -d subtrack -c "\dt"
```

- [ ] **At the end of Group 2:** The first command shows only `env.py`, so no migration has been generated. `\dt` finds no tables, so no migration has been applied and no application table exists.
- [ ] **In Group 9:** The first command shows only `env.py` and `0001_create_schema.py`. `\dt` shows the six application tables and `alembic_version`.

If a migration file or a table exists at the end of Group 2, stop and report it. Do not delete anything and do not run a downgrade.

**Step 6 – Repeat the tests from Phase 1:**

These tests need neither PostgreSQL nor Docker. The database may be running, but the tests do not use it:

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest tests/test_config.py tests/test_database.py tests/test_health.py
cd ..
```

- [ ] The result is `33 passed`, with no failed or skipped tests.

If a test fails, stop and find the cause. Do not change or remove tests to make them pass.

**Stop conditions**

V2 passes only if every point for the current stage is confirmed. Otherwise, stop, report the result and do not continue with the next group. This applies especially if:

- A package from Phase 1 was removed or changed, or a package other than `alembic==1.20.1` was added.
- An installed version differs from `requirements.txt`, or a line has an unsupported format.
- Alembic 1.20.1 is not compatible.
- A file contains credentials or a database address.
- `env.py` does not use the existing settings and engine.
- Alembic and the Docker container do not use the same database.
- The logger of the health check is switched off.
- The pool timeout is not 0.5 seconds.
- An unexpected migration or table exists.
- A test from Phase 1 fails.

## V2a – Models

**Purpose:** Confirm that Group 3 is complete: the models match the approved requirements, and Alembic still works with the modified `env.py`. V2a must pass before Alembic generates the migration in Group 4.

**Prerequisites**

- The human developer has separately approved the implementation of Group 3, and its changes have been made.
- Steps 1 and 2 need no PostgreSQL. Step 3 needs the running development database.

V2a is checked at the end of Group 3 and again in Group 9. It creates no migration and changes no database.

**If a step fails, stop and report it.** Do not continue with the next step. Do not change the models, the expected values or the check just to make it pass. The human developer decides how to continue.

**Step 1 – Check the registration of the models:**

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Push-Location backend
    try {
        .\.venv\Scripts\python.exe -m pytest -v tests/test_models.py
        if ($LASTEXITCODE -ne 0) { throw 'V2a step 1 failed. Stop here.' }
        'V2a step 1 passed.'
    } finally { Pop-Location }
}
```

- [ ] The block ends with `V2a step 1 passed.`, without PostgreSQL.
- [ ] After importing `app.models`, `Base.metadata` contains at least the six expected Phase 2 tables: `users`, `categories`, `subscriptions`, `reminder_rules`, `subscription_reminder_rules` and `reminder_notifications`. Additional tables do not cause the test to fail.
- [ ] `env.py` imports the models and sets `target_metadata` to `Base.metadata`. This is checked by reading the file.

**Step 2 – Compare the models with the requirements, without a database:**

The code displays the generated SQL for a person to read. It then compares SQLAlchemy's own objects with a list of expected values. It creates no engine and opens no connection, so the SQL cannot be executed.

The expected values are written by hand from the requirements, never from the models. The comments name the source of each part. If a requirement changes with approval, this list must be updated too:

```powershell
$modelCheck = @'
import sys
import warnings
from pathlib import Path

from sqlalchemy import CheckConstraint, Column, ForeignKeyConstraint, PrimaryKeyConstraint, UniqueConstraint
from sqlalchemy.dialects import postgresql
from sqlalchemy.exc import SAWarning
from sqlalchemy.orm import configure_mappers
from sqlalchemy.schema import CreateIndex, CreateTable
from sqlalchemy.sql import operators
from sqlalchemy.sql.elements import BinaryExpression, BooleanClauseList, TextClause
from sqlalchemy.sql.functions import FunctionElement

warnings.simplefilter('error', SAWarning)

from app.models import Base

# ---------- Expected values ----------

TIME = 'TIMESTAMP WITH TIME ZONE'
AUTO_ID = ('BIGINT', 'required', 'identity always')                       # D19
CREATED = (TIME, 'required', 'default now()')                             # section 3.1
UPDATED = (TIME, 'required', 'default now()', 'set when edited')          # section 3.1, D16

COLUMNS = {
    # R1
    'users.id': AUTO_ID,
    'users.email': ('VARCHAR(254)', 'required'),
    'users.password_hash': ('VARCHAR(255)', 'required'),
    'users.reminders_enabled': ('BOOLEAN', 'required', 'default true'),
    'users.created_at': CREATED,
    'users.updated_at': UPDATED,
    # R2
    'categories.id': AUTO_ID,
    'categories.user_id': ('BIGINT', 'required'),
    'categories.name': ('VARCHAR(50)', 'required'),
    'categories.created_at': CREATED,
    # R3
    'subscriptions.id': AUTO_ID,
    'subscriptions.user_id': ('BIGINT', 'required'),
    'subscriptions.category_id': ('BIGINT', 'optional'),
    'subscriptions.service_name': ('VARCHAR(100)', 'required'),
    'subscriptions.price': ('NUMERIC(10, 2)', 'required'),
    'subscriptions.currency': ('VARCHAR(3)', 'required'),
    'subscriptions.billing_cycle': ('VARCHAR(20)', 'required'),
    'subscriptions.next_renewal_date': ('DATE', 'optional'),
    'subscriptions.status': ('VARCHAR(20)', 'required', 'default \'active\''),
    'subscriptions.notes': ('TEXT', 'optional'),
    'subscriptions.created_at': CREATED,
    'subscriptions.updated_at': UPDATED,
    # R4
    'reminder_rules.id': AUTO_ID,
    'reminder_rules.user_id': ('BIGINT', 'required'),
    'reminder_rules.days_before': ('SMALLINT', 'required'),
    'reminder_rules.created_at': CREATED,
    # R5
    'subscription_reminder_rules.subscription_id': ('BIGINT', 'required'),
    'subscription_reminder_rules.reminder_rule_id': ('BIGINT', 'required'),
    'subscription_reminder_rules.user_id': ('BIGINT', 'required'),
    # R6
    'reminder_notifications.id': AUTO_ID,
    'reminder_notifications.subscription_id': ('BIGINT', 'required'),
    'reminder_notifications.renewal_date': ('DATE', 'required'),
    'reminder_notifications.days_before': ('SMALLINT', 'required'),
    'reminder_notifications.status': ('VARCHAR(20)', 'required', 'default \'pending\''),
    'reminder_notifications.sent_at': (TIME, 'optional'),
    'reminder_notifications.created_at': CREATED,
}

KEYS = {
    # R1 to R6: primary keys
    'pk_users': ('users', 'primary key', ['id']),
    'pk_categories': ('categories', 'primary key', ['id']),
    'pk_subscriptions': ('subscriptions', 'primary key', ['id']),
    'pk_reminder_rules': ('reminder_rules', 'primary key', ['id']),
    'pk_subscription_reminder_rules': (
        'subscription_reminder_rules', 'primary key', ['subscription_id', 'reminder_rule_id']),
    'pk_reminder_notifications': ('reminder_notifications', 'primary key', ['id']),
    # R11: needed for the composite foreign keys
    'uq_categories_user_id_id': ('categories', 'unique', ['user_id', 'id']),
    'uq_subscriptions_user_id_id': ('subscriptions', 'unique', ['user_id', 'id']),
    'uq_reminder_rules_user_id_id': ('reminder_rules', 'unique', ['user_id', 'id']),
    # R19: unique combinations
    'uq_users_email': ('users', 'unique', ['email']),
    'uq_reminder_rules_user_id_days_before': ('reminder_rules', 'unique', ['user_id', 'days_before']),
    'uq_reminder_notifications_subscription_renewal_days': (
        'reminder_notifications', 'unique', ['subscription_id', 'renewal_date', 'days_before']),
}

# R8 and R13: table, columns, target table, target columns, action when the target row is deleted
FOREIGN_KEYS = {
    'fk_categories_user': ('categories', ['user_id'], 'users', ['id'], 'CASCADE'),
    'fk_subscriptions_user': ('subscriptions', ['user_id'], 'users', ['id'], 'CASCADE'),
    'fk_subscriptions_category': (
        'subscriptions', ['user_id', 'category_id'], 'categories', ['user_id', 'id'], 'SET NULL (category_id)'),
    'fk_reminder_rules_user': ('reminder_rules', ['user_id'], 'users', ['id'], 'CASCADE'),
    'fk_subscription_reminder_rules_subscription': (
        'subscription_reminder_rules', ['user_id', 'subscription_id'], 'subscriptions', ['user_id', 'id'], 'CASCADE'),
    'fk_subscription_reminder_rules_reminder_rule': (
        'subscription_reminder_rules', ['user_id', 'reminder_rule_id'], 'reminder_rules', ['user_id', 'id'], 'CASCADE'),
    'fk_reminder_notifications_subscription': (
        'reminder_notifications', ['subscription_id'], 'subscriptions', ['id'], 'CASCADE'),
}

# R17 and R18: table, name, condition
CHECK_LINES = r'''
users ck_users_email_lowercase email = lower(email)
users ck_users_email_format email ~ '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$'
users ck_users_password_hash_not_blank password_hash ~ '[^[:space:]]'
categories ck_categories_name_not_blank name ~ '[^[:space:]]'
subscriptions ck_subscriptions_service_name_not_blank service_name ~ '[^[:space:]]'
subscriptions ck_subscriptions_price_finite_non_negative price >= 0 AND price <> 'NaN'::numeric AND price <> 'Infinity'::numeric
subscriptions ck_subscriptions_currency_format currency ~ '^[A-Z]{3}$'
subscriptions ck_subscriptions_billing_cycle_allowed billing_cycle IN ('weekly', 'monthly', 'quarterly', 'yearly')
subscriptions ck_subscriptions_status_allowed status IN ('active', 'paused', 'cancelled')
subscriptions ck_subscriptions_active_has_renewal_date status <> 'active' OR next_renewal_date IS NOT NULL
reminder_rules ck_reminder_rules_days_before_range days_before BETWEEN 0 AND 60
reminder_notifications ck_reminder_notifications_days_before_range days_before BETWEEN 0 AND 60
reminder_notifications ck_reminder_notifications_status_allowed status IN ('pending', 'sent', 'failed')
reminder_notifications ck_reminder_notifications_sent_at_matches_status (status = 'sent') = (sent_at IS NOT NULL)
'''
CHECKS = {}
for line in CHECK_LINES.strip().splitlines():
    table, name, condition = line.split(' ', 2)
    CHECKS[name] = (table, condition)

INDEXES = {
    # R12
    'uq_categories_user_id_lower_name': ('categories', 'unique', ['user_id', 'lower(name)']),
    # R21
    'ix_subscriptions_user_id_next_renewal_date': ('subscriptions', 'not unique', ['user_id', 'next_renewal_date']),
    'ix_subscriptions_user_id_category_id': ('subscriptions', 'not unique', ['user_id', 'category_id']),
    'ix_subscription_reminder_rules_user_id_reminder_rule_id': (
        'subscription_reminder_rules', 'not unique', ['user_id', 'reminder_rule_id']),
}

# R7, in both directions (V4) and read-only (plan.md).
# Each join must use exactly the columns of the foreign key from R8.
def join_of(name):
    table, columns, target, target_columns, action = FOREIGN_KEYS[name]
    pairs = [(target + '.' + there, table + '.' + here) for here, there in zip(columns, target_columns, strict=True)]
    return sorted(pairs), sorted(sorted(pair) for pair in pairs)

RELATIONSHIPS = {}
for name in (
    'fk_categories_user', 'fk_subscriptions_user', 'fk_reminder_rules_user',
    'fk_subscriptions_category', 'fk_reminder_notifications_subscription',
):
    child, parent = FOREIGN_KEYS[name][0], FOREIGN_KEYS[name][2]
    RELATIONSHIPS[parent + ' > ' + child] = ('ONETOMANY', 'viewonly', None, join_of(name), None)
    RELATIONSHIPS[child + ' > ' + parent] = ('MANYTOONE', 'viewonly', None, join_of(name), None)
link = 'subscription_reminder_rules'
to_subscription = join_of('fk_subscription_reminder_rules_subscription')
to_rule = join_of('fk_subscription_reminder_rules_reminder_rule')
RELATIONSHIPS['subscriptions > reminder_rules'] = ('MANYTOMANY', 'viewonly', link, to_subscription, to_rule)
RELATIONSHIPS['reminder_rules > subscriptions'] = ('MANYTOMANY', 'viewonly', link, to_rule, to_subscription)

# ---------- Actual values from the models ----------

configure_mappers()
dialect = postgresql.dialect()
ddl_compiler = dialect.ddl_compiler(dialect, None)
tables = Base.metadata.sorted_tables

def names_of(columns):
    return [column.name for column in columns]

def full_name(column):
    return column.table.name + '.' + column.name

def column_facts(column):
    facts = [column.type.compile(dialect=dialect), 'optional' if column.nullable else 'required']
    if column.identity is not None:
        facts.append('identity always' if column.identity.always else 'identity by default')
    elif column.server_default is not None:
        # The same function creates the default in CREATE TABLE. Text therefore has quotation marks.
        facts.append('default ' + str(ddl_compiler.get_column_default_string(column)))
    if column.onupdate is not None:
        facts.append('set when edited')
    return tuple(facts)

def index_part(part):
    if isinstance(part, Column):
        return part.name
    if isinstance(part, FunctionElement) and all(isinstance(item, Column) for item in part.clauses):
        return part.name + '(' + ', '.join(names_of(part.clauses)) + ')'
    return 'unsupported ' + type(part).__name__

def join_facts(join, pairs):
    if join is None:
        return None
    is_and = isinstance(join, BooleanClauseList) and join.operator is operators.and_
    conditions = []
    for part in list(join.clauses) if is_and else [join]:
        if not (
            isinstance(part, BinaryExpression) and part.operator is operators.eq
            and isinstance(part.left, Column) and isinstance(part.right, Column)
        ):
            return 'unsupported join: ' + str(join)
        conditions.append(sorted([full_name(part.left), full_name(part.right)]))
    foreign_key = sorted((full_name(target), full_name(foreign)) for target, foreign in pairs)
    return foreign_key, sorted(conditions)

columns, keys, foreign_keys, checks, indexes, relationships = [], [], [], [], [], []
for table in tables:
    print(str(CreateTable(table).compile(dialect=dialect)).strip() + ';')
    columns += [(full_name(column), column_facts(column)) for column in table.columns]
    for item in table.constraints:
        if isinstance(item, PrimaryKeyConstraint):
            keys.append((item.name, (table.name, 'primary key', names_of(item.columns))))
        elif isinstance(item, UniqueConstraint):
            keys.append((item.name, (table.name, 'unique', names_of(item.columns))))
        elif isinstance(item, ForeignKeyConstraint):
            foreign_keys.append((item.name, (
                table.name, names_of(part.parent for part in item.elements),
                item.referred_table.name, names_of(part.column for part in item.elements), item.ondelete,
            )))
        elif isinstance(item, CheckConstraint) and isinstance(item.sqltext, TextClause):
            checks.append((item.name, (table.name, ' '.join(item.sqltext.text.split()))))
        else:
            sys.exit('STOP: unsupported constraint in ' + table.name + ': ' + str(item.name))
    for item in table.indexes:
        print(str(CreateIndex(item).compile(dialect=dialect)).strip() + ';')
        kind = 'unique' if item.unique else 'not unique'
        indexes.append((item.name, (table.name, kind, [index_part(part) for part in item.expressions])))
    print()
for mapper in Base.registry.mappers:
    for item in mapper.relationships:
        relationships.append((mapper.local_table.name + ' > ' + item.target.name, (
            item.direction.name,
            'viewonly' if item.viewonly else 'writable',
            None if item.secondary is None else item.secondary.name,
            join_facts(item.primaryjoin, item.synchronize_pairs),
            join_facts(item.secondaryjoin, item.secondary_synchronize_pairs),
        )))

# ---------- Comparison ----------

problems = 0

def problem(*text):
    global problems
    problems += 1
    print('PROBLEM:', *text)

def compare(title, total, expected, found):
    actual = dict(found)
    if len(expected) != total:
        problem(title, 'should contain', total, 'expected values, but contains', len(expected))
    if len(actual) != len(found):
        problem(title, 'contains two entries with the same name, or several without a name')
    for name in sorted(expected.keys() | actual.keys(), key=str):
        if expected.get(name) != actual.get(name):
            problem(title, name)
            print('  expected:', expected.get(name, 'nothing'))
            print('  found:   ', actual.get(name, 'nothing'))
    print(title + ':', len(expected), 'expected,', len(found), 'found')

compare('Columns', 36, COLUMNS, columns)
compare('Primary keys and unique rules', 12, KEYS, keys)
compare('Foreign keys', 7, FOREIGN_KEYS, foreign_keys)
compare('Checks', 14, CHECKS, checks)
compare('Indexes', 4, INDEXES, indexes)
compare('Relationships', 12, RELATIONSHIPS, relationships)

# Search for typing mistakes. This only shows that the text occurs somewhere in the document.
folder = Path('../docs/specs/phase-02-database-schema')
plan = (folder / 'plan.md').read_text(encoding='utf-8')
requirements = ' '.join((folder / 'requirements.md').read_text(encoding='utf-8').split())
for name in [*KEYS, *FOREIGN_KEYS, *CHECKS, *INDEXES]:
    if '`' + name + '`' not in plan:
        problem('This name does not occur in plan.md:', name)
for name, (table, condition) in CHECKS.items():
    if condition not in requirements:
        problem('This condition does not occur in requirements.md:', name)

for module in ('app.config', 'psycopg'):
    if module in sys.modules:
        problem('The check must not load', module)
print('Problems:', problems)
sys.exit(1 if problems else 0)
'@
& {
    $ErrorActionPreference = 'Stop'
    Push-Location backend
    try {
        .\.venv\Scripts\python.exe -c $modelCheck
        if ($LASTEXITCODE -ne 0) { throw 'V2a step 2 failed. Stop here.' }
        'V2a step 2 passed.'
    } finally { Pop-Location }
}
```

**What this step proves**

| Part | It proves | It does not prove |
|---|---|---|
| Comparison of the models with the expected values | The models contain exactly the listed columns, keys, rules, indexes and relationships | That the expected values themselves are correct |
| Search for the 37 names in `plan.md` | Each name occurs there, so it probably contains no typing mistake | That the name belongs to the right table or rule |
| Search for the 14 conditions in `requirements.md` | Each condition occurs there word for word | That the condition is assigned to the right table or name |

The script does not check the expected types, defaults, keys, indexes or relationships against the documents. Only the human review does this.

**Automatic result**

- [ ] The output shows 36 columns, 12 primary keys and unique rules, 7 foreign keys, 14 checks, 4 indexes and 12 relationships, each time with the same number expected and found.
- [ ] `Problems` is `0`, and the block ends with `V2a step 2 passed.`

**Human review of the expected values**

- [ ] A person has compared every expected value in the script with the documents: section 3.1, R1 to R8, R11 to R13, R17 to R19, R21, D16 and D19 in `requirements.md`, and the names and the choice of read-only relationships in `plan.md`. For each condition, this includes its table and name. The review is needed once, and again after every change to the list or its sources.

**Human review of the generated SQL**

A person has compared the displayed SQL with `requirements.md` and with the approved design decisions in Group 3 of `plan.md`:

- [ ] Types and required or optional columns match R1 to R6. PostgreSQL's full name for `TIMESTAMPTZ` is `TIMESTAMP WITH TIME ZONE`.
- [ ] Defaults match: `now()`, `true`, `'active'` and `'pending'`.
- [ ] The five `id` columns use `GENERATED ALWAYS AS IDENTITY`. `subscription_reminder_rules` has no `id`.
- [ ] Primary keys, foreign keys, deletion behavior, unique rules and `CHECK` conditions match and belong to the right table.
- [ ] Indexes match R12 and R21.
- [ ] All names match the list in `plan.md`.
- [ ] The SQL contains nothing that the two documents do not mention, such as additional options.

Relationships and the setting of `updated_at` exist only in Python, so they do not appear in the SQL.

`CHECK` conditions are SQL text even in SQLAlchemy. The script compares them as text, ignoring only line breaks and repeated spaces. V5 tests their effect in PostgreSQL.

**Step 3 – Run `alembic current` with write protection:**

The Python code calls the function behind `alembic current`, and `env.py` opens the connection as usual. Two temporary listeners have different tasks:

1. `open_read_only` **protects** the connection. It adds an option before the connection is opened. PostgreSQL then makes every transaction read-only by default, including SQLAlchemy's own first queries. If Alembic tried to create `alembic_version`, PostgreSQL would reject this.
2. `verify_read_only` **checks** the connection that `env.py` receives, before Alembic uses it. If it is not read-only, the connection is closed and the check stops. This listener does not make the connection read-only itself.

After `alembic current`, the script confirms that each listener ran exactly once:

| Listeners that work | Connection | What happens |
|---|---|---|
| Both | Read-only and checked | `alembic current` runs, and the step can pass. |
| Only `open_read_only` | Read-only, but not checked | `alembic current` runs. The step then fails, because `verified` is empty. |
| Only `verify_read_only` | Writable | The listener raises an error before Alembic uses the connection. The step fails. |
| Neither | Writable and not checked | `alembic current` runs without write protection. The step fails only afterwards, because `opened` and `verified` are empty. |

In the last case, the listeners prevent nothing. The script notices the problem only after Alembic has finished. No change is expected even then, because Alembic runs `current` with `dont_mutate=True`: it does not create `alembic_version` and runs no migrations. This is Alembic's own behavior, not a protection by PostgreSQL.

The comparison of the tables before and afterwards would show a table that was added or removed. It would not show other changes, for example to rows or columns, and it cannot undo anything.

The check also compares the identity of the database, as in step 3b of V2. This works because the Docker image creates the role from `POSTGRES_USER` as a superuser. If PostgreSQL refuses the query, the step fails.

Afterwards, it checks that the connection is closed. PostgreSQL can need a moment to remove a closed connection from its list, so the query runs up to five times, with one second between attempts. It never closes a connection itself.

Set `$stage` to `Group 3` or `Group 9` first:

```powershell
$stage = 'Group 3'
$currentCheck = @'
import io
import json
import sys

from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, event

IDENTITY = (
    'SELECT current_database()::text, system_identifier::text, '
    '(extract(epoch FROM pg_postmaster_start_time()) * 1000000)::bigint::text '
    'FROM pg_control_system()'
)
opened = []
verified = []

def open_read_only(dialect, record, arguments, parameters):
    if 'options' in parameters or 'application_name' in parameters:
        raise RuntimeError('The connection already has its own options.')
    parameters['options'] = '-c default_transaction_read_only=on'
    parameters['application_name'] = 'subtrack_v2a'
    opened.append(True)
    # Returning nothing lets the project's own listener open the connection.

def verify_read_only(connection):
    try:
        if connection.exec_driver_sql('SHOW transaction_read_only').scalar_one() != 'on':
            raise RuntimeError('The connection is not read-only.')
        verified.append('|'.join(connection.exec_driver_sql(IDENTITY).one()))
        connection.rollback()
    except BaseException:
        connection.invalidate()
        connection.close()
        raise

output = io.StringIO()
event.listen(Engine, 'do_connect', open_read_only)
try:
    event.listen(Engine, 'engine_connect', verify_read_only)
    try:
        command.current(Config('alembic.ini', stdout=output))
    finally:
        event.remove(Engine, 'engine_connect', verify_read_only)
finally:
    event.remove(Engine, 'do_connect', open_read_only)

if len(opened) != 1 or len(verified) != 1:
    sys.exit('STOP: Expected exactly one protected connection.')
print(json.dumps({'target': verified[0], 'output': output.getvalue()}))
'@
& {
    $ErrorActionPreference = 'Stop'
    function Read-Database($sql) {
        $answer = docker compose exec -T db psql -X -U subtrack -d subtrack -At -c $sql
        if ($LASTEXITCODE -ne 0) { throw 'V2a step 3 failed: the database could not be read. Stop here.' }
        $answer | Where-Object { $_ }
    }
    $tableQuery = "SELECT schemaname || '.' || tablename FROM pg_tables WHERE schemaname NOT IN ('pg_catalog', 'information_schema')"
    $identityQuery = 'SELECT current_database()::text, system_identifier::text, (extract(epoch FROM pg_postmaster_start_time()) * 1000000)::bigint::text FROM pg_control_system()'
    $connectionQuery = "SELECT count(*) FROM pg_stat_activity WHERE application_name = 'subtrack_v2a'"
    switch ($stage) {
        'Group 3' { $expectedOutput = ''; $expectedTables = @() }
        'Group 9' {
            $expectedOutput = "0001 (head)`n"
            $expectedTables = 'alembic_version', 'users', 'categories', 'subscriptions', 'reminder_rules', 'subscription_reminder_rules', 'reminder_notifications' | ForEach-Object { "public.$_" }
        }
        default { throw 'Set $stage to Group 3 or Group 9.' }
    }
    $expectedText = @($expectedTables | Sort-Object) -join ', '

    $before = @(Read-Database $tableQuery | Sort-Object) -join ', '
    "Tables before:     $before"
    if ($before -cne $expectedText) { throw 'V2a step 3 failed: unexpected tables. Alembic was not started. Stop here.' }

    Push-Location backend
    try {
        $json = .\.venv\Scripts\python.exe -c $currentCheck
        $exitCode = $LASTEXITCODE
    } finally { Pop-Location }

    $after = @(Read-Database $tableQuery | Sort-Object) -join ', '
    $dockerTarget = "$(Read-Database $identityQuery)"
    foreach ($attempt in 1..5) {
        $openConnections = "$(Read-Database $connectionQuery)"
        if ($openConnections -ceq '0') { break }
        if ($attempt -lt 5) { Start-Sleep -Seconds 1 }
    }
    "Tables afterwards: $after"
    "Open connections:  $openConnections (attempt $attempt of 5)"
    "Exit code:         $exitCode"

    $problems = @()
    if ($after -cne $expectedText) { $problems += 'the tables changed' }
    if ($openConnections -cne '0') { $problems += 'a connection is still open after five attempts' }
    if ($exitCode -ne 0) {
        $problems += 'alembic current failed'
    } else {
        $result = $json | ConvertFrom-Json
        "Alembic output:    $($result.output)"
        "Same database:     $($result.target -ceq $dockerTarget)"
        if ($result.output -cne $expectedOutput) { $problems += 'unexpected output of alembic current' }
        if ($result.target -cne $dockerTarget) { $problems += 'Alembic uses another database' }
    }
    if ($problems.Count -gt 0) { throw "V2a step 3 failed: $($problems -join '; '). Stop here." }
    'V2a step 3 passed.'
}
```

| Line | End of Group 3 | Group 9 |
|---|---|---|
| Both `Tables` lines | Empty, not even `alembic_version` | The six application tables and `alembic_version` |
| `Open connections` | `0` | `0` |
| `Exit code` | `0` | `0` |
| `Alembic output` | Empty, because no revision exists | `0001 (head)` |
| `Same database` | `True` | `True` |

- [ ] The lines match the current stage, and the block ends with `V2a step 3 passed.`

Alembic would also show nothing if `alembic_version` existed without a revision. The comparison of the tables detects this case.

This step proves that the modified `env.py` loads the models without an error and connects. It does not prove that `target_metadata` is set correctly. The third point of step 1 checks this by reading the file.

If an unexpected table or an open connection is found, report it. Do not delete, change or stop anything, and do not run a downgrade.

**Result at the end of Group 3: passed on 2026-12-27**

All three steps completed successfully, and the human developer completed and approved the manual review.

| Part | Result |
|---|---|
| Step 1: registration | Passed. All six tables are registered, and `env.py` uses `Base.metadata`. |
| Step 2: automatic comparison | Passed with `Problems: 0`. |
| Step 2: review of the expected values | Passed: 36 columns, 12 primary keys and unique rules, 7 foreign keys, 14 checks, 4 indexes and 12 relationships. |
| Step 2: review of the generated SQL | Passed. No unexpected schema objects or discrepancies were identified. |
| Source code review: `updated_at` | Both columns, in `User` and `Subscription`, use `onupdate=func.now()`. |
| Source code review: relationships | All 12 explicitly specify `viewonly=True`. |
| Step 3: `alembic current` | Passed. The read-only check made no database changes. No application tables and no `alembic_version` table were created. |

PostgreSQL has not executed the generated SQL yet. The schema and its rules are tested in Group 6. The initial V2a validation passed at the end of Group 3. The V2a checks will be repeated in Group 9 as part of final validation; the Group 9 results will be recorded separately.

## V3 – Migrations

V3 cannot be completed in one group. Each part is checked at the end of its group, and V3 passes only when all four parts have passed:

| Part | Database | What is checked |
|---|---|---|
| Group 4 | Development, without application tables | The migration file is generated, reviewed and approved |
| Group 5 | None, only fake servers | The protection of `subtrack_test` works |
| Group 6 | `subtrack_test` | The migration builds, removes and rebuilds the schema |
| Group 7 | Development | The approved migration is applied |

### Group 4 – Generate and review

Generate the migration only once. Do not repeat this block in Group 9, because the file then already exists.

```powershell
docker compose exec db psql -U subtrack -d subtrack -c "\dt"
cd backend
.\.venv\Scripts\python.exe -m alembic revision --autogenerate --rev-id 0001 -m "create schema"
cd ..
docker compose exec db psql -U subtrack -d subtrack -c "\dt"
```

- [ ] Before the command, `\dt` finds no tables.
- [ ] The command creates `backend/migrations/versions/0001_create_schema.py`, and no other migration exists.
- [ ] After the command, `\dt` shows only Alembic's own table `alembic_version`. None of the six application tables exists.
- [ ] The upgrade matches the requirements, including the expression index (R12), `ON DELETE SET NULL (category_id)` (R13) and every `CHECK` constraint.
- [ ] The downgrade removes everything in the correct order. In this group, this is checked by reading the file.
- [ ] The human developer has reviewed and approved the migration file.

**Result of the part for Group 4: passed on 2026-12-28**

| Part | Result |
|---|---|
| Before the generation | The connection led to the intended development database, which contained no tables. |
| Generation | `0001_create_schema.py` was generated once and is the only migration. |
| After the generation | The database contains only Alembic's empty table `alembic_version`. No revision is recorded, and none of the six application tables exists. |
| Generated draft | It differed from the approved code only in layout and in the order of the rules inside the tables. It was then replaced with the approved code. |
| Additional check without a database | The SQL generated from the migration and from the models is the same, apart from the order of the rules, which the check ignores. The downgrade contains the ten expected commands in the correct order. |
| Review of the final file | All 6 tables, 36 columns, 6 primary keys, 7 foreign keys, 6 unique constraints, 14 checks and 4 indexes match the requirements. No differences or blockers were found. |
| Approval | The human developer approved the final migration file. |

The migration has not been applied to any database yet. Group 6 tests it in `subtrack_test`. Applying it to the development database remains a separate approval checkpoint in Group 7.

### Group 5 – Prepare the test database

**Prerequisite:** Part A of "Test database" in V6 must have passed with the development database stopped before these checks begin.

These tests use fake servers and need no PostgreSQL:

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v tests/test_connection_checks.py
cd ..
```

- [ ] All tests of the protection pass before any database test uses `subtrack_test`.

**Result of the part for Group 5: passed on 2026-12-28**

All 66 tests in `test_connection_checks.py` passed, with no failures, errors, skipped tests or warnings. Part A of "Test database" in V6 had passed before. No database test has been run yet.

The setup of `subtrack_test` itself runs for the first time with the tests in Group 6.

### Group 6 – Test the migration in `subtrack_test`

**Requires PostgreSQL:** Yes. All tests in the Group 6 part of V3, in V4 and in V5 use only `subtrack_test`.

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v tests/database/test_isolation.py tests/database/test_migrations.py
cd ..
```

**How to read the results of V3, V4 and V5**

| pytest shows | Meaning |
|---|---|
| `PASSED` | The behavior was confirmed. |
| `FAILED` | The database, the models or the test does not behave as described. Find the cause before continuing. |
| `ERROR` | The test could not start. For example, PostgreSQL is not running, a safety check refused the connection, or a table was not empty. |
| `SKIPPED` | Not allowed. Every test must run. |

**Isolation – `tests/database/test_isolation.py`**

| Test | What it verifies | Successful | Unsuccessful |
|---|---|---|---|
| I1 | The automatic check before each test works | It accepts empty tables and names a table that contains a row | It overlooks the row |
| I2 | A test leaves nothing behind | A row saved with `commit` in a session is gone after the rollback | The row still exists |

**Migrations and schema – `tests/database/test_migrations.py`**

These tests insert or modify no rows in the six application tables. Alembic may modify its own table `alembic_version`, and the rollback at the end of each test undoes this too.

| Test | What it verifies | Successful | Unsuccessful |
|---|---|---|---|
| M1 | The downgrade removes the schema | None of the six tables exists afterwards | At least one table remains, or the downgrade stops with an error |
| M2 | The migration can be applied again | The rebuilt schema is the same as before the downgrade | The upgrade fails, or something differs |
| M3 | The database matches the requirements | Columns, types, required columns, defaults, constraints and indexes match `expected_schema.py` | Something is missing, different or additional in one of the six tables |
| M4 | Alembic's comparison of the models and the database | No differences | Alembic lists a difference |
| M5a | The migration and the models create the same schema | PostgreSQL describes both identically, including the conditions of `CHECK` constraints | A description differs, a table remains after the downgrade, or a description is incomplete |
| M5b | The comparison in M5a detects a changed `CHECK` condition | It reports exactly the changed constraint, and the schema is the same as before after the rollback to the savepoint | It overlooks the change, reports something else, or the original schema is not restored |

M5a and M5b each use one checked connection and one transaction, which is rolled back at the end:

- **M5a** reads PostgreSQL's description of the schema built by the migration. It then removes the schema, builds it again from the models in the same `public` schema, and compares the two descriptions.
- **M5b** creates a savepoint, drops one `CHECK` constraint and creates it again with the same name but a different condition. After the comparison has reported the change, the test rolls back to the savepoint and confirms that the original constraint and schema are restored.

- [ ] I1, I2, M1 to M4, M5a and M5b pass, and none are skipped.
- [ ] The human developer has compared `expected_schema.py` with the requirements and confirmed that it was not generated.
- [ ] If the migration needed a correction, work stopped, and the corrected file was approved separately before the tests were repeated.

**Result of the part for Group 6: passed on 2026-12-28**

All 10 tests passed, with no failures, errors, skipped tests or warnings. They ran in two parts, because M1, M2 and M5a run a downgrade in `subtrack_test` and were approved separately:

| Part | Result |
|---|---|
| Before the tests | The readiness check and the login check from V6 ended with the exit code `0`. The development database contained only Alembic's empty table `alembic_version`. |
| I1 (3 tests), I2, M3, M4 and M5b | 7 passed. The setup created `subtrack_test` and applied the migration there. This was the first time that PostgreSQL executed it. |
| M1, M2 and M5a | 3 passed. Before this run, the code was read to confirm that every downgrade and upgrade in these tests is rolled back. |
| Comparison of `expected_schema.py` | Claude wrote the file by hand from the requirements and the approved list of names. The human developer compared it with the requirements and confirmed that it matches. |
| Correction of the migration | None was necessary. |
| After the tests | `subtrack_test` contained the six empty tables and the recorded revision `0001`. The development database was not changed. |

The migration has been applied only to `subtrack_test`. Applying it to the development database remains a separate approval checkpoint in Group 7.

### Group 7 – Apply to the development database

Continue only when all tests from Group 6 and the automated tests in V6 and V7 pass, and "Refusing a wrong target" in V6 has passed after the last change to the files listed in step 1.

**Step 1 – Preliminary checks.** These commands change nothing:

```powershell
git status --short -- backend/app backend/migrations backend/alembic.ini backend/tests
git log --oneline -- backend/migrations/versions/0001_create_schema.py
Get-ChildItem Env: | Where-Object { $_.Name -like 'POSTGRES_*' -or $_.Name -like 'PG*' } | Select-Object -ExpandProperty Name
cd backend
.\.venv\Scripts\python.exe -m alembic heads
.\.venv\Scripts\python.exe -c "from app.config import Settings; s = Settings(); print(s.postgres_db == 'subtrack' and s.postgres_host in ('127.0.0.1', 'localhost'))"
cd ..
# Runs one reading query. A failed query never looks like an empty result.
function Read-Database($query) {
    $global:LASTEXITCODE = 'not run'
    $result = docker compose exec -T db psql -X -v ON_ERROR_STOP=1 -U subtrack -d subtrack -At -c $query
    if ($LASTEXITCODE -ne 0) { return 'query failed' }
    if (-not $result) { return '(none)' }
    $result -join ', '
}
$tableNames = Read-Database "SELECT tablename FROM pg_tables WHERE schemaname = 'public' ORDER BY 1;"
$applicationTables = Read-Database "SELECT count(*) FROM pg_tables WHERE schemaname = 'public' AND tablename IN ('users', 'categories', 'subscriptions', 'reminder_rules', 'subscription_reminder_rules', 'reminder_notifications');"
$versionTable = Read-Database "SELECT to_regclass('public.alembic_version') IS NOT NULL;"
"Tables: $tableNames"
"Existing application tables: $applicationTables"
if ($versionTable -eq 't') {
    $versionRows = Read-Database "SELECT count(*) FROM public.alembic_version;"
    "alembic_version exists. Number of rows: $versionRows"
} elseif ($versionTable -eq 'f') {
    "alembic_version does not exist."
} else {
    "The check of alembic_version failed. Stop."
}
```

`to_regclass` returns `NULL` instead of an error if a table does not exist. The rows of `alembic_version` are therefore counted only if the table exists.

- [ ] `git status` shows nothing, so all these files are committed. `git log` shows the commit with the migration file that the human developer approved and that the tests used.
- [ ] The tests in V6 and V7 passed after the last change to these files.
- [ ] No name of a `POSTGRES_*` or `PG*` variable appears. The command shows only names, never values. If a name appears, stop and clarify it.
- [ ] `alembic heads` shows only `0001 (head)`.
- [ ] The comparison of the settings prints `True`. It does not show the settings.
- [ ] `Existing application tables` shows `0`, so none of the six tables exists.
- [ ] Either `alembic_version` does not exist, or it exists and contains `0` rows. Both are correct. Alembic normally creates this table when it applies the first migration, but generating the migration in Group 4 may already have created it. If it contains a row, stop, because a migration is already recorded.
- [ ] `Tables` shows only `alembic_version`, or `(none)` if this table does not exist either.
- [ ] `query failed` appears nowhere. If it appears, stop.

These checks can find mistakes early, but they do not prove which database will be used. The command in step 3 proves this itself.

**Step 2 – Checkpoint 1.** Stop here:

- [ ] The human developer has explicitly approved applying the migration to the development database. This approval does not include the seed data.
- [ ] After this approval, the complete login check from V6 ("Confirm that the database is running again", step 3) ended with exit code `0`. Step 3 is run in the same terminal, because it uses `$loginCheck` from this check. If a new terminal is opened, repeat the login check there first. If Claude runs the commands, the login check and step 3 are run in one call.
- [ ] Step 3 runs a new login check itself, directly before the migration command. The result of an earlier login check never allows the migration.

**Step 3 – Apply the migration:**

```powershell
$newLoginCode = 'not run'
$migrationExitCode = 'not run'
$global:LASTEXITCODE = 'not run'
$identity = docker compose exec -T db psql -X -v ON_ERROR_STOP=1 -U subtrack -d subtrack -At -c 'SELECT current_database()::text, system_identifier::text, (extract(epoch FROM pg_postmaster_start_time()) * 1000000)::bigint::text FROM pg_control_system()'
$identityExitCode = $LASTEXITCODE
$identity = "$identity".Trim()
Push-Location backend
try {
    if ($identityExitCode -eq 0 -and $identity -and $loginCheck) {
        $global:LASTEXITCODE = 'not run'
        .\.venv\Scripts\python.exe -c $loginCheck $identity
        $newLoginCode = $LASTEXITCODE
    }
    if ($newLoginCode -eq 0) {
        $global:LASTEXITCODE = 'not run'
        .\.venv\Scripts\python.exe -m app.migrate_development
        $migrationExitCode = $LASTEXITCODE
    }
} finally {
    Pop-Location
}
"Exit code of the new login check: $newLoginCode"
"Exit code of the migration: $migrationExitCode"
if ($migrationExitCode -eq 'not run') { "Stop. The migration command was not run." }
```

The command refuses to connect if any `PG*` variable is set, including `PGHOSTADDR`, and always connects to `127.0.0.1`. It then checks the database name reported by PostgreSQL and the actual address (`hostaddr`). It then runs the upgrade and Alembic's `check` through this same connection, in one transaction. V6 tests this behavior.

- [ ] Both exit codes are `0`, and the command reports that all checks passed, that the upgrade succeeded and that `check` found no new operations.
- [ ] If one of the exit codes is not `0`, work stopped. No downgrade was run on the development database.
- [ ] If the command reported that the changes were saved but that it did not finish normally, it was not run again. Step 4 was used to read the state, and the human developer decides how to continue.
- [ ] If the command reported an uncertain result, it was not run again. Step 4 was used only to read the state. If none of the six tables exists and no revision is recorded, nothing was saved. If all six tables and the revision `0001` exist, everything was saved. Any other state is unexpected. In every case, the human developer decides how to continue.

**Step 4 – Verify the result.** These commands only read:

```powershell
# The same function as in step 1, in case a new terminal was opened.
function Read-Database($query) {
    $global:LASTEXITCODE = 'not run'
    $result = docker compose exec -T db psql -X -v ON_ERROR_STOP=1 -U subtrack -d subtrack -At -c $query
    if ($LASTEXITCODE -ne 0) { return 'query failed' }
    if (-not $result) { return '(none)' }
    $result -join ', '
}
$revision = Read-Database "SELECT version_num FROM alembic_version;"
$tableNames = Read-Database "SELECT tablename FROM pg_tables WHERE schemaname = 'public' ORDER BY 1;"
$rowCount = Read-Database "SELECT (SELECT count(*) FROM users) + (SELECT count(*) FROM categories) + (SELECT count(*) FROM subscriptions) + (SELECT count(*) FROM reminder_rules) + (SELECT count(*) FROM subscription_reminder_rules) + (SELECT count(*) FROM reminder_notifications);"
foreach ($table in 'users', 'categories', 'subscriptions', 'reminder_rules', 'subscription_reminder_rules', 'reminder_notifications') {
    $global:LASTEXITCODE = 'not run'
    docker compose exec -T db psql -X -v ON_ERROR_STOP=1 -U subtrack -d subtrack -c "\d $table"
    "Exit code for ${table}: $LASTEXITCODE"
}
"Applied revision: $revision"
"Tables: $tableNames"
"Rows in all six tables: $rowCount"
```

- [ ] `Applied revision` shows exactly `0001`.
- [ ] `Tables` shows the six tables and Alembic's own table `alembic_version`. Before step 3, the same database had none of the six tables, so the command changed the intended database.
- [ ] `Rows in all six tables` shows `0`, so they are still empty.
- [ ] Every exit code is `0`, and `query failed` appears nowhere. The only exception is reading the state after an uncertain result: if nothing was saved, the six tables do not exist, so their descriptions and the number of rows cannot be read.
- [ ] The columns, types, required columns and default values of all six tables match R1 to R6. Every `id` shows `generated always as identity`.
- [ ] Each table also shows the following:

| Table | Keys and unique rules | `CHECK` rules | Other indexes |
|---|---|---|---|
| `users` | Primary key, unique `email` | Lowercase email, email format, password hash not blank | None |
| `categories` | Primary key, foreign key to `users` with `ON DELETE CASCADE`, unique `user_id, id` | Name not blank | Unique index on `user_id, lower(name::text)`. PostgreSQL adds `::text` itself |
| `subscriptions` | Primary key, foreign key to `users` with `ON DELETE CASCADE`, composite foreign key to `categories` with `ON DELETE SET NULL (category_id)`, unique `user_id, id` | Service name not blank, price, currency, billing cycle, status, renewal date when active | `user_id, next_renewal_date` and `user_id, category_id` |
| `reminder_rules` | Primary key, foreign key to `users` with `ON DELETE CASCADE`, unique `user_id, id`, unique `user_id, days_before` | Days before renewal | None |
| `subscription_reminder_rules` | Primary key `subscription_id, reminder_rule_id`, two composite foreign keys with `ON DELETE CASCADE` | None | `user_id, reminder_rule_id` |
| `reminder_notifications` | Primary key, foreign key to `subscriptions` with `ON DELETE CASCADE`, unique `subscription_id, renewal_date, days_before` | Days before renewal, status, sending time only when sent | None |

In Group 9, the migration is already applied and the tables contain data. Do not repeat step 3 then. Repeat only step 4, and expect the number of existing rows instead of `0`.

**Result of the part for Group 7: passed on 2026-12-28**

| Part | Result |
|---|---|
| Before the migration | All tests in V6 and V7 and "Refusing a wrong target" had passed. The human developer committed the files and ran both Git checks, which gave the expected results. |
| Preliminary checks | `alembic heads` showed only `0001 (head)`, and the comparison of the settings printed `True`. No `POSTGRES_*` or `PG*` variable was defined. The development database contained only `alembic_version` with `0` rows. |
| Checkpoint 1 | The human developer approved applying the migration. This approval did not include the seed data. |
| Login checks | Both ended with exit code `0`. The second one ran directly before the migration command. |
| Migration | The command ran exactly once and ended with exit code `0`. It reported that all checks of the target passed, that the upgrade succeeded and that Alembic's `check` found no new operations. |
| Database afterwards | The applied revision was `0001`. The database contained the six tables and `alembic_version`. All six tables were empty. |
| Structure | Claude compared the columns, types, required columns, default values, keys, `CHECK` rules and indexes of all six tables with R1 to R6 and the table above. Everything matched. |

No downgrade was run on the development database. All four parts of V3 have now passed.

## V4 – Tables and relationships

**Test file:** `tests/database/test_relationships.py`

**Requires PostgreSQL:** Yes, only `subtrack_test`. V3 explains how to read the results.

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v tests/database/test_relationships.py
cd ..
```

All results are read from PostgreSQL again after SQLAlchemy has saved, assigned or edited data. The tests never rely on Python objects that were already loaded, because these can contain old or unsaved values.

**Data and relationships**

| Test | What it verifies | Successful | Unsuccessful |
|---|---|---|---|
| A1 | Each kind of row can be saved and loaded | All values are the same after loading, including exact prices | A row is rejected, or a value changed |
| A2 | All five one-to-many relationships | They work from both sides, such as from a category to its subscriptions and back | An expected row is missing or an unexpected one appears |
| A3 | The many-to-many relationship | A subscription finds all its reminder rules, and a rule finds all its subscriptions | One direction returns the wrong rows |

**Ownership**

"Rejected" means that PostgreSQL reports the expected foreign key by name, and the test can continue afterwards.

| Test | What it verifies | Successful | Unsuccessful |
|---|---|---|---|
| O1 | Creating a subscription with another user's category | Rejected | Accepted, or rejected for another reason |
| O2 | Changing an existing subscription to another user's category | Rejected | Accepted, or rejected for another reason |
| O3 | Connecting a subscription to another user's reminder rule | Rejected with either user's ID in the connection | Accepted with one of the IDs, or rejected for another reason |
| O4 | Moving a category or reminder rule that is in use to another user | Both rejected | Accepted, or rejected for another reason |
| O5 | Moving a subscription to another user | Rejected while it has a category, and separately while it has a reminder rule | Accepted, or rejected for another reason |
| O6 | Assigning a category in Python (R16) | `user_id` and `category_id` are both unchanged in the database | One of them changed |

**Deletion**

Each deletion is tested through SQL and through the models. The results are read from PostgreSQL again.

| Test | What it verifies | Successful | Unsuccessful |
|---|---|---|---|
| D1 | Deleting a category | Its subscriptions remain, with the same `user_id` and an empty `category_id` | A subscription is missing, or its owner changed |
| D2 | Deleting a subscription | Its connections and notifications are gone. The category and reminder rules remain | Something remains that should be gone, or the reverse |
| D3 | Deleting a reminder rule | Only its connections are gone. The subscriptions and their notifications remain | A subscription or notification is missing, or a connection remains |
| D4 | Deleting a user | The user and all dependent records are gone: categories, subscriptions, reminder rules, connections in `subscription_reminder_rules` and notifications in `reminder_notifications`. The second user and all of their records in the other five tables remain unchanged | Any record of the deleted user remains in one of the six tables, or a record of the second user is missing or changed |

Each test creates these rows itself. Before the deletion, it queries PostgreSQL and confirms that all of them exist:

| Test | Row to delete and rows that depend on it | Unrelated rows that must survive unchanged |
|---|---|---|
| D1 | A category with two subscriptions | A second category of the same user with its own subscription |
| D2 | A subscription with a category, connections to two reminder rules and two notifications | A second subscription of the same user, with the same category, a connection to one of the same rules and its own notification |
| D3 | A reminder rule connected to two subscriptions, each with a notification | A second rule of the same user, connected to one of the same subscriptions |
| D4 | A user with at least one row in each of the other five tables, including a subscription with a category and a connected rule | A second user, also with at least one row in each of the other five tables |

In D1 to D3, a second user with at least one row in each of the other five tables must also survive unchanged. "Unchanged" means that all values are the same before and after the deletion. Rows in the second column that survive are compared in the same way: the subscriptions in D1, the category and the reminder rules in D2, and the subscriptions and notifications in D3. The only allowed difference is the empty `category_id` of the two subscriptions in D1.

**Time of the last change**

| Test | What it verifies | Successful | Unsuccessful |
|---|---|---|---|
| T1 | Editing a user and a subscription through SQLAlchemy, after saving both `created_at` and `updated_at` with known past values | `updated_at` is newer than its past value, and `created_at` still has exactly its past value | `updated_at` keeps its past value, or `created_at` changed |

- [ ] A1 to A3, O1 to O6, D1 to D4 and T1 pass, and none are skipped.
- [ ] Each deletion test confirms that all listed rows exist before the deletion, and that the surviving rows are unchanged afterwards.
- [ ] T1 uses known past values for both `created_at` and `updated_at`.
- [ ] No test verifies saved data only through Python objects that were already loaded.

**Result: passed on 2026-12-28**

All 27 tests in `test_relationships.py` passed, with no failures, errors, skipped tests or warnings: 7 for A1 to A3, 10 for O1 to O6, 8 for D1 to D4 and 2 for T1. Afterwards, the six tables in `subtrack_test` were empty, and the recorded revision was still `0001`. The data in the development database was not changed.

## V5 – Data rules

**Test file:** `tests/database/test_rules.py`

**Requires PostgreSQL:** Yes, only `subtrack_test`. V3 explains how to read the results.

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v tests/database/test_rules.py
cd ..
```

Each test uses plain SQL. An invalid value is tested either with an `UPDATE` that changes only the tested value of a valid saved row, or with an `INSERT` that differs from otherwise valid data only in the tested value. Every expected rejection runs inside a savepoint, so the test can continue afterwards.

| Test | What it verifies | Successful | Unsuccessful |
|---|---|---|---|
| C1 | Every `CHECK` rule in R17, with all values and combinations listed below | Valid values and limits, such as 0 and 60 days, are accepted. Invalid values, such as -1 and 61 days, are rejected by the expected constraint | A valid value is rejected, an invalid one is accepted, or a different rule rejects it |
| C2 | Prices (R18) | Zero is accepted. Negative prices and `NaN` are rejected by the price constraint, and infinity by a numeric overflow. While the column is temporarily `NUMERIC` without a size limit, the price constraint rejects infinity | An invalid price is accepted, zero is rejected, or the original column type is not restored |
| C3 | Required columns except `id`, which C9 tests | `NULL` is rejected, and also a missing value if the column has no default. The error names the column | A required column stays empty |
| C4 | Blank text | Every required text column rejects empty text. `users.password_hash`, `categories.name` and `subscriptions.service_name` also each reject only spaces, only tabs, only newlines and a mixture of them. The expected `CHECK` rule rejects the value. Text such as `Video Plus` is accepted | Blank text is accepted, or a valid name with a space is rejected |
| C5 | Optional columns | `category_id`, `next_renewal_date`, `notes` and `sent_at` accept `NULL` where the rules allow it | `NULL` is rejected |
| C6 | Default values | PostgreSQL fills in `reminders_enabled` (`true`), `status` (`active` or `pending`), `created_at` and `updated_at` (both the current time) | A value is missing or different |
| C7 | Every unique rule in R19 | Duplicates are rejected by the expected constraint or index | A duplicate is accepted |
| C8 | Values that may repeat | Two users can use the same category name and the same number of days. For one user, `Streaming` and `streaming` count as duplicates | The names are accepted for one user, or rejected for two users |
| C9 | Automatic IDs (D19) in the five tables with an `id` | PostgreSQL chooses the `id` when it is left out. A supplied number and an explicit `NULL` are both rejected with the error `428C9` ("generated always"). Changing an existing `id` is rejected with the same error, and the original `id` remains | PostgreSQL accepts a supplied or changed `id`, rejects it with a different error, or the original `id` is different afterwards |

**Values for C1**

Every value in this table is tested:

| Column | Accepted | Rejected |
|---|---|---|
| `subscriptions.billing_cycle` | `weekly`, `monthly`, `quarterly`, `yearly` | `daily`, `Monthly`, empty text |
| `subscriptions.status` | `active`, `paused`, `cancelled` | `expired`, `Active`, empty text |
| `reminder_notifications.status` | `pending`, `sent`, `failed` | `unknown`, `Sent`, empty text |
| `days_before` in `reminder_rules` and in `reminder_notifications` | `0`, `60` | `-1`, `61` |
| `subscriptions.currency` | `EUR`, `USD`, `BAM`, and `ABC`, because only the format is checked | `eur`, `EUr`, `EU`, `E1R`, `E R`, empty text |
| `users.email` | `ana@example.com`, `ana.b+test@mail.example.com` | See the next table |

When an invalid status is tested, `next_renewal_date` contains a date and `sent_at` is `NULL`, so that only the status rule is broken. A currency such as `EURO` is not used, because `VARCHAR(3)` rejects it before the `CHECK` rule.

| Rejected email | Reason | Rejected by |
|---|---|---|
| `Ana@example.com`, `ana@Example.com` | Capital letter | Lowercase rule |
| Empty text | No address | Format rule |
| `ana.example.com` | No `@` | Format rule |
| `ana@@example.com` | Two `@` | Format rule |
| `@example.com` | Nothing before the `@` | Format rule |
| `ana@example` | No dot after the `@` | Format rule |
| `ana@.com` | Nothing between the `@` and the dot | Format rule |
| `ana@example.` | Nothing after the last dot | Format rule |
| `ana b@example.com`, `ana@exam ple.com` | Contains a space | Format rule |

**Combinations for C1**

All six combinations of a subscription's `status` and `next_renewal_date`:

| `status` | With a date | With `NULL` |
|---|---|---|
| `active` | Accepted | Rejected |
| `paused` | Accepted | Accepted |
| `cancelled` | Accepted | Accepted |

All six combinations of a notification's `status` and `sent_at`:

| `status` | With a time | With `NULL` |
|---|---|---|
| `pending` | Rejected | Accepted |
| `sent` | Accepted | Rejected |
| `failed` | Rejected | Accepted |

The rejected combinations must be rejected by the rule for that combination, not by the rule for allowed statuses. To reach a combination, the test may set both columns in the same statement.

**Infinite price in C2**

The type `NUMERIC(10,2)` rejects infinity before the constraint is checked. To prove that the constraint also rejects it, the test does the following:

1. Set the lock timeout, save a valid subscription and confirm that the type of `price` is `numeric(10,2)`.
2. Inside a savepoint, try to change the price to `Infinity`. Confirm the numeric overflow and roll back to the savepoint.
3. Create an outer savepoint. Change the column with `ALTER TABLE subscriptions ALTER COLUMN price TYPE NUMERIC`, and confirm that its type is now `numeric` without a size limit.
4. Create an inner savepoint and try to change the price to `Infinity` again. Confirm that `ck_subscriptions_price_finite_non_negative` rejects it.
5. Roll back to the inner savepoint and confirm that the transaction is still usable by running another query.
6. Roll back to the outer savepoint. Confirm that the type is `numeric(10,2)` again, that the constraint still exists and that the saved price is unchanged.

**Automatic IDs in C9**

An explicit `NULL` for `id` is a special case. PostgreSQL rejects any supplied `id` before it checks whether a required value is missing, so the error differs from the one in C3.

For the `UPDATE` part of C9, the test does the following in each of the five tables:

1. Start with a valid existing row and remember its `id`.
2. Inside a savepoint, try to update its `id` to a different explicit value.
3. Confirm that PostgreSQL rejects the update with the error `428C9`.
4. Roll back to the savepoint and confirm that the transaction is still usable by running another query.
5. Read the row from PostgreSQL again and confirm that its original `id` is unchanged.

- [ ] C1 to C9 pass, and none are skipped.
- [ ] Every value and combination listed for C1 is tested, and every rule in R17 has at least one accepted and one rejected value.
- [ ] C2 tests all five price cases. "The named constraint" is `ck_subscriptions_price_finite_non_negative`:
  - [ ] Zero is accepted.
  - [ ] A negative price is rejected by the named constraint.
  - [ ] `NaN` is rejected by the named constraint.
  - [ ] Infinity is rejected by a numeric overflow while the column has its normal type `NUMERIC(10,2)`.
  - [ ] Infinity is rejected by the named constraint while the column is temporarily `NUMERIC` without a size limit.
- [ ] After the infinity test, the original type `numeric(10,2)` is restored.
- [ ] In each of the five tables with an `id` (`users`, `categories`, `subscriptions`, `reminder_rules` and `reminder_notifications`), an `UPDATE` that changes the `id` is rejected with the error `428C9`. After each rejection, the test queries PostgreSQL again and confirms that the original `id` is unchanged.
- [ ] Every rejection checks the name of the constraint, index or column. There are three exceptions, which are checked by their type of error: an infinite price in the normal column (numeric overflow), an `id` supplied in an `INSERT` (`428C9`) and an `id` changed by an `UPDATE` (`428C9`).

**Result: passed on 2026-12-28**

All 163 tests in `test_rules.py` passed, with no failures, errors, skipped tests or warnings:

| Test | C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 | C9 |
|---|---|---|---|---|---|---|---|---|---|
| Passed | 56 | 4 | 44 | 23 | 4 | 5 | 5 | 2 | 20 |

Read-only checks afterwards showed:

- **`subtrack_test`:** The recorded revision is `0001`, the type of `price` is `numeric(10,2)`, `ck_subscriptions_price_finite_non_negative` exists, and all six tables are empty.
- **Development database:** It contains only Alembic's own table `alembic_version`.

## V6 – Protection of the databases

Part A below runs all tests that need no PostgreSQL. This includes the tests of the seed command and the migration command as soon as they exist.

**Test database**

**Purpose:** Part A confirms with fake servers that the protection from Group 5 works before any test empties `subtrack_test`. Part B confirms with PostgreSQL that a failed rebuild is undone.

| Stage | Part A | Part B |
|---|---|---|
| End of Group 5, before any database test runs | Yes | No |
| Group 7, before checkpoint 1 | Yes | Yes |
| Group 9 | Yes | Yes |

**Order**

- **Group 5:** First, the human developer reviews the order of the steps in both tests of the port protection with Claude, as described in part A. Then part A must pass with the development database stopped. Only then is the part of V3 for Group 5 performed. The protection is therefore tested for the first time while the real database cannot be reached.
- **Group 6:** The tests of Group 6 may use and rebuild `subtrack_test` as soon as part A has passed in Group 5 and the database is confirmed to be running. They do not wait for the review of the rebuild function or for part B, and they do not include `test_rebuild.py`.
- **Group 7:** The review of the rebuild function and part B are additional safeguards. They are required before the remaining database tests of Group 7. Part B is the first run of `test_rebuild.py`. Step 5 of Group 7 follows this order:
  1. Part A passes.
  2. The human developer reviews the actual rebuild function, `env.py` and the migration code with Claude.
  3. Part B passes. It runs only `test_rebuild.py`.
  4. The remaining Group 7 tests pass: first `test_apply_migrations.py`, then `test_seed.py`.
  5. The complete test suite runs, as described in "Complete test suite before checkpoint 1". It includes all three database test files of Group 7 again.
  6. After a separate approval, both real commands refuse a wrong target, as described in "Refusing a wrong target".

  In Group 7, no test that uses or rebuilds `subtrack_test` may run before items 1 and 2 are complete.

**Prerequisites**

- Groups 2 to 5 have been implemented, each after its own approval. Part B also needs Group 6.
- Docker Desktop is running, and nobody needs the development database during this check.
- PowerShell is open in the root folder of the project.
- On macOS, the address `127.0.0.2` may need an extra setup step.

**Part A – Protection, without PostgreSQL**

**Prerequisite – review before the first run.** Before part A runs for the first time, the human developer must have reviewed with Claude the order of the steps in both tests of the port protection: `test_only_the_fake_server_port_can_be_reached` and `test_protection_stays_active_in_nested_session`. Neither test may run before this review.

**In Group 7,** the same review is required for `test_only_the_own_port_can_be_reached` in `test_seed_target.py` and `test_migrate_development.py`, before part A runs with these files for the first time.

This block runs all tests that need no database, including the 33 tests from Phase 1, because Group 5 changes files that they use. It runs them only if the database has really stopped. The data is kept:

```powershell
$testExitCode = 'not run'
$startExitCode = 'not run'
docker compose stop db
$stopExitCode = $LASTEXITCODE
$runningDatabase = docker compose ps --status running --quiet db
$listExitCode = $LASTEXITCODE
if ($stopExitCode -eq 0 -and $listExitCode -eq 0 -and -not $runningDatabase) {
    "The database has stopped."
    Push-Location backend
    try {
        .\.venv\Scripts\python.exe -m pytest -v --ignore=tests/database
        $testExitCode = $LASTEXITCODE
    } finally {
        Pop-Location
        docker compose up -d --wait
        $startExitCode = $LASTEXITCODE
    }
} else {
    "The database did not stop, or its state is unknown. No tests were run."
}
"Exit code of the tests: $testExitCode"
"Exit code of the start: $startExitCode"
```

If the tests fail, the block still tries to start the database. After `Ctrl+C`, a closed window or a crash, this is not guaranteed.

**Confirm that the database is running again**

Do this after **every** run: successful, failed, interrupted, or if the database did not stop. If the window was closed, first open a new terminal in the project folder.

**Step 1 – Return to the root folder.** This also works from `backend`:

```powershell
Set-Location "$(git rev-parse --show-toplevel)"
Test-Path docker-compose.yml
```

Continue only if this prints `True`. Otherwise, open the project folder manually and repeat this step.

**Step 2 – Start the database and check that it is ready.** If it is already running, the first command leaves it running:

```powershell
docker compose up -d --wait
"Exit code of the start: $LASTEXITCODE"
docker compose exec -T db pg_isready -h 127.0.0.1 -U subtrack -d subtrack
"Exit code of the readiness check: $LASTEXITCODE"
```

`pg_isready` proves only that the server accepts connections. It does not check the username, the password or the database name.

| Exit code | Meaning |
|---|---|
| `0` | The server accepts connections. |
| `1` | The server rejects connections, for example while it is starting. Docker can also return `1` for its own errors. |
| `2` | The server did not answer. |
| `3` | No attempt was made, for example because of an invalid option. |

Continue only if both exit codes are `0` and the output contains `accepting connections`.

**Step 3 – Log in and run a query.** This check first reads the identity of the server inside the container: the database name, the system identifier and the start time, as in step 3b of V2. It then connects from this computer with the settings of the backend and compares both. It changes nothing and displays no settings:

```powershell
$loginCheck = @'
import os
import sys
from sqlalchemy import text
from app.config import Settings
from app.database import create_database_engine

IDENTITY = (
    'SELECT current_database()::text, system_identifier::text, '
    '(extract(epoch FROM pg_postmaster_start_time()) * 1000000)::bigint::text '
    'FROM pg_control_system()'
)

def main(expected_identity):
    in_terminal = {name.upper() for name in os.environ}
    if in_terminal & {name.upper() for name in Settings.model_fields}:
        return 2, 'A setting is also defined in this terminal. Use a new terminal.'
    if any(name.startswith('PG') for name in in_terminal):
        return 2, 'A PG* variable is defined in this terminal. Remove it first.'
    try:
        settings = Settings()
    except Exception:
        return 2, 'The settings are missing or invalid.'
    names = (settings.postgres_user, settings.postgres_db)
    if settings.postgres_host not in ('127.0.0.1', 'localhost') or names != ('subtrack', 'subtrack'):
        return 2, 'POSTGRES_HOST, POSTGRES_USER or POSTGRES_DB is not the intended value.'
    try:
        local = settings.model_copy(update={'postgres_host': '127.0.0.1'})
        with create_database_engine(local).connect() as connection:
            answer = connection.execute(text('SELECT 1')).scalar_one()
            actual = tuple(connection.execute(text('SELECT current_user, current_database()')).one())
            identity = '|'.join(connection.exec_driver_sql(IDENTITY).one())
            driver = connection.connection.driver_connection
            is_local = driver.info.hostaddr in ('127.0.0.1', '::1')
            port_reported = driver.pgconn.port != b''
            same_port = port_reported and driver.info.port == settings.postgres_port
            used_password = driver.pgconn.used_password
    except Exception as error:
        return 3, 'The login or a query failed: ' + type(error).__name__
    if answer != 1 or actual != ('subtrack', 'subtrack'):
        return 4, 'The result, the user or the database is not the intended one.'
    if not is_local or not same_port or not used_password:
        return 4, 'The address or port is not the intended one, or no password was used.'
    if identity != expected_identity:
        return 5, 'The identity does not match the server in the container.'
    return 0, 'SELECT 1 succeeded, and the identity matches the server in the container.'

code, message = main(sys.argv[1])
print(message)
sys.exit(code)
'@
$loginExitCode = 'not run'
$identity = docker compose exec -T db psql -X -U subtrack -d subtrack -At -c 'SELECT current_database()::text, system_identifier::text, (extract(epoch FROM pg_postmaster_start_time()) * 1000000)::bigint::text FROM pg_control_system()'
$identityExitCode = $LASTEXITCODE
$identity = "$identity".Trim()
if ($identityExitCode -eq 0 -and $identity) {
    Push-Location backend
    try {
        .\.venv\Scripts\python.exe -c $loginCheck $identity
        $loginExitCode = $LASTEXITCODE
    } finally {
        Pop-Location
    }
} else {
    "The identity could not be read from the container. The login check was not run."
}
"Exit code of the login check: $loginExitCode"
```

| Exit code | Meaning |
|---|---|
| `0` | The user `subtrack` logged in to the database `subtrack` with the configured password, address and port. `SELECT 1` returned `1`, and the identity matches the server in the container. |
| `1` | Python could not run the check. |
| `2` | The settings are missing, invalid, not the intended ones or also defined in this terminal, or a `PG*` variable is defined. The backend's settings were not used to connect. |
| `3` | The login or a query failed, for example because of a wrong password. |
| `4` | A connection was opened, but its result, user, database, address, port or use of the password is not the intended one. |
| `5` | The identity is different, so another server answered, or the container was restarted between the two queries. Repeat this step once. If the result is the same, stop. |

**What the comparison means:** Psycopg's `connection.info.port` shows which port this connection used, but not which server answered. The identity gives more information:

- The system identifier alone is not sufficient, because physical copies and replicas of a database have the same one.
- The start time is also compared, because a copy or replica runs as its own server and practically always starts at a different time.
- A match is therefore very strong evidence, but not strict proof, that both queries reached the same running server.

The comparison applies only to this moment and to the development database. The tests do not make it, so the warning about forwarded ports below still applies.

The query inside the container is used only to read the identity. It does not prove that the password is correct, because the PostgreSQL image accepts local logins there without a password. This check also does not prove that the tables or the data are correct.

**Continue only if all three steps succeeded.** Otherwise, stop and report it without sharing the content of `.env`.

An interrupted run does not count as a result. Repeat the complete block after this confirmation. If the database did not stop, do not run the tests in another way, because they would not prove that they work without PostgreSQL.

**Result**

- [ ] The block shows `The database has stopped.` and the exit code `0` for the tests.
- [ ] All tests pass, including all 33 tests from Phase 1, and none are skipped.
- [ ] In Groups 7 and 9, the output lists tests from `test_connection_checks.py`, `test_seed_target.py` and `test_migrate_development.py`. Part A gives no error if one of these files is missing.
- [ ] Afterwards, the readiness check and the login check both ended with the exit code `0`.
- [ ] For every point below, Claude has named the test that proves it, and the human developer has reviewed this list.

**Connections**

- [ ] Correct connections are accepted: the administrative connection only for `postgres`, and the test connection only for `subtrack_test`.
- [ ] Every other database name reported by the server is refused, including `subtrack`.
- [ ] A configured host other than `127.0.0.1` or `localhost` is refused without connecting.
- [ ] If `PGHOSTADDR` would redirect the connection, it is refused without contacting the unintended server, although the configured host is approved. This applies to the administrative and the test connection.
- [ ] If the configured host is `localhost`, the connection uses `127.0.0.1` without looking up the name.
- [ ] Independently of this, the check of the actual address still refuses a connection that was really redirected.
- [ ] An empty, non-local, unsupported or unreadable `hostaddr` is refused.
- [ ] The tests stop without connecting if the development database is named `subtrack_test` or `postgres`.

**Commands and transactions**

- [ ] After every refusal, the server has received no `CREATE` or `DROP` command.
- [ ] `CREATE DATABASE` is sent only after all checks and outside a transaction. The administrative connection is closed afterwards.
- [ ] The test connection never uses autocommit. This is necessary for a rollback, but only part B proves that the rollback works.
- [ ] Alembic uses only the connection provided by the tests and does not load the settings.

**Protection against the real port**

- [ ] Before every test in this file, a fixture automatically starts a fake server and uses its port instead of 5432.
- [ ] `test_only_the_fake_server_port_can_be_reached` proves this for the engine from `database.py`, a plain SQLAlchemy engine, `psycopg.connect` and `psycopg.AsyncConnection.connect`, in this order:
  - [ ] The recorder has replaced `psycopg.pq.PGconn`, which `connect_start` actually uses.
  - [ ] With the port of the fake server, each of the four reaches the recorder exactly once, and the fake server receives no connection.
  - [ ] Only then are port 5432 and another port tried with all four, and a missing port with the other three, but not with the engine from `database.py`. All are blocked before a connection is opened, also after the settings have been restored, and the recorder receives no further call.
  - [ ] For the engine from `database.py`, `Settings` refuses a missing port before a connection is attempted.
- [ ] `test_protection_stays_active_in_nested_session` proves that the protection and the recorder stay active in a nested pytest session, both for an error in a test and for an error in its setup. The port of the fake server is tried before port 5432.
- [ ] The human developer has reviewed the order in both tests with Claude before they run for the first time.

**Error output**

These points apply to every kind of refusal, a refused login and an unreachable server. "The values" are usernames, passwords, hostnames, IP addresses, port numbers, rejected database names and other rejected values.

- [ ] **Message:** It clearly describes the problem and contains none of the values.
- [ ] **Earlier errors:** `__cause__` and `__context__` of the error are both `None`. Hiding an earlier error with `from None` is not sufficient.
- [ ] **Display:** The complete output of a real pytest session, including the short summary, contains none of the values. This is tested for an error in a test and for an error in its setup. The output contains the expected safe message for both, so that an unrelated error cannot pass.
- [ ] **Logging and other printed output:** Neither contains any of the values. `connection_checks.py` and `safe_test_database.py` have logged nothing. For these two modules, messages of every level are collected.
- [ ] **Failing tests:** `test_failed_check_shows_only_labels` proves that the helper finds the values in unprotected output, and that a failing test in this file shows none of them.

**If a test fails, stop.** Do not run any test in `tests/database` until the cause has been corrected and part A has passed.

**Result of part A at the end of Group 5: passed on 2026-12-28**

| Part | Result |
|---|---|
| Review before the first run | The human developer reviewed the order of the steps in both tests of the port protection with Claude and confirmed it. The review led to one approved correction: both tests now also fail if the protection no longer starts automatically. |
| Tests | With the development database stopped, 100 tests passed, with no failures, errors, skipped tests or warnings. They consist of 66 tests of the protection and 34 existing tests, including all 33 from Phase 1. |
| Database afterwards | It was started again. The readiness check and the login check both ended with the exit code `0`. The container and the volume were the same as before. |
| Deviation | In step 1 of the confirmation, `git rev-parse` was not run, because no Git operations were allowed. `Test-Path docker-compose.yml` confirmed the folder. |
| Tests and points above | Claude named the test that proves each point, and the human developer reviewed this list. |

At the end of Group 5, V6 was not complete. Part B and the checks of the seed command and the migration command followed in Group 7. Their results are at the end of V6. Part A is also repeated in Group 9.

**Part B – Failed rebuild, with PostgreSQL**

**Review before the first run.** Claude shows the rebuild function, `env.py` and the migration file. The human developer has reviewed the actual implementation and confirmed:

- [ ] Alembic uses the supplied connection and its open transaction, and does not start its own.
- [ ] No migration commits by itself, for example with `commit()`, the SQL command `COMMIT` or Alembic's `autocommit_block()`.
- [ ] The error is raised after the rebuild and before the only `commit`.
- [ ] The rollback is complete before the connection is closed.

If one of these files changes later, repeat the review.

Run the test only after this review, after part A has passed and after the database is confirmed to be running. In Group 7, the remaining tests, including `test_seed.py`, and the complete test suite follow only after part B has passed. The test uses only `subtrack_test`:

```powershell
$testExitCode = 'not run'
Push-Location backend
try {
    .\.venv\Scripts\python.exe -m pytest -v tests/database/test_rebuild.py
    $testExitCode = $LASTEXITCODE
} finally {
    Pop-Location
}
"Exit code of the tests: $testExitCode"
```

- [ ] `test_failed_rebuild_restores_the_database` passes and is not skipped, and the exit code is `0`.
- [ ] The number of the transaction was the same before and after `upgrade head`.
- [ ] Before the error, the test confirmed that the tables had been rebuilt with new OIDs.
- [ ] The function itself ended the transaction before the connection was closed, and PostgreSQL reports this transaction as `aborted`.
- [ ] Afterwards, a new connection found the original tables, indexes and sequences with the same OIDs, and the same content in `alembic_version`.

If this test fails or the review finds a problem, the rollback is not verified. Stop and do not continue to checkpoint 1.

**Limitations**

- The checks in parts A and B do not prove that the PostgreSQL server used by the tests is physically on this computer. A forwarded local port also appears as `127.0.0.1`, and the tests do not check the port itself. Do not run the database tests while the port in `POSTGRES_PORT` is forwarded to another server, because they could create or empty `subtrack_test` there.
- Do not use the pytest options `--full-trace` or `--log-level=DEBUG` for these tests. They can show connection details.
- The protection of the output covers only `test_connection_checks.py`. An unexpected error in the database tests can show a username, address or port.

The remaining points apply to the seed command and to the migration command. "The change" means adding the rows or applying the migration.

**Protection against the real port**

- [ ] Before every test of these commands, a fixture automatically starts a fake server and uses its port instead of 5432.
- [ ] An attempt to connect to a port that does not belong to the test fails before a connection is opened. `test_only_the_own_port_can_be_reached` proves this for each command. It replaces the real connection first, and tries port 5432 and another port only after the port of the fake server.

**Configuration**

- [ ] The approved database and host are accepted.
- [ ] A missing setting, a wrong database name and a wrong host are refused without connecting. The database name is checked first, then the host, and then the `PG*` variables. All of these checks are complete before a connection is created.
- [ ] Environment variables cannot change the approved target.

**Connection**

- [ ] Another database name reported by the server is refused.
- [ ] If `PGHOSTADDR` is set, even to a local address, the command refuses without contacting any server. The same applies to every other `PG*` variable, tested with `PGOPTIONS` and `PGSERVICE`.
- [ ] If the configured host is `localhost`, the connection uses `127.0.0.1` without looking up the name.
- [ ] Independently of this, the check of the actual address still refuses a connection that was really redirected.
- [ ] An empty, non-local, unsupported or unreadable `hostaddr` is refused.
- [ ] If the server cannot be reached, the command refuses, and a second fake server confirms that no other server was tried.
- [ ] No rows are added after any refusal, and a failure while adding rows undoes everything.
- [ ] A refused login ends with exit code `1` and a safe message without the username.

**Order and commit**

- [ ] The change starts only after all checks have passed, and it uses the same connection that was checked.
- [ ] `COMMIT` is sent exactly once, after the change is complete.
- [ ] After a refusal or a failure before the commit, the server has received no `COMMIT`.
- [ ] If the connection is lost after the server has received `COMMIT`, the command reports an uncertain result. It does not claim that everything was undone or saved, and it does not connect again.
- [ ] Success is reported only after the server has confirmed `COMMIT`. Alembic's own success message, which it prints before the commit, does not appear. A failed upgrade and a failed `check` are still reported, with the name of the step and the type of the error.
- [ ] Directly before the commit, both commands require an open transaction with the state `INTRANS`. Otherwise, no `COMMIT` is sent and success is not reported.
- [ ] If the command notices a failed transaction or a lost connection before the commit has started, the message says that everything was undone. If the transaction has ended unexpectedly or its state is not clear, the message says that the result is uncertain.
- [ ] After the commit has started and until it is confirmed, every failure is reported as uncertain, including `Ctrl+C`. Neither the state reported by Psycopg, such as `UNKNOWN`, nor a rollback without an error changes this. This also applies if the connection was lost earlier without being noticed.
- [ ] If an error occurs after the confirmed commit, the command ends with exit code `1` and says that the changes were saved. It never says that they were undone.
- [ ] After `Ctrl+C`, the message is correct before, during and after the commit.
- [ ] The migration command gives Alembic the checked connection, and Alembic does not load the settings.
- [ ] If Alembic's `check` finds a difference, the migration command undoes everything.

**Migration function in `subtrack_test`**

Run these tests only after part B has passed:

```powershell
$testExitCode = 'not run'
Push-Location backend
try {
    .\.venv\Scripts\python.exe -m pytest -v tests/database/test_apply_migrations.py
    $testExitCode = $LASTEXITCODE
} finally {
    Pop-Location
}
"Exit code of the tests: $testExitCode"
```

- [ ] The exit code is `0`, all tests pass and none are skipped.
- [ ] `apply_migrations` refuses a connection without an open transaction and one in autocommit mode, before Alembic is called. `test_migrate_development.py` proves this without PostgreSQL.
- [ ] The upgrade and Alembic's `check` succeed in one transaction, and its number does not change.
- [ ] If `check` finds an additional table after a successful upgrade, a rollback restores the original tables with the same OIDs and the same content in `alembic_version`.

**Output**

- [ ] Success ends with exit code `0`. Every refusal ends with `1` and the name of the failed check, and every other failure with `1`. The only exception is `Ctrl+C` while Python is still loading the command or is already ending it. This exception is a documented limitation and is not tested.
- [ ] For an unexpected error, only its type is shown. If it occurs during the upgrade or Alembic's `check`, the message also names this step. Neither the original message nor a traceback appears.
- [ ] The output contains no username, password, address or rejected value.
- [ ] Messages of Psycopg, SQLAlchemy, Alembic and Pydantic Settings, Python warnings and errors while objects are removed appear only as a note with the source, the severity and, if there is one, the type. Without the protection, the same test finds the hidden values.
- [ ] Existing handlers of the root logger, of the protected loggers and of the loggers below them receive no original message from these libraries. Other loggers keep working.
- [ ] The message of a logger below a protected logger reaches the collector and not its original handler, also if this logger originally has `propagate=False`.
- [ ] A warning or error that is only logged before the commit does not stop the command. After the confirmed commit, every such entry leads to exit code `1` and the message that the changes were saved but that the command did not finish normally.
- [ ] A library message never changes the result "undone" or "uncertain".
- [ ] If the collector itself fails, only a fixed note appears.
- [ ] The previous configuration of logging and warnings is restored after a success, an error, `Ctrl+C` and an only partly completed setup. This includes the original `propagate` value of every protected logger and of every logger below it.

**Complete test suite before checkpoint 1**

```powershell
$tableQuery = "SELECT tablename FROM pg_tables WHERE schemaname = 'public' ORDER BY 1;"
$suiteExitCode = 'not run'
$global:LASTEXITCODE = 'not run'
$tablesBefore = docker compose exec -T db psql -X -v ON_ERROR_STOP=1 -U subtrack -d subtrack -At -c $tableQuery
$beforeExitCode = $LASTEXITCODE
Push-Location backend
try {
    .\.venv\Scripts\python.exe -m pytest
    $suiteExitCode = $LASTEXITCODE
} finally {
    Pop-Location
}
$global:LASTEXITCODE = 'not run'
$tablesAfter = docker compose exec -T db psql -X -v ON_ERROR_STOP=1 -U subtrack -d subtrack -At -c $tableQuery
$afterExitCode = $LASTEXITCODE
$queriesSucceeded = ($beforeExitCode -eq 0) -and ($afterExitCode -eq 0)
$onlyVersionTable = (($tablesBefore -join ', ') -ceq 'alembic_version') -and (($tablesAfter -join ', ') -ceq 'alembic_version')
"Exit code of the tests: $suiteExitCode"
"Exit codes of the queries: $beforeExitCode, $afterExitCode"
"Tables before: $($tablesBefore -join ', ')"
"Tables after:  $($tablesAfter -join ', ')"
"All conditions met: $(($suiteExitCode -eq 0) -and $queriesSucceeded -and $onlyVersionTable)"
```

- [ ] The exit code of the tests is `0`, all tests pass and none are skipped.
- [ ] Both exit codes of the queries are `0`. If a query failed, the check has not passed. An empty result of a failed query does not prove anything about the database.
- [ ] Before and after the tests, the development database contains only `alembic_version`.
- [ ] `All conditions met` shows `True`.

**Refusing a wrong target**

This needs its own approval. In Group 7, it runs after the complete test suite and before checkpoint 1. It is repeated in Group 9.

It runs both real commands with a wrong database name. For additional safety, `POSTGRES_PORT` leads to a small listener on this computer that only counts connections. Even if the refusal did not work, the commands would reach this listener and not PostgreSQL, so neither `subtrack` nor `subtrack_test` could be changed.

**What this check proves:** The commands refuse every `PG*` variable, but not `POSTGRES_*` variables, because their settings may come from them. Setting `POSTGRES_DB` and `POSTGRES_PORT` is therefore not itself a reason for a refusal. The block stops at the beginning if a `POSTGRES_*` or `PG*` variable is already defined, so no `PG*` variable can cause the refusal either. The commands load the settings and then check the database name before anything else. The block compares the complete output with the message for a wrong database name, so a refusal for any other reason does not pass.

Before the commands run, a control connection is opened and closed. The listener must notice it. Both variables apply only to this terminal and are removed afterwards:

```powershell
$expectedMessage = 'Refused: POSTGRES_DB is not the approved database name. Nothing was changed.'
$seedExitCode = 'not run'
$migrationExitCode = 'not run'
$seedOutput = @()
$migrationOutput = @()
$controlNoticed = $false
$noConnection = $false
$definedNames = @(Get-ChildItem Env: | Where-Object { $_.Name -like 'POSTGRES_*' -or $_.Name -like 'PG*' })
if ($definedNames.Count -eq 0) {
    $previousPreference = $ErrorActionPreference
    $listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback, 0)
    Push-Location backend
    try {
        # With "Stop", PowerShell would end the block at the first line of error output.
        $ErrorActionPreference = 'Continue'
        $listener.Start()
        $listenerPort = $listener.LocalEndpoint.Port
        $client = [System.Net.Sockets.TcpClient]::new('127.0.0.1', $listenerPort)
        $client.Close()
        Start-Sleep -Milliseconds 200
        if ($listener.Pending()) {
            $listener.AcceptTcpClient().Close()
            $controlNoticed = -not $listener.Pending()
        }
        if ($controlNoticed) {
            $env:POSTGRES_DB = 'another_database'
            $env:POSTGRES_PORT = "$listenerPort"
            # 2>&1 adds the error output to the normal output. Every line becomes plain text.
            $global:LASTEXITCODE = 'not run'
            $seedOutput = @(.\.venv\Scripts\python.exe -m app.seed 2>&1 | ForEach-Object { "$_" })
            $seedExitCode = $LASTEXITCODE
            $global:LASTEXITCODE = 'not run'
            $migrationOutput = @(.\.venv\Scripts\python.exe -m app.migrate_development 2>&1 | ForEach-Object { "$_" })
            $migrationExitCode = $LASTEXITCODE
            Start-Sleep -Milliseconds 200
            $noConnection = -not $listener.Pending()
        }
    } finally {
        Remove-Item Env:POSTGRES_DB, Env:POSTGRES_PORT -ErrorAction SilentlyContinue
        $listener.Stop()
        Pop-Location
        $ErrorActionPreference = $previousPreference
    }
} else {
    "Stop. A POSTGRES_* or PG* variable is already defined in this terminal. Use a new terminal."
}
$bothRefused = ($seedExitCode -eq 1) -and ($migrationExitCode -eq 1)
# Exactly one line each. Any additional line, also an empty one, makes the check fail.
$seedIsExact = ($seedOutput.Count -eq 1) -and ($seedOutput[0] -ceq $expectedMessage)
$migrationIsExact = ($migrationOutput.Count -eq 1) -and ($migrationOutput[0] -ceq $expectedMessage)
$bothNameTheCheck = $seedIsExact -and $migrationIsExact
$valueIsHidden = (($seedOutput + $migrationOutput) -join ' ') -notmatch 'another_database'
"Seed command:"
$seedOutput
"Migration command:"
$migrationOutput
"Exit codes: $seedExitCode, $migrationExitCode"
"Control connection noticed: $controlNoticed"
"Both refused the database name: $bothNameTheCheck"
"No connection was opened: $noConnection"
"All conditions met: $($controlNoticed -and $noConnection -and $bothRefused -and $bothNameTheCheck -and $valueIsHidden)"
```

- [ ] The human developer approved this check before it ran.
- [ ] `Control connection noticed` shows `True`. Otherwise, the commands were not run and the check has not passed.
- [ ] Both exit codes are `1`.
- [ ] `Both refused the database name` shows `True`. The complete output of each command is exactly the message for a wrong database name, so no other check caused the refusal.
- [ ] `No connection was opened` shows `True`.
- [ ] The value `another_database` appears nowhere in the normal output or the error output. The block captures both.
- [ ] `All conditions met` shows `True`.

**Limitation:** The listener notices only connections to its own port. The automated tests in part A additionally block every other port and prove that this refusal happens without connecting.

**Result of V6 in Group 7: passed on 2026-12-28, after one correction of the test tools**

**Reviews before the first run**

| Review | Result |
|---|---|
| Order of the steps in both versions of `test_only_the_own_port_can_be_reached` | The human developer reviewed the order with Claude. The review found that the tests would not have noticed if the protection no longer started automatically, because the fixture `server` also started it. After approval, the protection became a separate automatic fixture in both files. |
| Rebuild function, `env.py` and migration file | Claude read the code, reported its findings for each point and found no problem. The human developer accepted this review. |

**History of part A**

| Run | Passed | Failed | Skipped |
|---|---|---|---|
| First run | 256 | 2 | 0 |
| Second run, after the correction | 258 | 0 | 0 |

- **Failure:** `test_connection_lost_without_being_noticed` failed once for the seed command and once for the migration command. Both commands had behaved correctly and reported an uncertain result. The test failed because the fake server had still received `COMMIT` after the simulated loss of the connection.
- **Cause:** `disconnect_clients()` in `fake_postgres.py` only called `shutdown`. On Windows, a thread that is already waiting for data can still receive it afterwards. A separate script with two local sockets confirmed this: the data still arrived in 100 of 100 attempts. When the socket was also closed, it arrived in none of 100 attempts.
- **Reaction:** Work stopped after the database had been started again and checked. No database test had run.
- **Correction:** With the approval of the human developer, `disconnect_clients()` now also closes each socket. At the human developer's request, closing is attempted even if `shutdown` fails. No test was weakened, and the application code was not changed.
- **Repetition:** All checks were run again from the beginning of part A.

**Final results**

| Check | Result |
|---|---|
| Part A | With the development database stopped, all 258 tests passed: 66 in `test_connection_checks.py`, 77 in `test_seed_target.py`, 81 in `test_migrate_development.py` and 34 others, including all 33 from Phase 1. |
| Database afterwards | It was started again. The readiness check and the login check both ended with exit code `0`. |
| Part B | `test_failed_rebuild_restores_the_database` passed. |
| Migration function in `subtrack_test` | Both tests in `test_apply_migrations.py` passed. |
| Complete test suite | 490 passed, 0 failed, 0 skipped. Before and after the tests, the development database contained only `alembic_version`. |
| Refusing a wrong target | Both commands ended with exit code `1` and exactly the expected message. The control connection was noticed, and the commands opened no connection. `All conditions met` showed `True`. |
| Tests and points above | Before checkpoint 1, Claude provided a list of tests corresponding to each group of points. The list was included in the report at Pause 1. |

**Deviations**

- The rebuild function, `env.py` and the migration file were reviewed before part A instead of after it. They did not change afterwards.
- The list of tests and points was provided before checkpoint 1 instead of directly after part A.
- In step 1 of the confirmation that the database is running, Claude did not run `git rev-parse`, because the human developer handles all Git operations. `Test-Path docker-compose.yml` confirmed the folder.

## V7 – Seed data

### Automated tests

```powershell
$testExitCode = 'not run'
Push-Location backend
try {
    .\.venv\Scripts\python.exe -m pytest -v tests/database/test_seed.py
    $testExitCode = $LASTEXITCODE
} finally {
    Pop-Location
}
"Exit code of the tests: $testExitCode"
```

- [ ] The exit code is `0`, all tests pass and none are skipped.

All these tests use only `subtrack_test`. The expected data and the special cases are listed in Group 7 of `plan.md`.

**Data**

- [ ] The data contains every example listed in R30.
- [ ] In empty tables, the function adds exactly the listed rows and values: 2 users, 4 categories, 6 subscriptions, 3 reminder rules, 5 connections and 4 notifications.
- [ ] The notification with the status `sent` has the listed `sent_at`. For `pending` and `failed`, `sent_at` is `NULL`.
- [ ] Both emails use `example.com`, and both `password_hash` values contain only the marker.

**Repeating**

- [ ] Repeating the function on the same day and on a later day leaves every value in all six tables identical, including changed sample rows and rows that the test added itself.
- [ ] While repeating, the function sends no `UPDATE` and no `DELETE`.
- [ ] A missing row is added again.
- [ ] Every special case listed in the plan behaves as described.

**User-created subscriptions**

- [ ] A user-created subscription with the same owner and service name, and a lower `id` than the sample, stays unchanged. It receives no sample connection or notification.
- [ ] If two subscriptions contain the same marker, or a sample email belongs to an account whose `password_hash` is not exactly the marker, the function stops with an error. After the rollback, all six tables contain exactly their original values.

**Recognizing notifications**

- [ ] A notification of a sample subscription with the same days before, but a different renewal date, is not treated as the sample. It stays unchanged, and a missing sample notification is still added.
- [ ] After the `next_renewal_date` of a sample subscription has been changed, repeating the function adds no notification and changes no row.
- [ ] A deleted sample notification is added again with its original renewal date.
- [ ] An existing notification with the same subscription, renewal date and days before is treated as the sample, even if the seed command did not create it. It stays unchanged, and no second one is added.

**Dates in UTC**

- [ ] The function calculates "today" and the day of `created_at` with `AT TIME ZONE 'UTC'`, and `sent_at` as midnight UTC on the day of the reminder. It never relies on the time zone of the session.
- [ ] The function is called once with each of the session time zones `UTC`, `Pacific/Kiritimati` and `Etc/GMT+12`:
  - [ ] Every run starts with six empty tables and creates its own savepoint before calling the function.
  - [ ] The resulting rows and values are recorded and verified before the test rolls back to this savepoint.
  - [ ] After the rollback, all six tables are empty again before the next run starts.
  - [ ] After the third run, the three recorded results are compared. All rows and values are identical, except for the `id` values. Rows that refer to an `id` are compared by what they refer to.
- [ ] The function is also tested with an existing sample subscription `Example Video`, created on 2026-03-01 at 00:30 UTC or at 23:30 UTC. All six combinations of the three time zones and the two creation times are tested. For every combination:
  - [ ] The run starts with six empty tables and creates its own savepoint before the existing rows are saved and the function is called.
  - [ ] Before the call, the test saves the sample user Ana with exactly the marker as `password_hash`, her category `Streaming` and her subscription `Example Video`. Except for three date fields, the subscription has exactly the values from the sample data, including the marker `[seed:ana-video]` in `notes`.
  - [ ] The three date fields are set intentionally for this test and are not calculated from the current date: `created_at` and `updated_at` are the fixed creation time, and `next_renewal_date` is 2026-03-08.
  - [ ] The function recognizes this subscription. Exactly one subscription of Ana contains the marker, it still has the same `id`, and the numbers of rows in all six tables match the sample data.
  - [ ] All values of the existing user, category and subscription are unchanged, including `created_at`.
  - [ ] Both notifications for `Example Video` have the renewal date 2026-03-08. For the one with the status `sent`, `sent_at` is exactly 2026-03-01 00:00 UTC. For the one with the status `pending`, `sent_at` is `NULL`.
  - [ ] Before the second call, the session is explicitly set to a different one of the three time zones. After this call, all rows are read again and are identical to those recorded after the first call, so nothing was added or changed.
  - [ ] The results are recorded and verified before the test rolls back to this savepoint. Between combinations, rows are compared by what they refer to, such as the marker of the subscription, and not by `id`. An `id` is compared only with the one remembered in the same combination.
  - [ ] After the rollback, all six tables are empty again before the next combination starts.

**Failure and rollback in PostgreSQL**

- [ ] The invalid notification with 61 days is supplied only as input, in a changed copy of the sample data. It is never inserted beforehand, and the constant in `seed.py` stays unchanged.
- [ ] With existing rows in all six tables, PostgreSQL rejects this last notification with the `CHECK` constraint for `days_before`.
- [ ] Before the rejection, PostgreSQL had successfully inserted 2 users, 4 categories, 3 reminder rules, 6 subscriptions, 5 connections and the first 3 notifications.
- [ ] After returning to the savepoint, all six tables contain exactly their original rows and values.
- [ ] After the same failure in empty tables and a rollback of the whole transaction, all six tables are empty.

### Running the command twice

These steps add data to the development database.

- [ ] **Checkpoint 2:** V3 has passed for Group 7, and the human developer has explicitly approved running the seed command on the development database. The approval of the migration does not include this.
- [ ] `git status --short -- backend/app backend/migrations backend/alembic.ini backend/tests` shows nothing, and the tests in V6 and V7 passed after the last change to these files.
- [ ] After this approval, steps 1 to 4 are run in the same terminal, with no other command in between. Steps 2 and 3 each run a new login check directly before the seed command, and run this command only if the exit code is `0`. The result of an earlier login check never counts. If a new terminal is opened, start again with step 1. If Claude runs the commands, steps 1 to 4 are run in one call.

Run steps 1 to 4 in the same terminal, because later steps use the variables from earlier ones.

**Step 1.** Store the query for all six tables, and run it once before the seed command. For each table, it shows the number of rows and a fingerprint, which is a short value calculated from all contents. If any value in the table changes, the fingerprint changes too. The step also defines the login check for steps 2 and 3. Its Python code is the same as in V6. If one of them is changed, change the other one too. The result is accepted only if it has exactly one correctly formatted line for each of the six tables:

```powershell
# $true in Group 7. Use $false only when this check is repeated in Group 9.
$firstTime = $true

$tables = 'users', 'categories', 'subscriptions', 'reminder_rules', 'subscription_reminder_rules', 'reminder_notifications'
$expectedCounts = 'users|2', 'categories|4', 'subscriptions|6', 'reminder_rules|3', 'subscription_reminder_rules|5', 'reminder_notifications|4'
$parts = foreach ($table in $tables) {
    "SELECT '$table', count(*), coalesce(md5(string_agg(t::text, '|' ORDER BY t::text)), '-') FROM $table t"
}
$countQuery = ($parts -join ' UNION ALL ') + ' ORDER BY 1;'

# The same Python code as in step 3 of "Confirm that the database is running again" in V6.
$loginCheck = @'
import os
import sys
from sqlalchemy import text
from app.config import Settings
from app.database import create_database_engine

IDENTITY = (
    'SELECT current_database()::text, system_identifier::text, '
    '(extract(epoch FROM pg_postmaster_start_time()) * 1000000)::bigint::text '
    'FROM pg_control_system()'
)

def main(expected_identity):
    in_terminal = {name.upper() for name in os.environ}
    if in_terminal & {name.upper() for name in Settings.model_fields}:
        return 2, 'A setting is also defined in this terminal. Use a new terminal.'
    if any(name.startswith('PG') for name in in_terminal):
        return 2, 'A PG* variable is defined in this terminal. Remove it first.'
    try:
        settings = Settings()
    except Exception:
        return 2, 'The settings are missing or invalid.'
    names = (settings.postgres_user, settings.postgres_db)
    if settings.postgres_host not in ('127.0.0.1', 'localhost') or names != ('subtrack', 'subtrack'):
        return 2, 'POSTGRES_HOST, POSTGRES_USER or POSTGRES_DB is not the intended value.'
    try:
        local = settings.model_copy(update={'postgres_host': '127.0.0.1'})
        with create_database_engine(local).connect() as connection:
            answer = connection.execute(text('SELECT 1')).scalar_one()
            actual = tuple(connection.execute(text('SELECT current_user, current_database()')).one())
            identity = '|'.join(connection.exec_driver_sql(IDENTITY).one())
            driver = connection.connection.driver_connection
            is_local = driver.info.hostaddr in ('127.0.0.1', '::1')
            port_reported = driver.pgconn.port != b''
            same_port = port_reported and driver.info.port == settings.postgres_port
            used_password = driver.pgconn.used_password
    except Exception as error:
        return 3, 'The login or a query failed: ' + type(error).__name__
    if answer != 1 or actual != ('subtrack', 'subtrack'):
        return 4, 'The result, the user or the database is not the intended one.'
    if not is_local or not same_port or not used_password:
        return 4, 'The address or port is not the intended one, or no password was used.'
    if identity != expected_identity:
        return 5, 'The identity does not match the server in the container.'
    return 0, 'SELECT 1 succeeded, and the identity matches the server in the container.'

code, message = main(sys.argv[1])
print(message)
sys.exit(code)
'@

# Runs a new login check and returns its exit code, or 'not run'.
function Invoke-LoginCheck {
    $global:LASTEXITCODE = 'not run'
    $identity = docker compose exec -T db psql -X -U subtrack -d subtrack -At -c 'SELECT current_database()::text, system_identifier::text, (extract(epoch FROM pg_postmaster_start_time()) * 1000000)::bigint::text FROM pg_control_system()'
    $identityExitCode = $LASTEXITCODE
    $identity = "$identity".Trim()
    if ($identityExitCode -ne 0 -or -not $identity) {
        Write-Host "The identity could not be read from the container. The login check was not run."
        return 'not run'
    }
    $global:LASTEXITCODE = 'not run'
    Push-Location backend
    try {
        $message = .\.venv\Scripts\python.exe -c $loginCheck $identity
    } finally {
        Pop-Location
    }
    Write-Host "Login check: $message"
    $LASTEXITCODE
}

# Returns the six lines, or nothing if the query failed or the result is malformed.
function Read-TableCounts {
    $global:LASTEXITCODE = 'not run'
    $lines = @(docker compose exec -T db psql -X -v ON_ERROR_STOP=1 -U subtrack -d subtrack -At -c $countQuery)
    if ($LASTEXITCODE -ne 0) {
        Write-Host "The query failed."
        return
    }
    # Exactly three fields: a name, a whole number, and "-" or 32 hexadecimal characters.
    $pattern = '\A[a-z_]+\|(0|[1-9][0-9]*)\|(-|[0-9a-f]{32})\z'
    $malformed = @($lines | Where-Object { $_ -cnotmatch $pattern })
    if ($lines.Count -ne 6 -or $malformed.Count -ne 0) {
        Write-Host "The result is malformed."
        return
    }
    # Six lines with the same sorted names as the six tables contain each name exactly once.
    $actualNames = $lines | ForEach-Object { ($_ -split '\|')[0] } | Sort-Object
    if (($actualNames -join ';') -cne (($tables | Sort-Object) -join ';')) {
        Write-Host "The result does not contain exactly the six expected tables."
        return
    }
    $lines
}

# Keeps only the table names and the numbers of rows, without the fingerprints.
function Get-CountsText($lines) {
    ($lines | ForEach-Object { ($_ -split '\|')[0..1] -join '|' } | Sort-Object) -join ';'
}

$firstLoginCode = 'not run'
$secondLoginCode = 'not run'
$firstExitCode = 'not run'
$secondExitCode = 'not run'
$firstCounts = @()
$secondCounts = @()
$countsAreExpected = $false
$mayRepeat = $false

$initialCounts = @(Read-TableCounts)
$filledTables = @($initialCounts | Where-Object { ($_ -split '\|')[1] -cne '0' })
$mayStart = ($initialCounts.Count -eq 6) -and ((-not $firstTime) -or ($filledTables.Count -eq 0))
"Before the first run:"
$initialCounts
"May start: $mayStart"
```

V8 also uses `$countQuery` from this step. If step 1 is run only for V8, the value of `May start` has no meaning.

**Step 2.** If step 1 allows it, run a new login check and, directly afterwards, the command for the first time. Then save its exit code, count the rows and decide whether the second run is allowed. PowerShell replaces `$LASTEXITCODE` whenever another program runs, so it is saved immediately. It is set to `not run` beforehand, so that an old value is never mistaken for a success:

```powershell
if ($mayStart) {
    $firstLoginCode = Invoke-LoginCheck
    if ($firstLoginCode -eq 0) {
        cd backend
        $global:LASTEXITCODE = 'not run'
        .\.venv\Scripts\python.exe -m app.seed
        $firstExitCode = $LASTEXITCODE
        cd ..
        $firstCounts = @(Read-TableCounts)
        $countsAreExpected = (Get-CountsText $firstCounts) -ceq (Get-CountsText $expectedCounts)
        $mayRepeat = ($firstExitCode -eq 0) -and ($firstCounts.Count -eq 6) -and ((-not $firstTime) -or $countsAreExpected)
    }
}
if ($firstExitCode -eq 'not run') { "Stop. The seed command was not run." }
"May repeat: $mayRepeat"
```

**Step 3.** If step 2 allows it, run another new login check and, directly afterwards, the command for the second time:

```powershell
if ($mayRepeat) {
    $secondLoginCode = Invoke-LoginCheck
    if ($secondLoginCode -eq 0) {
        cd backend
        $global:LASTEXITCODE = 'not run'
        .\.venv\Scripts\python.exe -m app.seed
        $secondExitCode = $LASTEXITCODE
        cd ..
        $secondCounts = @(Read-TableCounts)
    }
}
if ($secondExitCode -eq 'not run') { "Stop. The seed command was not run a second time." }
```

**Step 4.** Show and compare the results:

```powershell
$sixTablesEach = ($initialCounts.Count -eq 6) -and ($firstCounts.Count -eq 6) -and ($secondCounts.Count -eq 6)
$loginChecksPassed = ($firstLoginCode -eq 0) -and ($secondLoginCode -eq 0)
$bothAreZero = ($firstExitCode -eq 0) -and ($secondExitCode -eq 0)
$firstRunChangedNothing = $sixTablesEach -and (($initialCounts -join ';') -ceq ($firstCounts -join ';'))
$nothingChanged = $sixTablesEach -and (($firstCounts -join ';') -ceq ($secondCounts -join ';'))
"Login checks:     $firstLoginCode, $secondLoginCode"
"First exit code:  $firstExitCode"
"Second exit code: $secondExitCode"
"Both are zero:    $bothAreZero"
"After the first run:"
$firstCounts
"After the second run:"
$secondCounts
"Six tables each:  $sixTablesEach"
"Expected counts:  $countsAreExpected"
"First run changed nothing: $firstRunChangedNothing"
"Nothing changed:  $nothingChanged"
"All conditions met: $($mayStart -and $mayRepeat -and $loginChecksPassed -and $bothAreZero -and $nothingChanged)"
```

Each line contains a table name, the number of rows and the fingerprint, separated by `|`.

- [ ] `Both are zero` shows `True`.
- [ ] `Six tables each` shows `True`, so all three results are complete.
- [ ] In Group 7, `May start` showed `True` before the first run. The result was correctly formatted, contained exactly the six expected tables, and every number was `0`.
- [ ] `Login checks` shows `0, 0`. Each check ran directly before its seed run.
- [ ] `May repeat` showed `True` before the second run.
- [ ] `All conditions met` shows `True`.
- [ ] If one of these did not show the expected value, work stopped. The seed command was not started again without the human developer's decision, and no row was deleted or changed to make the check pass.
- [ ] `Expected counts` shows `True`, so the first run added exactly the planned number of rows.
- [ ] `Nothing changed` shows `True`. The numbers and the fingerprints are the same, so the second run neither added rows nor changed a value.
- [ ] The second run reports that it added `0` rows to every table.
- [ ] If a run reported an uncertain result, or that the rows were saved but that it did not finish normally, the seed command was not started again. The counts were read and shown to the human developer first.

**Repeating this check in Group 9:** Set `$firstTime` to `$false` in step 1. The tables then do not have to be empty, and other counts than expected do not prevent the second run. All other stop conditions stay the same, including both login checks and the check of the format. `First run changed nothing` shows whether the first run left the data unchanged. If it shows `False`, record the reason. The sample data then already exists, so the first run is not expected to add rows. The results before the first run, after the first run and after the second run must all be identical, including the fingerprints. If the human developer has changed or deleted sample data since Group 7, the first run may add missing rows, and `Expected counts` may show `False`. Record the reason in the results. `Nothing changed` must still show `True`. Running the command again also needs the human developer's approval.

**Result: passed on 2026-12-28**

**Automated tests:** All 29 tests in `test_seed.py` passed, with no failures, errors, skipped tests or warnings. They used only `subtrack_test`.

**Checkpoint 2:** After the migration had been verified, the human developer confirmed that `git status` showed nothing and separately approved running the seed command. Steps 1 to 4 ran in one call:

| Check | First run | Second run |
|---|---|---|
| New login check directly before the run | Exit code `0` | Exit code `0` |
| Exit code of the command | `0` | `0` |

| Table | Rows before | Added by the first run | Added by the second run | Rows afterwards |
|---|---|---|---|---|
| `users` | 0 | 2 | 0 | 2 |
| `categories` | 0 | 4 | 0 | 4 |
| `subscriptions` | 0 | 6 | 0 | 6 |
| `reminder_rules` | 0 | 3 | 0 | 3 |
| `subscription_reminder_rules` | 0 | 5 | 0 | 5 |
| `reminder_notifications` | 0 | 4 | 0 | 4 |

- `Expected counts`, `Nothing changed` and `All conditions met` showed `True`. The fingerprints of all six tables were identical after both runs.
- A final read-only check showed the revision `0001` and the planned values of all six subscriptions. Both users have an `example.com` email and only the marker as `password_hash`.
- `subtrack_test` still contained the revision `0001` and six empty tables.

### Refusing a wrong target

This check is described in V6 and must pass before checkpoint 1. It is therefore not part of checkpoint 2.

## V8 – Complete test suite and README

### With PostgreSQL

Use the same terminal as in V7, because this block uses `$countQuery`. In a new terminal, run step 1 of V7 first. The query shows the number of rows and a fingerprint of the contents for each table in the development database, before and after the tests:

```powershell
docker compose up -d --wait
$countsBeforeTests = docker compose exec -T db psql -U subtrack -d subtrack -At -c $countQuery
cd backend
.\.venv\Scripts\python.exe -m pytest
cd ..
$countsAfterTests = docker compose exec -T db psql -U subtrack -d subtrack -At -c $countQuery
"Before the tests:"
$countsBeforeTests
"After the tests:"
$countsAfterTests
"Six tables each:  $(($countsBeforeTests.Count -eq 6) -and ($countsAfterTests.Count -eq 6))"
"Nothing changed:  $(($countsBeforeTests -join ';') -eq ($countsAfterTests -join ';'))"
```

- [ ] All tests pass, and none are skipped.
- [ ] `Six tables each` and `Nothing changed` show `True`. The numbers and the fingerprints are the same, so the tests added, removed and changed nothing in the six tables of the development database.

### Without PostgreSQL

```powershell
docker compose stop db
cd backend
.\.venv\Scripts\python.exe -m pytest --ignore=tests/database
.\.venv\Scripts\python.exe -m pytest tests/database
cd ..
docker compose up -d --wait
```

- [ ] The first test command passes, including all 33 tests from Phase 1.
- [ ] The second test command fails with a clear message that PostgreSQL is not available, and skips no tests.

### Backend startup

Start the backend. It keeps running until you press `Ctrl+C`:

```powershell
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:create_app --factory
cd ..
```

While it runs, use a second terminal in the repository root:

```powershell
curl.exe -i http://127.0.0.1:8000/health
```

- [ ] `/health` returns `200 OK`.
- [ ] The backend code does not start migrations, and the backend log shows none.

After `Ctrl+C`, check that the first terminal is back in the repository root, as described in the notes.

### README

The README is checked by reading it and comparing it with the approved commands and the actual files. The migration command and the seed command are **not** run for this check. They already ran in Group 7, after their own approvals.

**Do not test the README with a second copy of the project on this computer.** Docker Compose names the container and the volume after the folder. A second folder named `SubTrack` would therefore use the existing database.

These commands only read. In this order, they show the migration of the development database, count the sample users, check the files from the project structure, list the names of overriding variables and list every line of the README that mentions Alembic:

```powershell
cd backend
.\.venv\Scripts\python.exe -m alembic current
cd ..
docker compose exec db psql -U subtrack -d subtrack -c "SELECT count(*) FROM users WHERE email IN ('seed.ana@example.com', 'seed.ben@example.com');"
$paths = 'backend/alembic.ini', 'backend/migrations', 'backend/app/connection_checks.py', 'backend/app/migrate_development.py', 'backend/app/models.py', 'backend/app/seed.py', 'backend/tests/database'
foreach ($path in $paths) { "$path exists: $(Test-Path $path)" }
Get-ChildItem Env: | Where-Object { $_.Name -like 'POSTGRES_*' -or $_.Name -like 'PG*' } | Select-Object -ExpandProperty Name
Select-String -Path README.md -Pattern 'alembic' | ForEach-Object { "$($_.LineNumber): $($_.Line)" }
```

**Commands**

- [ ] The migration command is exactly the one from step 3 of the Group 7 part of V3, and the seed command is exactly the one from V7. In V3 and V7, they are followed by lines that save the exit code, which the README does not need.
- [ ] Both test commands are exactly the ones that passed above.
- [ ] The README contains exactly the `alembic current` command from the block above, and says that it only reads. In this check, it shows `0001 (head)`, as the README describes for a database that is up to date.
- [ ] The README explains all results of `alembic current`: with `(head)`, without it, and no revision. It says that an error does not mean that a migration is missing and must be fixed first.
- [ ] It says that `alembic current` uses the configured settings without checking the target database, and that `(head)` describes only the database to which the command actually connected.
- [ ] The README never tells the reader to run `alembic upgrade` or `alembic downgrade`. It mentions them only to forbid them for the development database, and explains that they do not check their target and that a downgrade deletes data. It says that `alembic downgrade base` removes the six application tables and their data, and does not claim that it removes `alembic_version`.
- [ ] Every new PowerShell block starts and ends in the `SubTrack` folder. This does not apply to blocks that already existed before Group 8.

**Setup and updates**

- [ ] The order for a new installation is: get the code, create the settings files, install the packages, start the database, create the tables, add sample data (optional). Starting the backend and frontend follows afterwards.
- [ ] "Run SubTrack" describes only the daily start: the database, the backend and the frontend.
- [ ] The order for an existing installation is: stop the backend and frontend, get the latest code, update the backend packages, update the frontend packages, start the database, check with `alembic current`, run the migration command only if a migration is missing, start the backend and frontend again.
- [ ] The update instructions contain exactly the commands from Group 8. They do not copy the settings files again, and they say to stop if Git reports an error, without forcing the update or deleting local changes.
- [ ] The README says that the migration command creates or updates the tables and never runs automatically. It is needed once during the setup and again only for a new migration. The README promises no result for an unnecessary repetition.

**Safety and behavior**

- [ ] For both commands, the README says that they check for the database name `subtrack` and the connection host `127.0.0.1` or `localhost`, and that `POSTGRES_DB` and `POSTGRES_HOST` must keep their example values.
- [ ] For both commands, the README says that they refuse to connect if a variable is set whose name starts with `PG`, such as `PGHOSTADDR`, and that they always connect to `127.0.0.1`.
- [ ] It says that the port is not checked, and that the checks do not guarantee that the PostgreSQL server is physically on this computer if a local port forward is used. It never claims that the commands can reach only a database on this computer.
- [ ] It says that the commands are intended only for the local development database, are not safe for remote databases, and must not be used while the port in `POSTGRES_PORT` is forwarded to another server.
- [ ] It explains that a refusal names the failed check and changes nothing, that there is no option to skip the checks, and that they must not be bypassed.
- [ ] It explains the exit codes `0` and `1`, that a failure before the final commit is undone, and that the message says so if the changes were saved but the command did not finish normally. It does not claim that nothing was saved after every failure.
- [ ] It explains that the result is uncertain if the connection is lost or `Ctrl+C` is pressed during the commit, and that the user must inspect the state of the database before trying again. For both commands, it contains the instructions for this from Group 8.
- [ ] The query for the sample users is exactly the one from the block above. It runs without an error in this check and shows `2`. The README explains its results:
  - [ ] If neither sample user existed before the run, `2` means that everything was saved, and `0` means that nothing was saved.
  - [ ] If a sample user already existed, the number does not show whether the last run was saved. The same applies to the result `1`.
  - [ ] An error does not mean `0`. It must be fixed first, before the result is interpreted.
  - [ ] Afterwards, the seed command can be run again safely, because it adds only missing rows and changes no existing ones.
- [ ] It explains that the seed command is optional, never runs automatically, needs the tables, adds only missing rows, and never changes or deletes existing rows. The command prints how many rows it added to each table, and the web page does not show the sample data.
- [ ] It describes the markers, the two cases in which the seed command stops because of existing data, that nobody can log in as a sample user, and that the dates become outdated.
- [ ] The old statement that no test needs Docker, a running database or a `.env` file is gone. The README says that the full test command needs the installed packages, `.env`, Docker Desktop and the running database. The command without the database tests needs only the installed packages.
- [ ] It explains that every run with database tests deletes everything in `subtrack_test`, and that the full command fails on purpose without PostgreSQL.
- [ ] It contains the warning "Never start two runs at the same time. Nothing prevents this automatically, and they can disturb each other."
- [ ] It says that the database tests use `subtrack_test` and not `subtrack`, that they do not check the port, and that they do not guarantee that the PostgreSQL server is physically on this computer, even if the host is `127.0.0.1` or `localhost`. It warns not to run them while the port in `POSTGRES_PORT` is forwarded to another server, because they could create `subtrack_test` there or delete everything in it.
- [ ] It contains every troubleshooting entry listed in Group 8. The entry for database tests that refuse their target names the approved hosts `127.0.0.1` and `localhost` and the prohibited database names `subtrack_test` and `postgres`, and does not suggest bypassing the checks.
- [ ] The troubleshooting command for environment variables is exactly the one from Group 8. It shows only names, never values.

**Accuracy**

- [ ] The current status describes the project after Phase 2, including the six tables. It does not say that Phase 2 is merged, and it says that user accounts and subscription management are not implemented yet.
- [ ] The technology table includes Alembic, and the project structure lists every new entry from Group 8. Every path in the list above shows `True`.
- [ ] The differences for macOS and Linux are included and explicitly marked as untested. All other commands in the new sections have been run, except for the update commands named below.
- [ ] All links work, including those to sections of the README.
- [ ] The README contains no real password or other secret.
- [ ] The README contains no internal details, such as approval checkpoints, decision numbers, fingerprints or savepoints.
- [ ] The human developer has read the new sections from top to bottom and could follow them without other documents.

**What this check does not prove:** A complete first setup on a new computer is not tested, because the development database already contains the tables and sample data. The migration command and the seed command ran for the first time in Group 7. The update sequence is not tested as a whole either, including `git switch main` and `git pull --ff-only`, because the new code reaches `main` only after the merge. Record these limitations in the results.

**Result: passed on 2026-12-28, after one correction of the README**

| Check | Result |
|---|---|
| With PostgreSQL | 490 passed, 0 failed, 0 skipped. `Six tables each` and `Nothing changed` showed `True`. The numbers of rows and the fingerprints in the development database were the same before and after the tests. |
| Without PostgreSQL, without the database tests | The database had stopped. 258 passed, 0 failed, 0 skipped, including all 33 tests from Phase 1. |
| Without PostgreSQL, only the database tests | The command failed with exit code `1`, as required. All 232 tests ended with an error and the message that PostgreSQL could not be reached. None were skipped. |
| Database afterwards | It was started again. The readiness check and the login check from V6 both ended with exit code `0`. |
| Backend startup | `/health` returned `200 OK` with `{"status":"ok","database":"ok"}`. The backend code starts no migrations, and the log showed none. |
| README commands | `alembic current` showed `0001 (head)`, and the query counted `2` sample users. All seven paths showed `True`. No `POSTGRES_*` or `PG*` variable was defined. |
| README content | Claude compared the README with the points above and found one missing statement, described below. All links to sections of the README and to the roadmap work. |
| Review | The human developer read the new README sections, could follow them without other documents, and approved them. |

**Correction:** The README said that both commands check for variables whose names start with `PG`, but not that they refuse to connect if one is set. After approval, this was added to "Safety checks of both commands". A final check confirmed that the README contains the corrected sentence. No test was repeated, because only this sentence changed.

**Deviations**

- The block without PostgreSQL was run with the same protection as part A in V6: the tests ran only after the database had really stopped, and the database was started again in any case.
- Claude started the backend in the background and stopped only this process, after checking its process ID, start time and command line. `Ctrl+C` was not used, so the check that the terminal is back in the repository root did not apply.
- In step 1 of the confirmation that the database is running, Claude did not run `git rev-parse`, because the human developer handles all Git operations. `Test-Path docker-compose.yml` confirmed the folder.
- The first attempt to run the block with the README commands stopped before any command ran, because Claude's script found two matching blocks in this document. The correct block then ran once.

**Limitations**

- A complete first setup on a new computer was not tested.
- The update sequence as a whole was not tested, including `git switch main` and `git pull --ff-only`.
- The commands for macOS and Linux were not tested. The README says so.
- Links to external websites were not tested.

## V9 – Scope and final review

```powershell
git status
git diff main --stat
```

- [ ] Only files belonging to Phase 2 have changed.
- [ ] No file contains a password or other secret.
- [ ] There are no new endpoints, pages, authentication, calculations or other features from later phases.
- [ ] The only new direct dependency is Alembic.
- [ ] The 0.5-second pool limit is unchanged.
- [ ] Completed groups in `plan.md` are marked with ✅.
- [ ] The human developer has reviewed and understood the changes.

## Requirements coverage

| Requirements | Checks |
|---|---|
| R1 to R6 (tables), D19 | V3, V4, V5 |
| R7 to R8 (relationships) | V3, V4 |
| R9 to R16 (ownership) | V3, V4, V5 |
| R17 to R20 (data rules and names) | V3, V5 |
| R21 (indexes) | V3 |
| R22 to R28 (models and migrations) | V2, V2a, V3, V8 |
| R29 to R33 (seed data), D18 | V6, V7 |
| R34 to R38 (database tests) | V3 to V8 |
| R39 to R40 (documentation) | V1, V8 |

## Results

Completed during Group 9 with the actual results.

| Check | Result | Date | Notes |
|---|---|---|---|
| V1 | Passed | 2026-12-28 | The specification was committed first, then the Group 1 documentation, then the first implementation. The human developer confirmed that both README sections describe the project correctly. |
| V2 | Passed | 2026-12-28 | Only `alembic==1.20.1` was added. `Problems: 0`, `Same database: True`, `0001 (head)`, pool limit `0.5`. All 33 tests from Phase 1 passed. |
| V2a | Passed | 2026-12-28 | 36 columns, 12 primary keys and unique rules, 7 foreign keys, 14 checks, 4 indexes and 12 relationships, with `Problems: 0`. |
| V3 | Passed | 2026-12-28 | The development database had the revision `0001`, the required structure and 24 rows. The database tests passed in the complete suite. |
| V4 | Passed | 2026-12-28 | Its tests passed in the complete suite. |
| V5 | Passed | 2026-12-28 | Its tests passed in the complete suite. |
| V6 | Passed | 2026-12-28 | Part A: 258 passed with the database stopped. Part B passed in the complete suite. Both real commands refused a wrong target with `All conditions met: True`. |
| V7 | Passed | 2026-12-28 | The seed command ran twice, with exit code `0` and 0 added rows each time. All fingerprints stayed the same. Its automated tests passed in the complete suite. |
| V8 | Passed | 2026-12-28 | 490 passed and `Nothing changed: True`. The health check needed a second attempt, as described below. |
| V9 | Passed | 2026-12-28 | 32 changed files, all belonging to Phase 2. No secrets found, no features from later phases, and Alembic is the only new direct package. |

### Completed checks in Group 9

| Step | Check | Result |
|---|---|---|
| 1 | V1 | Passed |
| 2 | V2, without the installation | Passed |
| 3 | V2a | Passed |
| 4 | V3, step 4 | Passed |
| 5 | Part A of V6 and V8 without PostgreSQL | Passed. 258 tests passed. The 232 database tests ended with an error, as required, all with the message that PostgreSQL could not be reached. Afterwards, the readiness check and the login check ended with exit code `0`. |
| 6 | V8, complete test suite | Passed. 490 passed, 0 failed, 0 skipped. The six tables in `subtrack` stayed unchanged. |
| 7 | V6, refusing a wrong target | Passed. Both commands ended with exit code `1` and opened no connection to the listener. |
| 8 | V8, backend startup and README commands | Passed after a second attempt at the backend part |
| 9 | V7, running the seed command twice | Passed |
| 10 | V9 | Passed |

**Health check in step 8**

| Attempt | Result |
|---|---|
| First | Incomplete. The backend started, but `/health` was never requested. Claude's script counted the programs on port 8000 incorrectly and therefore skipped the request. For the same reason, its check that the port was free was not reliable. The backend was stopped, and nothing was repeated without approval. |
| Second | Passed. After the script had been corrected, port 8000 was free, and `/health` returned `200 OK` with `{"status":"ok","database":"ok"}`. The backend was stopped, and the port was free again. |

The mistake was in Claude's temporary script, not in the project. In both attempts, the log showed no migrations, and the revision stayed `0001`. The README commands passed in the first attempt and were not repeated.

### Approvals and confirmations in Group 9

An approval only allowed a step to run. It does not say that the step passed.

| Approved by the human developer on 2026-12-28 | Scope |
|---|---|
| Steps 1 to 4 | Approved together, read-only |
| Step 5 | Approved separately, including stopping and restarting the database |
| Step 6 | Approved separately, including the rebuild of `subtrack_test` |
| Step 7 | Approved separately |
| Step 8 | Approved separately. Repeating the backend part was approved again after the first attempt. |
| Step 9 | Approved separately, including both runs of the seed command on `subtrack` |
| Step 10 | Approved separately, read-only |

These approvals do not include recording the results in this document and in `plan.md`, which needs its own approval. They also do not include pushing the branch, creating or merging the pull request, or marking Phase 2 as complete in the roadmap.

The human developer also confirmed that:

- The README sections "Current status" and "Get the code" describe the project correctly.
- The PostgreSQL port was not forwarded to another server before step 6.
- They have reviewed and understood the Phase 2 changes at a project level.
- They have checked the two invented passwords in the tests, and neither is a password that they use.

### Deviations in Group 9

- Part A of V6 and the part of V8 without PostgreSQL ran together, so the database was stopped only once.
- The complete suite in step 6 also counts for the test files that V3 to V7 list separately. It replaced "Complete test suite before checkpoint 1", which expects a database without tables.
- Steps 3 and 4 ran at the same time. Both only read.
- Earlier human reviews of the models, the generated SQL, the migration and the rebuild function were not repeated, because these files had not changed since. After Group 3, `requirements.md` had changed only in its approval notes and in section 4.1.
- Claude ran the approved blocks with a script that stopped if an important result was missing.
- Claude stopped the backend by its process ID instead of with `Ctrl+C`, after checking its parent process, start time and command line. In step 5, `Test-Path docker-compose.yml` replaced `git rev-parse`.

### Limitations

- The limitations recorded in V8 still apply.
- The migration command was not run again on the development database.
- The automatic search for secrets found nine matches, but no actual secret. Claude assessed all nine as harmless: two markers that replace a password hash, three placeholders for a password hash in tests, two invented passwords for the fake test server, and two lines of code that only check whether a password was used. Claude did not compare the matches with the real password, because it does not read `.env`.
