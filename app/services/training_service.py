from datetime import datetime, timedelta
from importlib import import_module, metadata
import importlib.util
import json
import os
from pathlib import Path
import platform
from typing import List, Optional

from app.models.training import TrainingConfig, TrainingMetrics, TrainingStatus


class TrainingService:
    def __init__(self) -> None:
        self.base_dir = Path(os.getenv("TRAINING_LOG_DIR", Path.cwd()))

    def get_config(self) -> TrainingConfig:
        return TrainingConfig(
            project_name="qlora-news-summarizer",
            base_model="deepseek-ai/deepseek-coder-33b-instruct",
            dataset="local/coding-expert-2026",
            batch_size=1,
            gradient_accumulation_steps=16,
            learning_rate=2e-4,
            lora_r=64,
            lora_alpha=128,
            lora_dropout=0.05,
            precision="bf16",
            max_steps=2000,
            warmup_steps=100,
            tools=[
                "transformers",
                "peft",
                "bitsandbytes",
                "accelerate",
                "datasets",
                "trl",
                "safetensors",
                "sentencepiece",
                "protobuf",
                "evaluate",
                "wandb",
                "tensorboard",
            ],
        )

    def get_metrics(self) -> List[TrainingMetrics]:
        return [
            TrainingMetrics(
                step=1500,
                loss=1.92,
                lr=1.2e-4,
                throughput=128.5,
                tokens_per_sec=2450.0,
                eval_loss=1.88,
                eval_perplexity=6.55,
            ),
            TrainingMetrics(
                step=1600,
                loss=1.84,
                lr=1.15e-4,
                throughput=130.2,
                tokens_per_sec=2488.0,
                eval_loss=1.79,
                eval_perplexity=5.99,
            ),
        ]

    def get_status(self) -> TrainingStatus:
        live = self._load_live_status()
        if live:
            return live

        now = datetime.utcnow()
        started = now - timedelta(hours=3, minutes=12)
        config = self.get_config()
        current_step = 1632
        progress = current_step / config.max_steps
        return TrainingStatus(
            status="running",
            progress=progress,
            started_at=started,
            updated_at=now,
            eta_minutes=54,
            current_step=current_step,
            max_steps=config.max_steps,
            metrics=self.get_metrics(),
        )

    def get_data_source(self) -> dict:
        info = self._discover_data_source()
        if not info:
            return {
                "type": "none",
                "path": str(self.base_dir),
                "message": "No training logs found in workspace",
            }
        return info

    def get_dependencies(self) -> List[dict]:
        deps = [
            ("transformers", "Model backbone & tokenizer"),
            ("peft", "LoRA/QLoRA adapters"),
            ("bitsandbytes", "4-bit quantization"),
            ("accelerate", "Training orchestration"),
            ("datasets", "Dataset loading"),
            ("trl", "SFT/RLHF utilities"),
            ("safetensors", "Safe weight serialization"),
            ("sentencepiece", "Tokenizer for Llama/Mistral"),
            ("protobuf", "Model config serialization"),
            ("evaluate", "Evaluation metrics"),
            ("wandb", "Experiment tracking"),
            ("tensorboard", "Training logs"),
        ]
        result = []
        for name, purpose in deps:
            try:
                version = metadata.version(name)
            except metadata.PackageNotFoundError:
                version = "not installed"
            result.append({"name": name, "version": version, "purpose": purpose})
        return result

    def get_dependency_checks(self) -> List[dict]:
        checks = []
        for dep in self.get_dependencies():
            name = dep["name"]
            ok = True
            detail = "ok"
            try:
                if name == "bitsandbytes":
                    if platform.system() != "Linux":
                        ok = False
                        detail = "bitsandbytes GPU kernels not supported on this OS"
                elif name == "safetensors":
                    ok = importlib.util.find_spec("safetensors.torch") is not None
                    if not ok:
                        detail = "safetensors.torch not available"
                elif name == "protobuf":
                    ok = importlib.util.find_spec("google.protobuf") is not None
                    if not ok:
                        detail = "google.protobuf not available"
                else:
                    ok = importlib.util.find_spec(name) is not None
                    if not ok:
                        detail = f"{name} not available"
            except Exception as exc:  # pragma: no cover - runtime check
                ok = False
                detail = str(exc)

            checks.append(
                {
                    "name": name,
                    "version": dep["version"],
                    "purpose": dep["purpose"],
                    "ok": ok,
                    "detail": detail,
                }
            )
        return checks

    def get_tracking(self) -> dict:
        project = os.getenv("WANDB_PROJECT", "qlora-training")
        entity = os.getenv("WANDB_ENTITY", "")
        run_id = os.getenv("WANDB_RUN_ID", "")
        base_url = os.getenv("WANDB_BASE_URL", "https://wandb.ai")
        run_url = ""
        if entity and project and run_id:
            run_url = f"{base_url}/{entity}/{project}/runs/{run_id}"

        return {
            "provider": "Weights & Biases",
            "project": project,
            "entity": entity or "(set WANDB_ENTITY)",
            "run_id": run_id or "(set WANDB_RUN_ID)",
            "run_url": run_url or "(set WANDB_ENTITY, WANDB_PROJECT, WANDB_RUN_ID)",
        }

    def get_adapter_policy(self) -> dict:
        adapters_dir = Path(
            os.getenv(
                "ADAPTERS_DIR",
                os.path.join("outputs", "qlora-deepseek-33b", "adapters"),
            )
        )
        active = os.getenv("ACTIVE_ADAPTER", "") or self._read_active_adapter()

        adapters = []
        if adapters_dir.exists():
            for item in adapters_dir.iterdir():
                if item.is_dir():
                    adapters.append(
                        {
                            "name": item.name,
                            "path": str(item),
                            "updated_at": datetime.utcfromtimestamp(item.stat().st_mtime),
                        }
                    )

        adapters.sort(key=lambda x: x["updated_at"], reverse=True)
        latest = adapters[0]["name"] if adapters else ""
        chosen = active or latest or "default"

        return {
            "active_adapter": chosen,
            "active_source": "env" if active else ("latest" if latest else "default"),
            "adapters_dir": str(adapters_dir),
            "available": adapters,
            "note": "Gunakan ACTIVE_ADAPTER untuk memilih adapter lama/baru tanpa menghapus yang lain.",
        }

    def set_active_adapter(self, name: str) -> dict:
        adapters_dir = Path(
            os.getenv(
                "ADAPTERS_DIR",
                os.path.join("outputs", "qlora-deepseek-33b", "adapters"),
            )
        )
        name = name.strip()
        if not name:
            return {"ok": False, "message": "Adapter name tidak boleh kosong."}

        if name != "default":
            target = adapters_dir / name
            if not target.exists():
                return {"ok": False, "message": "Adapter tidak ditemukan."}

        state_path = self._adapter_state_path()
        state_path.parent.mkdir(parents=True, exist_ok=True)
        state_path.write_text(name, encoding="utf-8")
        return {"ok": True, "message": "Adapter aktif diperbarui.", "active": name}

    def _adapter_state_path(self) -> Path:
        base_dir = Path(
            os.getenv(
                "ADAPTERS_DIR",
                os.path.join("outputs", "qlora-deepseek-33b", "adapters"),
            )
        ).parent
        return base_dir / "active_adapter.txt"

    def _read_active_adapter(self) -> str:
        state_path = self._adapter_state_path()
        if state_path.exists():
            try:
                return state_path.read_text(encoding="utf-8").strip()
            except Exception:
                return ""
        return ""

    def _discover_data_source(self) -> Optional[dict]:
        patterns = [
            "wandb-summary.json",
            "wandb-history.jsonl",
            "trainer_state.json",
            "metrics.jsonl",
            "metrics.json",
            "metrics.csv",
            "*.tfevents.*",
        ]
        matches = []
        for pattern in patterns:
            for path in self.base_dir.rglob(pattern):
                if ".venv" in path.parts:
                    continue
                matches.append(path)

        if not matches:
            return None

        preferred = [
            "wandb-history.jsonl",
            "wandb-summary.json",
            "trainer_state.json",
            "metrics.jsonl",
            "metrics.json",
            "metrics.csv",
            ".tfevents.",
        ]
        for key in preferred:
            for path in matches:
                if key in path.name:
                    return {
                        "type": self._source_type(path.name),
                        "path": str(path),
                        "message": "Using discovered training logs",
                    }

        path = matches[0]
        return {
            "type": self._source_type(path.name),
            "path": str(path),
            "message": "Using discovered training logs",
        }

    def _source_type(self, filename: str) -> str:
        if "wandb" in filename:
            return "wandb"
        if "tfevents" in filename:
            return "tensorboard"
        if "trainer_state" in filename:
            return "trainer_state"
        if filename.endswith(".csv"):
            return "csv"
        if filename.endswith(".jsonl"):
            return "jsonl"
        if filename.endswith(".json"):
            return "json"
        return "unknown"

    def _load_live_status(self) -> Optional[TrainingStatus]:
        metrics = self._load_live_metrics()
        if not metrics:
            return None

        now = datetime.utcnow()
        current_step = metrics[-1].step
        max_steps = self._infer_max_steps() or max(current_step, 1)
        progress = min(current_step / max_steps, 1.0)
        status = "running" if current_step < max_steps else "finished"

        return TrainingStatus(
            status=status,
            progress=progress,
            started_at=now - timedelta(hours=1),
            updated_at=now,
            eta_minutes=max(int((1 - progress) * 60), 0),
            current_step=current_step,
            max_steps=max_steps,
            metrics=metrics[-10:],
        )

    def _infer_max_steps(self) -> Optional[int]:
        for path in self.base_dir.rglob("wandb-summary.json"):
            if ".venv" in path.parts:
                continue
            try:
                summary = json.loads(path.read_text())
                for key in [
                    "train/max_steps",
                    "trainer/max_steps",
                    "max_steps",
                    "max_steps/",
                ]:
                    value = summary.get(key)
                    if isinstance(value, (int, float)):
                        return int(value)
            except Exception:
                continue
        return None

    def _load_live_metrics(self) -> List[TrainingMetrics]:
        loaders = [
            self._load_from_wandb,
            self._load_from_trainer_state,
            self._load_from_metrics_files,
            self._load_from_tensorboard,
        ]
        for loader in loaders:
            metrics = loader()
            if metrics:
                return metrics
        return []

    def _load_from_wandb(self) -> List[TrainingMetrics]:
        for path in self.base_dir.rglob("wandb-history.jsonl"):
            if ".venv" in path.parts:
                continue
            try:
                lines = path.read_text().splitlines()
            except Exception:
                continue

            rows = []
            for line in lines[-200:]:
                try:
                    rows.append(json.loads(line))
                except Exception:
                    continue

            return self._rows_to_metrics(rows)
        return []

    def _load_from_trainer_state(self) -> List[TrainingMetrics]:
        for path in self.base_dir.rglob("trainer_state.json"):
            if ".venv" in path.parts:
                continue
            try:
                data = json.loads(path.read_text())
                rows = data.get("log_history", [])
                return self._rows_to_metrics(rows)
            except Exception:
                continue
        return []

    def _load_from_metrics_files(self) -> List[TrainingMetrics]:
        for path in self.base_dir.rglob("metrics.jsonl"):
            if ".venv" in path.parts:
                continue
            try:
                rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
                return self._rows_to_metrics(rows)
            except Exception:
                continue

        for path in self.base_dir.rglob("metrics.json"):
            if ".venv" in path.parts:
                continue
            try:
                rows = json.loads(path.read_text())
                if isinstance(rows, dict):
                    rows = rows.get("metrics", [])
                return self._rows_to_metrics(rows)
            except Exception:
                continue

        for path in self.base_dir.rglob("metrics.csv"):
            if ".venv" in path.parts:
                continue
            try:
                lines = path.read_text().splitlines()
            except Exception:
                continue

            if not lines:
                continue

            header = [h.strip() for h in lines[0].split(",")]
            rows = []
            for line in lines[1:]:
                values = [v.strip() for v in line.split(",")]
                row = {header[i]: values[i] for i in range(min(len(header), len(values)))}
                rows.append(row)
            return self._rows_to_metrics(rows)
        return []

    def _load_from_tensorboard(self) -> List[TrainingMetrics]:
        if importlib.util.find_spec("tensorboard") is None:
            return []

        try:
            event_accumulator = import_module(
                "tensorboard.backend.event_processing.event_accumulator"
            )
        except Exception:
            return []

        event_files = [
            p
            for p in self.base_dir.rglob("*.tfevents.*")
            if ".venv" not in p.parts
        ]
        if not event_files:
            return []

        latest = max(event_files, key=lambda p: p.stat().st_mtime)
        try:
            acc = event_accumulator.EventAccumulator(str(latest))
            acc.Reload()
        except Exception:
            return []

        tags = acc.Tags().get("scalars", [])
        tag_map = {
            "loss": ["train/loss", "loss", "training/loss"],
            "eval_loss": ["eval/loss", "evaluation/loss", "eval_loss"],
            "lr": ["train/learning_rate", "learning_rate", "lr"],
            "throughput": ["train/throughput", "throughput"],
            "tokens_per_sec": ["train/tokens_per_sec", "tokens_per_second", "tokens/s"],
        }

        def last_scalar(keys: List[str]) -> Optional[float]:
            for key in keys:
                if key in tags:
                    items = acc.Scalars(key)
                    if items:
                        return float(items[-1].value)
            return None

        loss = last_scalar(tag_map["loss"]) or 0.0
        eval_loss = last_scalar(tag_map["eval_loss"]) or 0.0
        lr = last_scalar(tag_map["lr"]) or 0.0
        throughput = last_scalar(tag_map["throughput"]) or 0.0
        tokens_per_sec = last_scalar(tag_map["tokens_per_sec"]) or 0.0

        step = 0
        for key in tag_map["loss"]:
            if key in tags:
                items = acc.Scalars(key)
                if items:
                    step = int(items[-1].step)
                break

        return [
            TrainingMetrics(
                step=step,
                loss=loss,
                lr=lr,
                throughput=throughput,
                tokens_per_sec=tokens_per_sec,
                eval_loss=eval_loss,
                eval_perplexity=0.0,
            )
        ]

    def _rows_to_metrics(self, rows: List[dict]) -> List[TrainingMetrics]:
        metrics = []
        for row in rows:
            step = self._get_number(row, ["step", "_step", "global_step", "train_step"]) or 0
            loss = self._get_number(row, ["loss", "train/loss", "training_loss"]) or 0.0
            lr = self._get_number(row, ["learning_rate", "lr", "train/learning_rate"]) or 0.0
            throughput = self._get_number(row, ["throughput", "train/throughput"]) or 0.0
            tokens = self._get_number(row, ["tokens_per_sec", "tokens/s", "tokens_per_second"]) or 0.0
            eval_loss = self._get_number(row, ["eval_loss", "eval/loss", "evaluation_loss"]) or 0.0
            eval_ppl = self._get_number(row, ["eval_perplexity", "eval/ppl"]) or 0.0
            metrics.append(
                TrainingMetrics(
                    step=int(step),
                    loss=float(loss),
                    lr=float(lr),
                    throughput=float(throughput),
                    tokens_per_sec=float(tokens),
                    eval_loss=float(eval_loss),
                    eval_perplexity=float(eval_ppl),
                )
            )
        return metrics

    def _get_number(self, row: dict, keys: List[str]) -> Optional[float]:
        for key in keys:
            if key in row and row[key] not in (None, ""):
                try:
                    return float(row[key])
                except Exception:
                    continue
        return None
