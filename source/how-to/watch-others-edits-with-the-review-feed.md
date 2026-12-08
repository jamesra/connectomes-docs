---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ReviewFeed/ReviewChangeFeedTab.cs (Review access check)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ReviewFeed/ReviewChangeFeedView.xaml (Filter panel, card layout)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ReviewFeed/ReviewChangeFeedView.xaml.cs (FilterApplyButton_OnClick, FilterClearButton_OnClick, UpdateSeedStatusBanner)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ReviewFeed/ReviewChangeFeed.cs (DefaultMaxEntries, DefaultLookback, SeedRecent, ApplyDeletes)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ReviewFeed/ReviewChangeFeedBackfill.cs (Run, seed status messages)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ReviewFeed/ReviewChangeFeedIngress.cs (PushUpsertsFromPoll, PushUpserts)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ReviewFeed/ReviewChangeFeedFilter.cs (Allows, AllowsUser, Apply, SaveToSettings)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ReviewFeed/ReviewChangeODataQuery.cs (BuildRecentLocationsUri, BuildStructureFilter)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ReviewFeed/ReviewChangeEntry.cs (Caption, TimeLabel, DeletedRowText)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ReviewFeed/ReviewChangeMaskComposer.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/Properties/Settings.ReviewFeed.cs (ReviewFeed* defaults)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/SectionRangeParser.cs (messages)
  - Viking-Net4.8:Clients/Common/StructureOrLabelMatch.cs (exact number match, 3b8d0dbb4)
  - Viking-Net4.8:VikingChangelog.md (1.2.157)
---

# Watch others' edits with the review feed

How to use the **Review Changes** tab to follow what a trainee, a cell or a stretch of sections is getting, as it
happens, and to keep that view between sessions.

The tab needs **Review** (or Admin) rights on the volume. How to open a card and what each filter box is called are in
[Work alongside other annotators](work-alongside-other-annotators.md), "Review recent changes"; this page covers
what the list holds and how to use the filters for common review jobs.

Why it matters: a wrong link or a misplaced synapse is cheapest to fix while its author is still on that cell. The
feed shows each change with a picture of the tissue under it, so a reviewer can catch it within minutes.

## What the list holds

- At most the **50 newest** location changes that pass the filter, newest first. A location changed twice shows once,
  with its latest change.
- When the tab opens, and each time you click **Apply** or **Clear**, Viking asks the volume's {term}`OData` service
  for the 50 newest locations that match the filter, anywhere in the volume.
- After that, new changes arrive only from the sections you are viewing (the 30-second check in
  [Work alongside other annotators](work-alongside-other-annotators.md), "See other people's changes"), plus your own
  edits. To pick up changes elsewhere, click **Apply** again.
- Deletions appear only when Viking sees them: your own, or others' on the sections you view. The server's list of
  recent changes holds no deleted locations.

Each card shows the user, the local time (`MM/dd/yyyy HH:mm`), a picture of the tissue around the location with its
shape tinted blue, and a caption: location number, section, structure type and number, and label, for example
`#123456 · Z 250 · Cell 180 · <label>`. A deleted location is a one-line row and cannot be opened.

## Follow one person's work

1. Open **Review Changes** and click **Filter**.
2. In **Watch users**, type the user name, or several separated by commas, for example `alice, bob`.
3. Click **Apply**.
4. Step through their cards: open each one (double-click, or **Enter**) and check the shape, the links and the
   structure type ([Review a finished cell](review-a-finished-cell.md)).

**Hide my own changes** has no effect while **Watch users** has a name in it.

## Follow one cell

1. In **Structure ID or label**, type the cell number, for example `180`.
2. Click **Apply**.

The list then holds changes to locations of structure 180 itself, and of structures whose label contains `180`. A
number matches the structure number exactly, for changes arriving live and for the older changes loaded on **Apply**
alike: `180` does not show cell 1180 or 1802. Labels still match by part, numbers included, and case is ignored.

The list does not include the cell's synapses and gap junctions: they are child structures with numbers of their own.
To follow one of those, type its number.

## Follow a stretch of sections

Use it around a section that was just rebuilt, a damaged section, or the sections a class is assigned.

1. In **Sections**, type numbers and ranges, for example `240-260, 300`. The grey line under the box says how
   Viking read them.
2. Click **Apply**.

Leave **Sections** blank for the whole volume.

## See deletions

Clear **Hide deleted locations** and click **Apply**. Deleted rows show the time, the location number and the user.
Others' deletions appear only for sections you have viewed since the tab opened (see "What the list holds").

## The filter is kept

**Apply** and **Clear** save the filter in your Viking settings. It is the same for every volume, and it is kept when
Viking closes and when Viking updates. **Clear** puts back the defaults.

| Setting | Filter box | Default |
|---|---|---|
| `ReviewFeedHideOwnChanges` | **Hide my own changes** | off |
| `ReviewFeedHideDeleted` | **Hide deleted locations** | on |
| `ReviewFeedWatchedUsers` | **Watch users** | empty (everyone) |
| `ReviewFeedStructureOrLabel` | **Structure ID or label** | empty (every structure) |
| `ReviewFeedSections` | **Sections** | empty (whole volume) |

A filter set for one volume also applies when you open another. If the list is empty after you change volumes,
check the filter first.

## Troubleshooting

The orange line under the tab's heading shows why the list could not be loaded.

| Message or symptom | Cause | What to do |
|---|---|---|
| No **Review Changes** tab | Your session has no Review rights on this volume | Ask the volume's administrator ([Work alongside other annotators](work-alongside-other-annotators.md)) |
| `No matching sections in this volume for the section filter.` | **Sections** names sections this volume doesn't have (often a filter kept from another volume) | Change **Sections**, or click **Clear** |
| `Could not read "<text>" as a section or range.` (under **Sections**, in orange) | The box holds something other than numbers, ranges, commas and spaces | Fix it; **Apply** does nothing until it reads |
| `Range <from>-<to> is too large.` | The range covers too many section numbers | Use a smaller range |
| `The review feed could not load recent changes from the server ({reason}), so it shows only changes made since. Check the connection and press Apply to try again.` | The request for recent changes failed: the service refused your sign-in (the reason starts `HTTP 401`) or could not be reached | Check the connection and press **Apply**. For a refused sign-in, close and reopen the volume to sign in again. Still failing: report it ([Connect to a volume](connect-to-a-volume.md)); live changes from the sections you view still arrive |
| `Could not resolve the OData URL from the annotation endpoint ...` | The volume's annotation address has no `/Annotation/` part, so Viking can't find its OData service | Report it to the volume's operator |
| A card shows only the blue shape, no tissue | The image tiles for that spot were not loaded | The picture is tried again the next time the list reloads; open the card to see the tissue |
| A change you know was made does not appear | It was made on a section you are not viewing, after the list loaded | Click **Apply** |
| The list is empty | No location in the volume matches the filter | Click **Clear** |
