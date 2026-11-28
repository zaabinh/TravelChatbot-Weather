"""Model bundle save/load with sha256 verification. Load only from a local trusted directory (joblib = pickle)."""
import hashlib
import json
import platform
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import joblib
import sklearn

from .features import FEATURE_COLUMNS, Climatology
from .schema import TARGETS, UNITS


class ArtifactError(Exception):
    pass


@dataclass
class Bundle:
    models: dict
    climatology: Climatology
    manifest: dict


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save_bundle(out_dir, models, climatology, manifest_extra) -> dict:
    """manifest_extra may carry `algorithms` / `params` ({target: ...}); other keys are copied verbatim."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    extra = dict(manifest_extra)
    algos, params = extra.pop("algorithms", {}), extra.pop("params", {})
    targets, files = {}, {}
    for t in TARGETS:
        f = f"model_{t}.joblib"
        joblib.dump(models[t], out / f)
        files[f] = _sha(out / f)
        targets[t] = {"file": f, "sha256": files[f], "unit": UNITS[t],
                      "algorithm": algos.get(t, type(models[t]).__name__), "params": params.get(t, {})}
    joblib.dump(climatology, out / "climatology.joblib")
    files["climatology.joblib"] = _sha(out / "climatology.joblib")
    manifest = {"model_version": out.name, "created_at": datetime.now(timezone.utc).isoformat(),
                "python_version": platform.python_version(), "sklearn_version": sklearn.__version__,
                "feature_columns": FEATURE_COLUMNS, "targets": targets, "files": files, **extra}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    return manifest


def load_bundle(dir_) -> Bundle:
    d = Path(dir_)
    try:
        manifest = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise ArtifactError(f"cannot read manifest in {d}: {e}") from e
    if manifest.get("feature_columns") != FEATURE_COLUMNS:
        raise ArtifactError("manifest feature_columns do not match weather_ml.features.FEATURE_COLUMNS")
    if any(t not in manifest.get("targets", {}) for t in TARGETS):
        raise ArtifactError("bundle is missing targets")
    for f, digest in manifest.get("files", {}).items():
        p = d / f
        if not p.is_file() or _sha(p) != digest:
            raise ArtifactError(f"missing or corrupt file: {f}")
    models = {t: joblib.load(d / manifest["targets"][t]["file"]) for t in TARGETS}
    return Bundle(models, joblib.load(d / "climatology.joblib"), manifest)
