---
page-kind: how-to
sources:
  - "viking-net48:Clients/Viking.UI.WPF/Controls/SegmentationServiceSelectionControl.xaml at c5829f385"
  - "viking-net48:Clients/Viking/WebAnnotation/SegmentationServiceHealth.cs at 1a5191e21"
  - Viking-Net4.8:Clients/Viking.UI.WPF/Controls/SegmentationServiceSelectionControl.xaml
  - Viking-Net4.8:Clients/Viking.UI.WPF/SegmentationServiceSelectionWindow.xaml
  - Viking-Net4.8:Clients/Viking.UI.WPF/SegmentationServiceSelectionWindow.xaml.cs
  - Viking-Net4.8:Clients/Viking.UI.WPF/ViewModels/SegmentationServiceSelectionViewModel.cs
  - Viking-Net4.8:Clients/Viking.UI.WPF/Models/SegmentationServiceInfo.cs (ModelSummary, LoadSummary, tooltips, PreferenceScore)
  - Viking-Net4.8:Clients/Viking.UI.WPF/LoginWindow.xaml.cs (PrepareSegmentationStageAsync, AutoCompleteSegmentationForLaunchAsync)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs (OnSelectSegmentationService)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationStatusChips.cs (DescribeSegmentation, OnChipClicked)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/SegmentationServiceSession.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/SegmentationServiceHealth.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/Segmentation/SegmentationRpcErrors.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/Global.cs (HasValidSegmentationServiceUrl)
  - Viking-Net4.8:Clients/WCFTokenInjector/BearerTokenUtils.cs (RetrieveUserAccessibleSegmentationServices)
---

# Choose a segmentation service and model in Viking

How to pick the segmentation server Viking sends circles and paint to, see which model it runs and how busy it is,
and switch to another one mid-session.

A segmentation service is a server running a {term}`SAM2` model that proposes cell outlines
([Get and accept a segmentation proposal](get-and-accept-a-segmentation-proposal.md)). Each service runs one model. Different models give different
outlines from the same circle, so the model you choose decides the outlines you accept into the database
([Automatic segmentation](../explanation/automatic-segmentation.md)). Segmentation is optional: Viking traces without
it. Under its title the dialog says: "Optional: a segmentation service outlines cells for you. Choose None to view and
annotate by hand."

## Open the dialog

- **At sign-in:** after you choose a volume, Viking shows **Select Segmentation Service**.
- **During a session:** click **Seg** on the status bar under the image (it reads **Seg Off**, **Seg Ready**,
  **Seg Busy**, **Seg Processing** or **Seg Error**), or choose **Annotation > Select Segmentation Service…**.

The dialog lists the services your account may use. Your volume's administrator grants them
([Let someone use a segmentation service](manage-users-and-permissions.md)).

When Viking starts from a launch link, it skips the dialog: it uses your last service, or the only one you may
use, or none.

## Choose a service

1. Wait while the dialog shows `Loading segmentation services...`, then `Checking which segmentation servers are up…`.
2. Read the list under **Available Services: name, model, load (preferred first)**. Each row has three columns:

   | Column | Example | Meaning |
   | --- | --- | --- |
   | Name | the service's name | As registered with Identity. |
   | Model | `v5.3 · set v3` | The model the server says it runs, and its training set. Point at it for the model id and description. |
   | Load | `idle · 850 ms/request`, `busy · 2 running, 1 queued` | Requests running and waiting now, and the recent time per request. Point at it for the round-trip time, server version and cache. |

   The columns refresh about once a second while the dialog is open. Rows do not move after the first check.
3. The service at the top is the least busy one that answered. Viking selects it, unless the service you used last
   is up, in which case that one stays selected.
4. Click a row to select another service, then click **Select** (or double-click the row).

Offline services are grey and cannot be selected; their **Load** column reads `offline`. Viking checks them again
every few seconds and enables them when they answer. The line above the buttons says how many are reachable and
offline.

**Recent Services**, on the right, lists the addresses of services you used before; select one there to use it again.

**None** opens the volume with segmentation off (**Seg Off**). **Back** at sign-in returns to the volume list;
during a session it closes the dialog and keeps the current service.

## Which model to choose

The model name is `v<run>.<epoch>`, and `set` is the training data
([Automatic segmentation](../explanation/automatic-segmentation.md), section on model names). Use the model your lab
has agreed on for the volume, so that outlines in one cell or one study come from the same model. If a cell's
outlines will be measured, record the model in the cell's notes.

`unknown model` means the server is an older build that does not report its model.

## Enter a service address by hand

Use this only when your administrator gives you an address, or when the list cannot load.

1. Expand **Advanced: Enter Segmentation Service Endpoint Manually**.
2. Type the address in **Endpoint:**, as `https://<host>:<port>` or `<host>:<port>`.
3. Click **Select**.

An address typed here wins over the row selected in the list. Clear the box to use the list again.

**Selected Endpoint:** shows the address that **Select** will use; the copy button next to it puts it on the
clipboard, for a bug report.

## Change the service during a session

1. Click **Seg** on the status bar.
2. Choose another service, or **None**, as above.

Viking forgets the previous server's images and, if AutoPoly is on, asks the new server for proposals for the circles
in view. Viking remembers your choice for the next sign-in.

When the current service has failed, the dialog opens with a red line at the top:
`The current segmentation service is not working: <reason>`. Pick a service that is up.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `You are not signed in, so Viking cannot list the segmentation services. Restart Viking and log in, or type a service address under "Advanced: Enter Segmentation Service Endpoint Manually".` or `A signed-in bearer token is required to list segmentation services.` (from **Seg**) | Viking has no sign-in token for this session. | Restart Viking and sign in, or type a service address ([Viking error messages](../reference/viking-error-messages.md#segmentation)). |
| `No segmentation services available. Use manual entry or recent services.` | Your account may use no segmentation service. | Ask the volume's administrator for access. |
| `Segmentation service list unavailable. Use manual entry or recent services.` or `Cannot load segmentation services from server. Use manual entry or recent services.` | Viking could not get the list from the server. | Choose from **Recent Services**, type an address you were given, or pick **None** ([Viking error messages](../reference/viking-error-messages.md#login-and-volumes)). |
| Every row is grey, `offline` | The servers did not answer from your computer. | Check your network; choose **None** and trace without segmentation. |
| Status bar **Seg Error**, with the status text `Segmentation service error: <reason>. Click Seg in the status bar to change or clear the service.` | The last request failed. Point at **Seg** for the reason. | Click **Seg** and choose another service, or try again. |
| `Your last service, <address>, is not listed by Identity (retired?). Pick another, or type it under "Advanced" to use it anyway.` | The service you used last was removed from Identity, usually because it was retired. Viking does not preselect it. | Pick a listed service. |
| `the segmentation service <name> didn't answer; ask the operator to check the proxy route for <name>` | The service could not be reached. | Pick another service, and tell the operator the name ([Where a segmentation request goes](../explanation/where-a-segmentation-request-goes.md)). |
| `the name <name> doesn't resolve; ask the operator to check its DNS record` | The service's name has no DNS record, often a retired service. | Pick another service, and tell the operator the name. |
| `the segmentation request timed out; try again` | The server gave up waiting for image tiles. | Try again; pick a less busy service. |
| `the segmentation server is busy or the request was over a limit; try again in a moment` | The server is at its limit. | Wait, or pick a less busy service. |
| `the segmentation server is serving a different model than this request was built for; try again` | The server's model changed while you worked. | Try again. |
| `the segmentation server cannot do this request: <server detail>` | The server cannot read this volume or section (for example, a section with no images). | Try another section; if it repeats, report the server detail ([Segmentation server error messages](../reference/segmentation-server-error-messages.md)). |
| `No segmentation service is selected.` | **Seg Off**. | Click **Seg** and choose a service. |
