---
page-kind: how-to
sources:
  - "Sam2Trainer:README.md (Run / Dev Container, Local version mirrors, Train / eval / infer, Validation)"
  - "Sam2Trainer:.cursor/skills/sam2trainer-startup/SKILL.md"
  - "Sam2Trainer:.cursor/rules/naming-conventions.mdc"
  - "Sam2Trainer:docker/run-cursor-dev.ps1"
  - "Sam2Trainer:scripts/WSL/sync_training_data.sh"
  - "Sam2Trainer:pyproject.toml (project.scripts)"
  - "Sam2Trainer:sam2_segmentation_trainer/config/em_finetune.yaml"
  - "Sam2Trainer:sam2_segmentation_trainer/evaluate.py (arguments)"
  - "Sam2Trainer:docs/validation_sets.md"
  - "Sam2Trainer:docs/model_manifest.md"
  - "Sam2Trainer:SegmentationServer/README.md (Model manifest and serving several models)"
  - "nornir:.cursor/skills/segmentation-training-export/SKILL.md"
---

# Train a segmentation model

Fine-tune SAM2 on a volume's traced annotations, check it against the last model, and hand it to a segmentation
server.

For operators with the {term}`Sam2Trainer` checkout, a GPU workstation and access to the training-data share. What the model
learns and how its scores are read: [How automatic segmentation works](../explanation/automatic-segmentation.md).
Every option is in the [Sam2Trainer README](https://github.com/jamesra/Sam2SegmentationTrainer/blob/master/README.md);
this page is the common path.

## Names first

A training **set** and a **model** have separate version numbers. Say which one you mean.

| Thing | Name | Example |
| --- | --- | --- |
| Training set | `v<SET>` or `v<SET>.<REVISION>` | set `v4`; `v4.1` is a re-export with the same rules |
| Run | `sam2_em_v<VERSION>` | `sam2_em_v7` |
| Model | `v<VERSION>.<EPOCH>`, epoch counted from 0 | model `v7.3`: run 7 after its fourth epoch |
| Validation set | `v<N>` (a frozen split) | validation set `v5` |

## 1. Export the training set

The training data is exported from the annotation database by Nornir's `ExportTrainingData` pipeline: crops of the
images, one mask per annotation, the circle file and the outlines linked across sections. A changed export recipe is a
new set number; a re-export with the same recipe is a revision. The procedure and flags are in Nornir's
[segmentation-training-export skill](https://github.com/jamesra/nornir/blob/dev/.cursor/skills/segmentation-training-export/SKILL.md)
and the pipeline's help (`Pipelines.xml`, `ExportTrainingData`).

Review the masks before training: [Review masks in the segmentation gallery](review-masks-in-the-segmentation-gallery.md).

## 2. Mirror the set to the training disk

On the WSL host, from the Sam2Trainer checkout. `-clone-from` hardlinks the previous set, so unchanged files take no
space, and carries the gallery's approve and reject lists over:

```bash
scripts/WSL/sync_training_data.sh -n -noselect -clone-from v3 v4
scripts/WSL/sync_training_data.sh -noselect -clone-from v3 v4
```

The first line only shows what would change. `-noselect` leaves `current` (what the gallery and a default run read)
where it is.

## 3. Start the trainer container

```powershell
& D:\src\git\Sam2Trainer\docker\run-cursor-dev.ps1 -Modality TEM
```

Use `-Modality SEM` for SEM data. The TEM and SEM trainers share ports, so only one runs at a time. Open a shell in the
container (`docker exec` or the editor's **Attach to Running Container**) for the next steps.

Check the GPU and the data:

```bash
python -c "import torch; print(torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else None)"
sam2-em-validate --json-report /outputs/validate.json
```

The training GPU is shared with the segmentation server and Viking. Check `nvidia-smi` first; when it is
oversubscribed, training slows from about 0.3 s to 20 s per step.

## 4. Start a new run

Start from the pretrained SAM2 weights (`-refresh`) under a new run name, and validate on a frozen split so the scores
compare with earlier models:

```bash
mkdir -p /outputs/sam2_em_v7
sam2-em-train -refresh training.run_name=sam2_em_v7 data.root=/data-local/v4 data.frozen_split=v5 >> /outputs/sam2_em_v7/train.log 2>&1 &
```

- The trainer writes no log file of its own: the redirect makes `train.log` (on the host,
  `D:\Docker\mounted-configs\sam2-trainer\<run>\train.log`; `-sem` for SEM). Started with `&`, the run outlives the
  shell; from outside the container use `docker exec -d sam2-trainer-cursor-dev-1 bash -c '...'` as in
  [Resume a run](run-training-and-serving-on-one-gpu.md#resume-a-run).
- It trains the volumes in `data.volumes` (RC1, RC2, RPC1 and RPC2). A volume folder not in that list is ignored; to
  add one, pass the whole list, for example `'data.volumes=[RC1,RC2,RPC1,RPC2,<volume>]'`. At startup the log names
  every exported volume it leaves out:
  `WARNING: <data.root> also holds exported volume(s) <names>, which are not in data.volumes and will not train`.
- A run trains until its validation stops improving (early stopping) or `training.num_epochs` is reached.
- Every 200 steps and every epoch it saves `last.pt`; the best epoch is `best_model.pt`.
- Run directory (checkpoints, `split.json`, TensorBoard events): `$SAM2_CHECKPOINT_ROOT/runs/<run>`.

## 5. Watch it

1. TensorBoard runs with the container: open `http://localhost:8060`. The goal metrics are under
   `val_subset/` (every epoch) and `val_full/` (every few epochs and at the end).
2. In `/outputs/<run>/train.log`, `saved best_model.pt` marks a new best epoch, and `early stopping at epoch N` or
   `Training complete` means it has finished.

To pause, send SIGINT to the trainer ([Pause a run](run-training-and-serving-on-one-gpu.md#pause-a-run)): it
finishes the step, writes `last.pt` and exits. To resume, run the same
command without `-refresh`, with the same `data.*` settings. A resume refuses a changed prompt layout; start a new run
for that.

## 6. Evaluate it

Score the best epoch and the model it should replace on the same split. An evaluation needs the GPU, so pause
training first.

```bash
sam2-em-eval --goal --checkpoint /storage4/Sam2Trainer/runs/sam2_em_v7/best_model.pt --split /storage4/Sam2Trainer/runs/sam2_em_v7/split.json --out /outputs/goal_v7
sam2-em-eval --goal --zero-shot --split /storage4/Sam2Trainer/runs/sam2_em_v7/split.json --out /outputs/goal_zero_shot
```

Read the `circle_annotator` family first: it is the family that selects checkpoints (Sam2Trainer
`card_scores.py`). A better model has higher core recall and
share at target, and no higher merge rate, spill or fragmentation. Merges outweigh edge accuracy. The measures are
defined in {ref}`what-accuracy-to-expect`.

Record the result, with its date, in Sam2Trainer `docs/status.md`.

## 7. Export it for the server

Training writes a server file after every epoch: `<run>/serve/serve_epoch<N>.pt`, with its manifest
`serve_epoch<N>.model.json` beside it. The manifest names the model, the training set it saw and the prompt encoding;
the server refuses to start with an encoding it does not implement.

1. Edit `<run>/model.json`: write in `description` what changed and what the model is for. Clients show it.
2. To export an epoch by hand, name the file for the model:

   ```bash
   sam2-em-export-serve --checkpoint /storage4/Sam2Trainer/runs/sam2_em_v7/best_model.pt --out /path/to/v7.3.pt
   ```

3. Copy the `.pt` and its `.model.json` together.

## 8. Serve it

Add the model as its own segmentation server, beside the current one:

```powershell
stack.ps1 viking-segmentation model v7 v7/v7.3.pt
```

Each model runs in its own container under its own host name. Annotators choose it in Viking's **Annotation >
Select Segmentation Service…**, which lists each service's model. Details:
[Segmentation deployment](../reference/viking/server/deployment/segmentation.rst).

## Troubleshooting

| Symptom | Cause | What to do |
| --- | --- | --- |
| `set SAM2_MODALITY via TEM.env or SEM.env (pass --env-file <Modality>.env)` when Compose starts | The container was started without a modality (for example by **Reopen in Container**). | Start it with `run-cursor-dev.ps1 -Modality TEM` and attach to it. |
| `cannot resume ...: its config.yaml trains a different prompt layout` | A run keeps the prompt layout it started with. | Start a new run with `-refresh` and a new `training.run_name`. |
| Training steps take tens of seconds | The GPU is shared and oversubscribed. | Check `nvidia-smi`; pause other GPU work. |
| `circle_annotations.json is missing or empty for [...]` | Circle prompts need the set's circle file for every volume. | Re-export those volumes. `data.require_circle_file=false` trains without circles, which changes the prompt mix. |
| The server will not start with the new model | Its manifest names a prompt encoding the server does not implement. | Update the server image, or serve a model with a supported encoding. |
