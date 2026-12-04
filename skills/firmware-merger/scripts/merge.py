"""S6: merge an STM32F103ZE BootLoader and APP1 into a verified image."""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
from uuid import uuid4

from jsonschema import Draft202012Validator

SKILL = Path(__file__).resolve().parents[1]
ROOT = SKILL.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from firmware_merge import APP_SIZE, BOOT_SIZE, FLASH, merge
sys.path.insert(0, str(ROOT / "skills/build/scripts"))
from analysis import load_layered_config


class ConfigError(ValueError):
    pass


def read_object(path):
    try:
        value = json.loads(path.read_text(encoding="utf-8-sig"))
    except (ValueError, OSError) as exc:
        raise ConfigError(f"{path}: {exc}") from exc
    if not isinstance(value, dict):
        raise ConfigError(f"{path}: expected a JSON object")
    return value


def validate(value, schema):
    validator = Draft202012Validator(read_object(SKILL / "schemas" / schema))
    error = next(validator.iter_errors(value), None)
    if error:
        raise ConfigError(f"{schema} {error.json_path}: {error.message}")


def write_json(path, value):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        tmp = Path(stream.name)
    try:
        tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


@contextmanager
def exclusive(target):
    # Keep the inode stable. The OS releases the lock even if the process dies.
    with (target / ".s6.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise ConfigError(f"S6 lock unavailable: {target}") from exc
        yield


def set_state(target, status, **fields):
    result = dict(status=status, merged_path=None, merged_base_address=None,
                  merged_size=None, merged_sha256=None, manifest_path=None, error=None)
    result.update(fields)
    validate(result, "output.schema.json")
    path = target / "state.json"
    state = read_object(path) if path.exists() else {}
    state["firmware"] = result
    write_json(path, state)


def build_bin(target):
    build = read_object(target / "state.json").get("s7b")
    validate(build, "build_input.schema.json")
    return (target / build["bin_path"]).resolve()


def record(path, data, address, target):
    name = path.relative_to(target) if path.is_relative_to(target) else path
    return dict(path=name.as_posix(), size=len(data), address=address,
                sha256=hashlib.sha256(data).hexdigest())


def execute(config, boot, app):
    project = config.parent
    target = project / "App"
    if not target.is_dir():
        raise ConfigError(f"Missing App target: {target}")
    with exclusive(target):
        output = None
        try:
            set_state(target, "running")
            try:
                read_object(config)
                cfg, _ = load_layered_config(config)
            except (OSError, ValueError, TypeError) as exc:
                raise ConfigError(str(exc)) from exc
            validate(cfg, "input.schema.json")
            if (boot is None) != (app is None):
                raise ConfigError("--boot and --app must be supplied together")
            mode = "explicit" if boot is not None else "s7b"
            if mode == "explicit":
                boot, app = (project / boot).resolve(), (project / app).resolve()
            else:
                boot, app = build_bin(project / "BootLoader"), build_bin(target)
            for role, path in (("Boot", boot), ("APP1", app)):
                if path.suffix.lower() != ".bin" or not path.is_file():
                    raise ValueError(f"{role}: expected a BIN file at {path}")
            if boot.samefile(app):
                raise ValueError("Boot and APP1 must be distinct files")
            parent = (target / cfg.get("output_dir", "outputs") / "s6").resolve()
            if not parent.is_relative_to(target):
                raise ConfigError("output_dir must be inside App")
            run = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ-") + uuid4().hex[:12]
            directory = parent / run
            directory.mkdir(parents=True)
            output = directory
            image = directory / "merge.bin"
            merge(boot, app, image)
            first, second, data = boot.read_bytes(), app.read_bytes(), image.read_bytes()
            if len(first) > BOOT_SIZE or len(second) > APP_SIZE or data != first.ljust(BOOT_SIZE, b"\xff") + second:
                raise ValueError("Read-back differs from Boot, erased padding or APP1")
            merged = record(image, data, FLASH, target)
            manifest = dict(run_id=run, platform=cfg["platform"], layout="stm32f103ze-boot16-app1-230-v1",
                            source=mode, boot=record(boot, first, FLASH, target),
                            app1=record(app, second, FLASH + BOOT_SIZE, target), output=merged,
                            padding=dict(start=len(first), end_exclusive=BOOT_SIZE, value=255))
            validate(manifest, "merge_manifest.schema.json")
            info = directory / "merge_manifest.json"
            write_json(info, manifest)
            set_state(target, "done", merged_path=merged["path"], merged_size=len(data),
                      merged_base_address=FLASH, merged_sha256=merged["sha256"],
                      manifest_path=info.relative_to(target).as_posix())
            return image
        except (OSError, ValueError) as exc:
            if output is not None:
                for name in ("merge.bin", "merge_manifest.json"):
                    (output / name).unlink(missing_ok=True)
                output.rmdir()
            set_state(target, "failed", error=str(exc))
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--boot", type=Path)
    parser.add_argument("--app", type=Path)
    args = parser.parse_args()
    try:
        print(execute(args.config.resolve(), args.boot, args.app))
    except (ValueError, OSError) as exc:
        print(f"S6: {exc}", file=sys.stderr)
        return 2 if isinstance(exc, ConfigError) else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
