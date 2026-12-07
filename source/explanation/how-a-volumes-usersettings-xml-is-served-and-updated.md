---
page-kind: explanation
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/Global.cs (GetEndpointFromXML, UserSettingsUri, LoadUserPreferencesAsyncInternal, CachedResourceIsValidAsync, LoadServerUserSettingsAsync, ReplaceUnreadableUserSettingsFromServerAsync, TryLoadLocalUserSettings, the 10 s timeout)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/State.cs (VolumeCachePath)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (hotkey lookup in Global.UserSettings)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml
  - Viking-Net4.8:Clients/Viking/WebAnnotation/WebAnnotationUserSettings.xsd
  - Viking-Net4.8:Clients/Viking/WebAnnotationTests/GlobalEndpointFromXmlTests.cs
  - Viking:Clients/Viking/WebAnnotation/Tools/UserSettingsHotkeys.cs (Jotunn's reader of the same file)
  - connectomes-docs:scripts/viking_shortcuts.py (the shortcuts page reads the repository copy)
---

# How a volume's UserSettings.xml is served and updated

Where Viking gets a volume's annotation hotkeys and create-structure actions, when it downloads them again, and
what an operator's edit on the server does to annotators' computers.

`UserSettings.xml` decides what a key press makes: in the repository copy **R** starts a ribbon synapse (type 73)
drawn as an open curve, **F4** toggles the `In Progress` tag, and so on. Two annotators with different copies press the same key and record
different structure types or tags, so the copy each client holds matters for the labels in the database, not only for
convenience.

## Three copies

| Copy | Where | Who reads it |
|---|---|---|
| Repository | `Clients/Viking/WebAnnotation/UserSettings.xml` in Viking `Net4.8` (and `dev`) | The client tests and the [keyboard shortcuts page](../reference/viking/client/shortcuts.md). **Not** the running client: no build or installer ships it. |
| Server | The file the volume's VikingXML names, on any web server | Viking, once per volume open, when its cached copy is stale |
| Client cache | `%LOCALAPPDATA%\Viking\Cache\<volume>\WebAnnotation\UserSettings.xml` ([Viking's local files](../reference/vikings-local-files.md)) | The running client, for every key press |

An operator's change reaches annotators only through the server copy. A commit to the repository copy changes the
tests and the docs, not what anyone's keys do.

## How the VikingXML names the server copy

The {term}`VikingXML` `Volume` element may hold one element:

```xml
<Volume Name="RC1">
  <DefaultWebAnnotationUserSettings Uri="https://web-server/RC1/UserSettings.xml" />
  <VolumeToEndpoint Name="RC1" Endpoint="https://web-server/RC1/Annotation/Service.svc" />
</Volume>
```

- `Uri` must be an absolute URL. An element without `Uri` makes the annotation module fail to start: the log shows
  `Failed to initialize` with
  `The <DefaultWebAnnotationUserSettings> element under the <Volume> element is missing the uri attribute.`, and the
  volume opens with images but no annotations.
- Without the element, Viking logs
  `The Volume element has no <DefaultWebAnnotationUserSettings>; using the default user settings.` and uses a
  fixed fallback, `http://rogue1.codepharm.net/RABBIT/WebAnnotationUserSettings.xml` (in `LoadServerUserSettingsAsync`).
  On 2026-12-06 RC1's `SliceToVolume.VikingXML` had no such element, and the fallback file differed from the
  repository copy (for example `In Progress` on **F6**, not **F4**), so the shortcuts page and RC1 clients disagree.
- `CreateVikingXML` does not write the element. To keep it across rebuilds put it in the volume's `About.xml`, as
  for `VolumeToEndpoint` ([Add a volume to the services](../how-to/add-a-volume-to-the-services.md), step 1).

## When Viking downloads it

Viking loads the file while it opens the volume, before the annotation store starts, and waits at most 10 seconds.

```{mermaid}
flowchart TB
  A["Volume opens"] --> B{"VikingXML names a Uri?"}
  B -- yes --> C{"Cached file exists?"}
  C -- no --> G["Download"]
  C -- yes --> D["HEAD request to the Uri"]
  D --> E{"Server Last-Modified<br/>after the cached file's<br/>write time?"}
  E -- "no" --> L["Load the cached file"]
  E -- "yes, no header,<br/>or request failed" --> G
  B -- no --> F{"WebAnnotation folder<br/>exists in the cache?"}
  F -- no --> H["Download the fallback"]
  F -- yes --> L
  G --> L
  H --> L
```

- **The test is a date, not a content check.** The cache is fresh when the server's `Last-Modified` is not later than
  the cached file's write time. Downloading writes the file, so its write time is the download time.
- **A failed download keeps the old copy.** If the server is down, Viking loads the cached file it has.
- **An unreadable cache is replaced.** If the cached file cannot be parsed (not XML, or not a `UserSettings`
  document), Viking downloads the server copy once more and loads that.
- **Timeout.** After 10 seconds Viking logs `LoadUserPreferences timed out during initialization.` and opens the
  volume without hotkeys; the next key press starts the load again, and keys work once it finishes.
- **Without a `Uri`, the fallback is downloaded once.** Viking checks only whether the cache's `WebAnnotation` folder
  exists, never the server's date. Clients that already have the folder never see a change to the fallback file, and
  a client whose folder exists but whose `UserSettings.xml` was deleted loads nothing: no annotation hotkeys work
  until the whole `WebAnnotation` folder is deleted.

## What an operator's change does

| Operator action | Effect on annotators |
|---|---|
| Edit the server file in place (the web server reports the edit time as `Last-Modified`) | Each client downloads it the next time it opens the volume. Clients with the volume open keep the old keys until they reopen it. |
| Copy a file in with its old timestamp kept (`cp -p`, `robocopy` defaults, an archive restore) | Clients whose cached copy is newer than that timestamp keep their copy. Touch the file after copying (`touch UserSettings.xml`). |
| Add `<DefaultWebAnnotationUserSettings Uri=...>` to a volume that had none | Every client downloads the named file at the next open: it is newer than nothing, and the cache now has a `Uri` to compare against. |
| Edit the fallback file | Reaches only clients that never opened a volume without a `Uri` before. Name a `Uri` instead. |
| Commit to the repository copy only | Nothing on any client. The shortcuts page changes after the next site build. |
| Serve a file that cannot be parsed (broken XML, wrong root element or namespace) | Each client that downloads it overwrites its good cached copy, fails to read it, downloads it again, fails again, and opens the volume without annotations (`Failed to initialize` in the log). Validate first (below). |

Before publishing an edited file, validate it against the schema the client uses: the
`UserSettingsSchemaTests.DefaultUserSettingsXmlIsValidPerSchema` test does that for the repository copy, so the
safe path is to change the repository copy, run that test
([Viking repository checks in the client tests](../reference/viking-repository-checks-in-the-client-tests.md)), and
publish the same file to the server. How to add a new key or action to the schema:
"A per-volume hotkey or action" in [Add a Viking user setting or preference end to end](../how-to/add-a-viking-user-setting-or-preference.md).

## Jotunn on `dev`

Jotunn reads the same element and file through `UserSettingsHotkeys.LoadAsync`
(`Clients/Viking/WebAnnotation/Tools/UserSettingsHotkeys.cs` on `dev`), with its own cache folder.

## Related pages

- [Add a key, mouse gesture or help entry to a Viking command](../how-to/add-a-key-or-help-entry-to-a-viking-command.md):
  command keys, which come before these hotkeys.
- [Viking's local files](../reference/vikings-local-files.md): the rest of the volume cache.
- [Annotation conventions](annotation-conventions.md): what the default actions and tags mean.
