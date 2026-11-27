"""Locate the D-drive eitan-hb engine and run its supported entry points."""
from __future__ import annotations

import argparse
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.error import URLError
from urllib.request import urlopen
from uuid import uuid4

SKILL = Path(__file__).resolve().parents[1]
BASE_PYTHON = Path("D:/DevTools/Python312/python.exe")
BASE_URL = "http://127.0.0.1:8766"
ENGINE_FILES = ("server.py", "tools/manage.py", "tools/report_cli.py",
                "tools/project_policy.py", "project-policy.json")
RUNTIME_FILES = (".venv/Scripts/python.exe", "runtime/node.exe",
                 "runtime/chromium/chrome.exe", "runtime/ffmpeg.exe",
                 "runtime/ffprobe.exe", "runtime/huashu-motion/cli/om.js")


def service_base_url() -> str:
    raw = os.environ.get("EITAN_HB_PORT", "8766")
    if not raw.isascii() or not raw.isdigit() or not 1 <= int(raw) <= 65535:
        raise ValueError("EITAN_HB_PORT must be an integer from 1 through 65535.")
    return f"http://127.0.0.1:{int(raw)}"


def validate_engine(value: str | Path) -> Path:
    candidate = Path(value).expanduser()
    if not candidate.is_absolute():
        raise ValueError(f"Engine path must be absolute: {value}")
    root = candidate.resolve(strict=True)
    if root.drive.upper() != "D:" or not root.is_dir():
        raise ValueError(f"Engine must resolve to a D-drive directory: {root}")
    missing = [name for name in ENGINE_FILES if not (root / name).is_file()]
    if missing:
        raise ValueError("Engine files missing: " + ", ".join(missing))
    for name in (*ENGINE_FILES, *RUNTIME_FILES):
        target = (root / name).resolve()
        if target.drive.upper() != "D:" or not target.is_relative_to(root):
            raise ValueError(f"Engine file leaves its installation: {target}")
    return root


def engine_root(explicit: str | None) -> Path:
    # An explicit selection must never silently execute a different engine.
    value = explicit if explicit is not None else os.environ.get("EITAN_HB_ROOT")
    if value is not None:
        if not value.strip():
            raise ValueError("The explicitly selected engine path is empty.")
        return validate_engine(value)
    candidates = []
    config = SKILL / "runtime.json"
    if config.is_file():
        try:
            value = json.loads(config.read_text(encoding="utf-8-sig")).get("engine_root")
            if value:
                candidates.append(value)
        except (OSError, ValueError, TypeError, AttributeError):
            pass
    candidates.extend(str(parent) for parent in SKILL.parents
                      if (parent / "server.py").is_file()
                      and (parent / "tools/report_cli.py").is_file())
    candidates.extend(("D:/Programs/eitan-hb", "D:/AI\u9879\u76ee/Pptskill"))
    failures = []
    seen = set()
    for value in candidates:
        if str(value).casefold() in seen:
            continue
        seen.add(str(value).casefold())
        try:
            return validate_engine(value)
        except (OSError, ValueError) as exc:
            failures.append(str(exc))
    raise ValueError("No local engine found. Install the companion engine on D:, then use "
                     "--engine-root <directory> bind. Checked: " + "; ".join(failures))


def bind(root: Path) -> dict:
    root = validate_engine(root)
    target = SKILL / "runtime.json"
    resolved = target.resolve()
    if SKILL.drive.upper() != "D:" or resolved.drive.upper() != "D:" or not resolved.is_relative_to(SKILL):
        raise ValueError("Binding may only write runtime.json inside this D-drive Skill.")
    config = {}
    if target.is_file():
        config = json.loads(target.read_text(encoding="utf-8-sig"))
        if not isinstance(config, dict):
            raise ValueError("runtime.json must contain a JSON object.")
    config["engine_root"] = str(root)
    target.write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"skill": "eitan-hb", "status": "bound", "engine_root": str(root),
            "configuration": str(target)}


def environment(root: Path, task: str) -> dict[str, str]:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", task):
        raise ValueError("任务 ID 只支持字母、数字、点、连字符与下划线，长度不超过64。")
    folder = (root / ".task_tmp" / task / "skill-bootstrap").resolve()
    if not folder.is_relative_to(root) or folder.drive.upper() != "D:":
        raise ValueError("任务目录越界")
    folder.mkdir(parents=True, exist_ok=True)
    purpose = folder / "PURPOSE.json"
    if not purpose.exists():
        purpose.write_text(json.dumps({"purpose": "eitan-hb bootstrap and subprocess caches",
                                      "task": task}, ensure_ascii=False), encoding="utf-8")
    env = os.environ.copy()
    for name in ("PYTHONHOME", "PYTHONPATH", "PYTHONUSERBASE", "VIRTUAL_ENV",
                 "CODEX_HOME", "CODEX_THREAD_ID", "NODE_OPTIONS", "NODE_PATH"):
        env.pop(name, None)
    for name in ("TEMP", "TMP", "TMPDIR", "PIP_CACHE_DIR", "UV_CACHE_DIR", "NPM_CONFIG_CACHE"):
        target = folder / name.lower()
        target.mkdir(exist_ok=True)
        env[name] = str(target)
    env.update(PYTHONNOUSERSITE="1", PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1")
    return env


def python_binary(root: Path) -> Path:
    binary = root / ".venv/Scripts/python.exe"
    if not binary.is_file():
        raise ValueError(f"请先运行 {root / 'install.cmd'} 重建项目环境。")
    return binary


def public_status(root: Path) -> dict:
    try:
        with urlopen(service_base_url() + "/api/status", timeout=3) as response:
            status = json.load(response)
    except (OSError, URLError, TimeoutError):
        return {"status": "stopped"}
    actual = Path(status.get("project_root", "")).resolve()
    if status.get("name") != "Pptskill" or actual != root:
        raise ValueError("Selected port belongs to another program or engine directory.")
    return status


def runtime_probe(root: Path, env: dict[str, str], name: str, command: list[str],
                  json_output: bool = False) -> dict:
    try:
        result = subprocess.run(command, cwd=root, env=env, capture_output=True,
                                text=True, encoding="utf-8", errors="replace", timeout=30,
                                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
        output = result.stdout.strip()
        if result.returncode:
            return {"status": "failed", "exit_code": result.returncode,
                    "error": (result.stderr.strip() or output)[-3000:]}
        details = json.loads(output) if json_output else output.splitlines()[0]
        if not details:
            raise ValueError("Version probe returned no result")
        return {"status": "passed", "details": details}
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        return {"status": "failed", "error": str(exc)}


def runtime_checks(root: Path, task: str) -> dict:
    env = environment(root, task)
    python = str(root / ".venv/Scripts/python.exe")
    dependencies = """import importlib, importlib.metadata, json, pathlib, site, sys
root = pathlib.Path(sys.argv[1])
if sys.version_info[:2] != (3, 12):
    raise RuntimeError("The packaged wheels require Python 3.12.")
if site.ENABLE_USER_SITE:
    raise RuntimeError("User site-packages must be disabled.")
for value in (sys.executable, sys.base_prefix, *sys.path):
    if value and pathlib.Path(value).is_absolute() and pathlib.Path(value).resolve().drive.upper() != "D:":
        raise RuntimeError("Python runtime path leaves D: " + str(value))
modules = {"greenlet":"greenlet", "lxml":"lxml.etree", "pillow":"PIL.Image",
           "playwright":"playwright.sync_api", "python-pptx":"pptx", "pyyaml":"yaml",
           "typing-extensions":"typing_extensions", "xlsxwriter":"xlsxwriter",
           "brotli":"brotli", "fonttools":"fontTools", "zopfli":"zopfli.zopfli"}
versions = {}
for line in (root / "requirements.lock.txt").read_text(encoding="utf-8").splitlines():
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    distribution, expected = line.split("==", 1)
    key = distribution.lower().replace("_", "-")
    importlib.import_module(modules.get(key, key.replace("-", "_")))
    actual = importlib.metadata.version(distribution)
    if actual != expected:
        raise RuntimeError(f"{distribution}: expected {expected}, installed {actual}")
    versions[distribution] = actual
print(json.dumps({"python":sys.executable, "base_prefix":sys.base_prefix,
                  "version":sys.version.split()[0], "dependencies":versions}))
"""
    chromium = """import json, sys
from playwright.sync_api import sync_playwright
with sync_playwright() as manager:
    browser = manager.chromium.launch(executable_path=sys.argv[1], headless=True, timeout=20000)
    try:
        print(json.dumps({"version":browser.version}))
    finally:
        browser.close()
"""
    commands = {
        "python_dependencies": ([python, "-I", "-B", "-X", "utf8", "-c", dependencies, str(root)], True),
        "node": ([str(root / "runtime/node.exe"), "--version"], False),
        "ffmpeg": ([str(root / "runtime/ffmpeg.exe"), "-version"], False),
        "ffprobe": ([str(root / "runtime/ffprobe.exe"), "-version"], False),
        "chromium": ([python, "-I", "-B", "-X", "utf8", "-c", chromium,
                      str(root / "runtime/chromium/chrome.exe")], True),
    }
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = {name: executor.submit(runtime_probe, root, env, name, command, as_json)
                   for name, (command, as_json) in commands.items()}
        return {name: future.result() for name, future in futures.items()}


def doctor(root: Path, mode: str | None = None, task: str | None = None) -> dict:
    missing = [name for name in RUNTIME_FILES if not (root / name).is_file()]
    checks = runtime_checks(root, task or "eitan-hb-doctor-" + uuid4().hex[:12])
    errors = [name + ": " + result.get("error", "probe failed")
              for name, result in checks.items() if result["status"] != "passed"]
    try:
        service = public_status(root)
    except (OSError, ValueError, TypeError) as exc:
        service = {"status": "conflict_or_invalid", "error": str(exc)}
        errors.append("service: " + str(exc))
    provider = {"status": "service_stopped"}
    if mode == "image_motion":
        provider = {"status": "not_required", "reason": "Local image motion needs no API or key"}
    elif service.get("status") not in {"stopped", "conflict_or_invalid"}:
        try:
            with urlopen(service_base_url() + "/api/image-provider", timeout=3) as response:
                provider = json.load(response)
        except (OSError, ValueError, TimeoutError) as exc:
            provider = {"status": "unavailable", "error": str(exc)}
    return {"skill": "eitan-hb", "status": "passed" if not missing and not errors else "incomplete",
            "skill_root": str(SKILL), "engine_root": str(root),
            "python": str(root / ".venv/Scripts/python.exe"),
            "bootstrap_python": str(Path(sys.executable).resolve()),
            "missing_runtime": missing, "runtime_checks": checks, "errors": errors,
            "service": service, "service_url": service_base_url(), "image_provider": provider,
            "motion_mode": mode, "available_motion_modes": ["image_motion", "ai_video"],
            "independent_runtime": "\u72ec\u7acb\u8fd0\u884c\u5c1a\u672a\u9a8c\u8bc1"}


def manage(root: Path, action: str, env: dict[str, str]) -> int:
    command = [str(python_binary(root)), "-B", "-s", "-X", "utf8",
               str(root / "tools/manage.py"), action]
    result = subprocess.run(command, cwd=root, env=env, capture_output=True,
                            text=True, encoding="utf-8", errors="replace")
    for output in (result.stdout, result.stderr):
        if output:
            print(output, end="", file=sys.stderr)
    return result.returncode


def split_policy_output(output: str) -> tuple[str, dict | None]:
    for match in reversed(list(re.finditer(r"(?m)^[{]", output))):
        try:
            report = json.loads(output[match.start():])
        except json.JSONDecodeError:
            continue
        if isinstance(report, dict) and "temporary_directory" in report and "exit_code" in report:
            return output[:match.start()].strip(), report
    return output.strip(), None


def run_tool(root: Path, tool: str, args: list[str], task: str, env: dict[str, str]) -> int:
    command = [str(python_binary(root)), "-B", "-s", "-X", "utf8",
               str(root / "tools/project_policy.py"), "run", str(root),
               "--task", task, "--", str(root / "tools" / tool), *args]
    result = subprocess.run(command, cwd=root, env=env, capture_output=True,
                            text=True, encoding="utf-8", errors="replace")
    if result.stderr:
        print(result.stderr, end="", file=sys.stderr)
    output, report = split_policy_output(result.stdout)
    if report is not None:
        print(json.dumps({"policy_run": report}, ensure_ascii=False), file=sys.stderr)
    if result.returncode == 0 and any(value in {"--help", "-h"} for value in args):
        print(json.dumps({"help": output}, ensure_ascii=False, indent=2))
        return 0
    decoder = json.JSONDecoder()
    values = []
    try:
        while output:
            payload, end = decoder.raw_decode(output)
            values.append(payload)
            output = output[end:].lstrip()
    except json.JSONDecodeError:
        print(json.dumps({"error": "引擎输出格式异常", "exit_code": result.returncode,
                          "output": result.stdout}, ensure_ascii=False))
        return result.returncode or 2
    if not values:
        print(json.dumps({"error": "引擎任务未产生结果", "exit_code": result.returncode}, ensure_ascii=False))
        return result.returncode or 2
    for progress in values[:-1]:
        print(json.dumps({"progress": progress}, ensure_ascii=False), file=sys.stderr)
    print(json.dumps(values[-1], ensure_ascii=False, indent=2))
    return result.returncode


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("--engine-root", help="D盘本地执行引擎的绝对路径")
    result.add_argument("--task", default="eitan-hb-" + datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + uuid4().hex[:6])
    commands = result.add_subparsers(dest="command", required=True)
    diagnostic = commands.add_parser("doctor")
    diagnostic.add_argument("--mode", choices=["image_motion", "ai_video"],
                            help="图片运镜只检查本地引擎，不查询服务凭据状态")
    for name in ("start", "stop", "bind"):
        commands.add_parser(name)
    for name in ("cli", "generate"):
        command = commands.add_parser(name, add_help=False)
        command.add_argument("-h", "--help", action="store_true", dest="forward_help")
        command.add_argument("arguments", nargs=argparse.REMAINDER)
    return result


def main() -> int:
    args = parser().parse_args()
    try:
        service_base_url()
        if args.command == "bind" and args.engine_root is None:
            raise ValueError("Binding requires an explicit --engine-root before bind.")
        root = engine_root(args.engine_root)
        if args.command == "bind":
            print(json.dumps(bind(root), ensure_ascii=False, indent=2))
            return 0
        if args.command == "doctor":
            result = doctor(root, args.mode, args.task)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0 if result["status"] == "passed" else 2
        env = environment(root, args.task)
        if args.command in {"start", "stop"}:
            return manage(root, args.command, env)
        arguments = ["--help"] if args.forward_help else args.arguments
        if arguments[:1] == ["--"]:
            arguments = arguments[1:]
        if args.command == "cli":
            if not arguments:
                arguments = ["status"]
            if not any(value in {"--help", "-h"} for value in arguments) and manage(root, "start", env):
                return 2
            return run_tool(root, "report_cli.py", arguments, args.task, env)
        return run_tool(root, "generate_assets.py",
                        ["--task", args.task, *arguments], args.task, env)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"skill": "eitan-hb", "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
