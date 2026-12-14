---
page-kind: how-to
sources:
  - Viking:Servers/SQL/DatabaseCreateUpdate/CreateUpdateDatabase.sql
  - Viking:Servers/SQL/DatabaseCreateUpdate/CopyDatabaseUsersAndRoles.sql (8a922d426)
  - Viking:Servers/AnnotationDatabase/scripts/Reset-AnnotationTestDatabase.ps1
  - Viking:Documentation/source/deployment/sql.rst
  - Viking:Documentation/source/deployment/iis_legacy_services.rst
  - Viking:Documentation/source/deployment/corrections.rst
  - Viking:deploy/examples/example.viking-corrections.run.env
  - Viking:Servers/WebAppSettings/AppSettings.cs
  - Viking:Servers/ConnectomeODataV4/Controllers/StructuresController.cs
  - nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py
  - nornir:nornir-buildmanager/nornir_buildmanager/importers/idoc.py
  - "Local test SQL Server (SQL Server 2022, database AnnotationTest built by Reset-AnnotationTestDatabase.ps1; read-only queries of step 5, 2026-12-06)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (Scale elements, 2026-12-06)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/Scale() (2.176 nm X and Y, 70 nm Z; 2026-12-06)"
---

# Create and register a new volume database

Create the annotation database for a newly built volume with the right scale, check it, and add it to the backups
and the section-correction service, so annotators can trace in it.

```{important}
For the database owner: operators do not run `CreateUpdateDatabase.sql` against the production SQL Server. The
script and its checks were run on the local test SQL Server (database `AnnotationTest`, built the same way by
`Reset-AnnotationTestDatabase.ps1`); the steps against a production SQL Server are **untested** as written here.
```

Every area, volume and 3D distance the database reports uses the scale given when it is created. There is no
default: a wrong value silently gives wrong synapse areas, cell volumes and path lengths for every structure ever
traced in the volume. Get step 1 right.

The rest of publishing a volume (VikingXML, IIS, Identity, grants) is on
[Add a volume to the services](add-a-volume-to-the-services.md). This page is its step 2 in detail, plus the
database's place in the backups and the correction service.

## Before you start

- The volume is built and its `.VikingXML` exists ([Build a volume](build-a-volume.md)).
- A SQL Server edition with change data capture (Developer, Standard or Enterprise; not Express or Web), with
  SQL Server Agent running. The script turns on change data capture, which keeps every edit's history
  ([Recover annotation history](recover-annotation-history-from-change-data-capture.md)).
- `sqlcmd` on the machine you run from, and the Viking checkout (`dev`) for the script.

## 1. Find the volume's scale

Two numbers, both in nanometres:

| Variable | Meaning | Where it comes from |
|---|---|---|
| `XY_SCALE_NM` | nm per mosaic pixel, at full resolution | The `Scale` element of the volume's `.VikingXML`. Nornir writes it from SerialEM's pixel spacing. |
| `Z_SCALE_NM` | Section thickness | The lab's cutting record. Nornir does not know it. |

Read the XY value from the VikingXML (the first `Scale` element is the volume's):

```bash
curl -s https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML | grep -o '<Scale [^>]*>' | head -n 1
```

For RC1 it prints `<Scale UnitsOfMeasure="nm" UnitsPerPixel="2.1760000228881835"/>`. Use the microscope's value
without the floating-point tail: `2.176`. Check `UnitsOfMeasure` is `nm`. RC1's sections are 70 nm thick.

## 2. Pick the name and data folder

- **Name:** the database name, for example the volume name. The VikingXML `VolumeToEndpoint Name`, the IIS
  connection string and the correction service all use it.
- **Data folder:** where SQL Server keeps database files on the SQL host, with a trailing backslash. The script
  creates `<data folder><name>\` and puts the files there.

Check the name is free (in SQL, read-only): `SELECT DB_ID(N'<name>');` returns `NULL`.

## 3. Check the two standard logins (read-only)

The script creates two SQL logins, `security` and `Matlab`, if they do not exist. Their passwords are the sqlcmd
variables `SECURITY_LOGIN_PASSWORD` and `MATLAB_LOGIN_PASSWORD`, with no default. Check first:

% check: skip needs the SQL Server
```sql
SELECT name, is_disabled FROM sys.sql_logins WHERE name IN (N'security', N'Matlab');
```

Two rows: they exist, the script leaves them alone and needs no passwords. Fewer: step 4 must give a password for
each missing login. Never put a password in the script or commit one. The database owner says whether anything signs
in as these logins; the test script (`Reset-AnnotationTestDatabase.ps1`) gives them fresh random passwords it never
keeps, because nothing logs in with them there.

## 4. Run the script

The script is run unedited. It takes the name, the data folder and the scale as sqlcmd variables. In PowerShell, in
the Viking checkout (Windows authentication shown; use `-U` for a SQL login):

% check: skip runs on the SQL host
```powershell
$name = '<name>'; $folder = '<data folder>\'
sqlcmd -S <sql server> -E -I -b -i Servers\SQL\DatabaseCreateUpdate\CreateUpdateDatabase.sql -v DATABASE_NAME=$name DATABASE_DIRECTORY=$folder XY_SCALE_NM=<xy> Z_SCALE_NM=<z> -o "$env:TEMP\Create-$name.log"
```

If step 3 found a login missing, add `SECURITY_LOGIN_PASSWORD="<password>" MATLAB_LOGIN_PASSWORD="<password>"` to the
`-v` list (each must meet the server's password policy). `-I` is needed (the script uses quoted identifiers). The
script refuses, changing nothing, when a variable it needs is missing. It runs every schema step (`DBVersion`) in
order and takes a few minutes. In SQL Server Management Studio instead: open the script, turn on **Query > SQLCMD
Mode**, and put one `:setvar <name> <value>` line per variable at the top.

Delete the log when step 5 passes.

## 5. Check the database (read-only)

In SQL, in the new database:

% check: skip needs the SQL Server
```sql
SELECT MAX(DBVersionID) AS db_version FROM dbo.DBVersion;
SELECT dbo.XYScale() AS xy_nm, dbo.ZScale() AS z_nm;
SELECT recovery_model_desc, is_cdc_enabled FROM sys.databases WHERE name = DB_NAME();
EXEC sys.sp_cdc_help_jobs;
```

| Result | Normal |
|---|---|
| `db_version` | The highest `DBVersionID` in the script (the command below) |
| `xy_nm`, `z_nm` | Your step 1 values (a tail such as `2.1760000000000002` is floating point, not an error) |
| `recovery_model_desc` | `SIMPLE` (step 6 changes it) |
| `is_cdc_enabled` | `1` |
| `sp_cdc_help_jobs` | One `capture` job, `cdc.<name>_capture`, and no `cleanup` job (the script removes it so history is kept) |

The highest step in the script, in PowerShell in the Viking checkout:

% check: skip needs the Viking checkout
```powershell
(Select-String -Path Servers\SQL\DatabaseCreateUpdate\CreateUpdateDatabase.sql -Pattern 'DBVersionID\s*=\s*(\d+)' -AllMatches).Matches | ForEach-Object { [int]$_.Groups[1].Value } | Measure-Object -Maximum
```

A lower `db_version` means the script stopped: search the log for the first `Msg <n>, Level 16` line.

## 6. Give the services access

The IIS application pools, the gRPC annotation service and the correction service connect with their own logins.
`CopyDatabaseUsersAndRoles.sql` gives the new database the same users, roles, role memberships and permissions as an
existing volume's database on the same SQL Server. Run it after step 4, unedited (the login needs to create users and
grant permissions in the new database):

% check: skip runs on the SQL host
```powershell
sqlcmd -S <sql server> -E -I -b -i Servers\SQL\DatabaseCreateUpdate\CopyDatabaseUsersAndRoles.sql -v SOURCE_DATABASE_NAME=<existing volume, e.g. RC1> DATABASE_NAME=$name
```

It prints each statement it runs, then what it skipped and why (a user whose login is not on this server, column
permissions). All changes are one transaction: an error rolls them back. It refuses, changing nothing, when a variable
is missing, the two names are the same, the new database has no `dbo.DBVersion`, or the new database already has users
other than the ones step 4 makes.

Check the result with the read-only query on the existing and the new database; the two lists match:

% check: skip needs the SQL Server
```sql
SELECT p.name AS user_name, p.type_desc, r.name AS role_name
  FROM sys.database_principals p
  LEFT JOIN sys.database_role_members m ON m.member_principal_id = p.principal_id
  LEFT JOIN sys.database_principals r ON r.principal_id = m.role_principal_id
 WHERE p.type IN ('S', 'U', 'G') AND p.name NOT IN ('dbo', 'guest', 'sys', 'INFORMATION_SCHEMA')
 ORDER BY p.name;
```

## 7. Add it to the backups

1. Add the name to `@list` in the `Viking backup: full` and `Viking backup: log` jobs
   ([Back up the annotation transaction log](back-up-the-annotation-transaction-log.md), step 2).
2. Start the full job by hand, then switch the database to `FULL` (same page, step 3). Until then it has no backup
   and no point-in-time restore.

## 8. Register it with the services

Follow [Add a volume to the services](add-a-volume-to-the-services.md) from step 1, with these points for the new
database:

- **VikingXML** (step 1): `VolumeToEndpoint Name` is the database name.
- **IIS** (step 3): set `XScaleValue` and `YScaleValue` to `XY_SCALE_NM`, `ZScaleValue` to `Z_SCALE_NM`, and the
  three `...ScaleUnits` to `nm`. OData's `Scale()` and the exports read these settings, not the database, so they
  must agree with it.
- **Section corrections** (step 6): assign the context to the correction service in Identity. For direct SQL rather
  than OData, add one line to `Run/viking-corrections/viking-corrections.run.env` on the web host (the login needs
  read access, step 6):

  ```text
  AnnotationConnections__<name>=Server=<sql server>,1433;Database=<name>;User ID=<login>;Password=<password>;TrustServerCertificate=True;MultipleActiveResultSets=true
  ```

  then `stack.ps1 viking-corrections restart -Target web`. The first maps are built at the next check
  ([Operate the section-correction service](operate-the-section-correction-service.md)).

## 9. Check the three scales agree

Open `https://websvc.<domain>/<volume>/OData/Scale()`. X, Y and Z must equal step 5's `xy_nm` and `z_nm` and the
VikingXML value. For RC1 all three give 2.176 nm and 70 nm. A difference means measurements from OData and exports
disagree with those Viking computes from the database: fix the IIS settings, never the data.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `'XY_SCALE_NM' scripting variable not defined.` then `A new database needs sqlcmd variables XY_SCALE_NM and Z_SCALE_NM (positive numbers in nm; sqlcmd -v or :setvar). Nothing was run.` | `-v` missing or misspelt (or SSMS not in SQLCMD Mode). | Step 4 with both variables. Nothing was created. |
| `Set the sqlcmd variables SECURITY_LOGIN_PASSWORD and MATLAB_LOGIN_PASSWORD (sqlcmd -v, or :setvar in SQLCMD mode). Nothing was run.` | One of the two logins is missing and its password variable is not set. | Step 4 with both password variables. Nothing was created. |
| The script finishes without error but `db_version` (step 5) is the old value, or the database was not created | The name already exists, so the script upgraded that database instead of creating a new one. | Pick another name (step 2); upgrading an existing database is the database owner's schema step, not this page. |
| `Directory lookup for the file "<path>" failed with the operating system error ...` | The data folder is wrong, or the SQL Server service account cannot write there. | Fix `DATABASE_DIRECTORY` (with its trailing backslash) or the folder's rights; drop the half-made database, then step 4 again. |
| `This instance of SQL Server is the <edition>. Change data capture is only available in the Enterprise, Developer, Enterprise Evaluation, and Standard editions.` | Express or Web edition. | Use an edition with change data capture. |
| `Password validation failed. The password does not meet the operating system policy requirements because it is not complex enough.` | The script's `CREATE LOGIN` for `security` or `Matlab` (step 3). | Create those logins first with your own passwords. The rest of the script still runs; check step 5. |
| No `capture` job in `sp_cdc_help_jobs` | SQL Server Agent was stopped when the script ran. | Start the Agent, then in the database `EXEC sys.sp_cdc_add_job @job_type = N'capture';`. |
