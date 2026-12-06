# Media and maintenance scripts

Scripts that generate the site's figures, movies and data tables, and that help maintainers keep pages current.
Outputs go to GitHub Release assets, not git (see `CLAUDE.md`).

## Regenerate the Viking message list

`viking_error_strings.py` lists every message string in the Viking client code, with file and line. Run it after the
client changes and compare the output with `source/reference/viking-error-messages.md`:

```text
python media/scripts/viking_error_strings.py --root <Viking-Net4.8 checkout>/Clients > viking_error_strings.md
```

It needs only the Python standard library. `--root` is the `Clients` folder of a Viking-Net4.8 checkout; without it
the script uses its built-in default path. `--filter TEXT` keeps only rows containing that text (case-insensitive).

It lists every string passed to `MessageBox.Show`, `ErrorDialog.Show`, `ShowTransientStatus`, `SetStatus`,
`SetViewModelStatusMessage`, `LogAndShowOnce` and `StatusMessage =`, except inside `#if DEBUG`.
