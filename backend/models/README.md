# models/ — Checkpoints dir (architectures live in `services/`)

> **Single source of truth:** `services/world_model/` (`lstm_model.py`,
> `transformer_model.py`, `gnn_model.py`, `model.py`).
> `models/world_models.py` is a **deprecated compat shim** that re-exports
> the legacy names (`LSTMDynamicsModel`, `TransformerDynamicsModel`,
> `MITREStageClassifier`) with an `input_dim` alias — new code must import
> from `services.world_model.*`. `training/models.py` is likewise legacy;
> prefer `services/` for all new work.

## Expected checkpoint files (`models/checkpoints/`)

Checkpoints are **not** committed (see `.gitignore`: `*.pt`, `*.pth`,
`*.bin`, `*.safetensors`). After training, this directory should contain:

```text
models/checkpoints/
├── lstm_dynamics.pt        # LSTMDynamicsModel state_dict
├── transformer_dynamics.pt # TransformerDynamicsModel state_dict
├── mitre_classifier.pt     # MITREStageClassifier state_dict
└── scaler.pkl              # feature scaler (pairs with state vector)
```

## Training

```bash
# All models (default: 50 epochs, batch 32, data in data/processed/)
python training/train.py --model all --epochs 50 --batch-size 32

# Single model
python training/train.py --model lstm --epochs 50
python training/train.py --model transformer --epochs 50
python training/train.py --model mitre --epochs 50

# Via entry points (pip install -e .)
netsentinel-train --model all
```

Training reads from `--data-dir` (default `data/processed/`); prepare it with
`scripts/preprocess.py` or `scripts/download_datasets.py`. Copy or move the
resulting `best_model_epoch_*.pt` files into `models/checkpoints/` under the
names above.
