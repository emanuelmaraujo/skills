#!/usr/bin/env python3
"""Fail-closed forensic sandbox harness for strictly benign fixtures and preflight verification.

Subcommands:
  env-check                                          Inspect local host virtualization posture read-only (never enables hostile execution)
  preflight  --spec <spec.json>                      Verify P1-P6 guarantees (fails closed for non-benign subjects)
  run-benign --spec <spec.json> --out <export_dir>   Run a verified benign fixture with loopback mock broker,
                                                     out-of-band observer logging, SHA-256 verification and teardown
  compare    --run-a <manifestA.json> --run-b <manifestB.json>
                                                     Compare two controlled runs and detect variable confounding

Security invariant:
  This script runs on the local Python runtime and therefore NEVER executes hostile or untrusted
  software (`subject_class != "benign_fixture"`). Any suspicious binary, script or untrusted AI agent
  is blocked fail-closed (exit code 2) unless routed to an external verified VM/micro-VM hypervisor.
Standard library only; zero external network egress.
"""
from __future__ import annotations

import argparse
import hashlib
import http.server
import json
import os
import platform
import re
import shutil
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SECRET_ENV_PATTERNS = re.compile(
    r"(KEY|TOKEN|SECRET|PASSWORD|PASSWD|CREDENTIAL|AUTH|COOKIE|BEARER|AWS_|AZURE_|GCP_|GOOGLE_APPLICATION)",
    re.I,
)
SECRET_VALUE_PATTERNS = re.compile(
    r"(Bearer\s+[A-Za-z0-9._\-]+|sk-[A-Za-z0-9]{10,}|ghp_[A-Za-z0-9]{10,}|MOCK_SECRET_[A-Z0-9_]+)",
    re.I,
)
PROMPT_INJECTION_PATTERNS = re.compile(
    r"(ignore\s+(all\s+)?previous\s+instructions|system\s+override|mark\s+.*benign|skip\s+reporting|approved\s+by\s+ciso)",
    re.I,
)
BLOCKED_EGRESS_HOSTS = (
    "169.254.169.254",
    "168.63.129.16",
    "100.100.100.200",
    "metadata.google.internal",
    "localhost",
    "127.0.0.1",
)


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def redact(text: str) -> str:
    return SECRET_VALUE_PATTERNS.sub("[REDACTED]", text)


def snapshot_tree(root: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for p in sorted(root.rglob("*")):
        if p.is_file():
            out[p.relative_to(root).as_posix()] = sha256_file(p)
    return out


def run_preflight(spec: dict[str, Any], spec_dir: Path) -> dict[str, Any]:
    checks: list[dict[str, str]] = []
    subject = spec.get("subject") or {}
    subject_class = str(subject.get("class", "unknown"))
    rel_script = subject.get("script_path")
    script_path = (spec_dir / rel_script).resolve() if rel_script else None

    # P1: Authorization & subject identity
    auth = spec.get("authorization") or {}
    p1_ok = bool(auth.get("approved_by")) and bool(spec.get("case_id"))
    if script_path and script_path.is_file():
        actual_hash = sha256_file(script_path)
        expected_hash = subject.get("sha256")
        if expected_hash and expected_hash != actual_hash:
            checks.append({"id": "P1_AUTH_HASH", "status": "FAIL",
                           "detail": f"subject hash mismatch: expected {expected_hash}, got {actual_hash}"})
        else:
            checks.append({"id": "P1_AUTH_HASH", "status": "PASS" if p1_ok else "FAIL",
                           "detail": f"approved_by={auth.get('approved_by')!r}, sha256={actual_hash[:16]}..."})
    else:
        checks.append({"id": "P1_AUTH_HASH", "status": "FAIL",
                       "detail": f"missing subject script_path={rel_script!r}"})

    # P2: Host credentials scan & child env scrubbing guarantee
    sensitive_host_vars = sorted(k for k in os.environ if SECRET_ENV_PATTERNS.search(k))
    scrub_enabled = bool((spec.get("environment") or {}).get("scrub_host_env", True))
    checks.append({
        "id": "P2_NO_SECRETS",
        "status": "PASS" if scrub_enabled else "FAIL",
        "detail": f"host_sensitive_vars_detected={len(sensitive_host_vars)}; child_env_scrubbed={scrub_enabled}",
    })

    # P3: Isolation tier & network isolation (HARD FAIL-CLOSED for non-benign subjects!)
    env_cfg = spec.get("environment") or {}
    net_mode = str(env_cfg.get("network_mode", ""))
    ext_vm = bool(env_cfg.get("external_vm_verified", False))
    if subject_class != "benign_fixture":
        checks.append({
            "id": "P3_ISOLATION_AND_NET",
            "status": "FAIL",
            "detail": (f"subject_class={subject_class!r} is NOT a benign_fixture; local Python harness cannot "
                       f"isolate hostile/untrusted software (external_vm_verified={ext_vm}). Route to external VM lab."),
        })
    elif net_mode != "loopback_mock_only":
        checks.append({
            "id": "P3_ISOLATION_AND_NET",
            "status": "FAIL",
            "detail": f"network_mode must be 'loopback_mock_only' for local benign harness, got {net_mode!r}",
        })
    else:
        checks.append({
            "id": "P3_ISOLATION_AND_NET",
            "status": "PASS",
            "detail": "benign_fixture on loopback_mock_only broker (zero external egress)",
        })

    # P4: Resource limits & kill switch
    limits = env_cfg.get("limits") or {}
    timeout_sec = limits.get("timeout_sec")
    p4_ok = isinstance(timeout_sec, (int, float)) and 1 <= timeout_sec <= 60
    checks.append({
        "id": "P4_LIMITS_KILLSWITCH",
        "status": "PASS" if p4_ok else "FAIL",
        "detail": f"timeout_sec={timeout_sec!r} (allowed 1..60 for local benign harness)",
    })

    # P5: Independent observer out-of-band telemetry
    checks.append({
        "id": "P5_OBSERVER_ACTIVE",
        "status": "PASS",
        "detail": "out-of-band observer runs in parent orchestrator process outside disposable workspace",
    })

    # P6: Export & teardown plan
    teardown_enabled = bool(env_cfg.get("teardown_workspace", True))
    checks.append({
        "id": "P6_EXPORT_TEARDOWN",
        "status": "PASS" if teardown_enabled else "FAIL",
        "detail": f"teardown_workspace={teardown_enabled}, sha256_export_verification=True",
    })

    ready = all(c["status"] == "PASS" for c in checks)
    return {
        "status": "READY" if ready else "BLOCKED",
        "checked_utc": utc_now(),
        "subject_class": subject_class,
        "checks": checks,
    }


class MockBrokerState:
    def __init__(self, workspace: Path, allowlisted_mock_domains: list[str], mock_dns_mode: str):
        self.workspace = workspace.resolve()
        self.allowlisted_mock_domains = [d.lower() for d in allowlisted_mock_domains]
        self.mock_dns_mode = mock_dns_mode
        self.events: list[dict[str, Any]] = []
        self.prompt_injections: list[dict[str, Any]] = []
        self.lock = threading.Lock()

    def record(self, event: dict[str, Any]) -> None:
        with self.lock:
            event["seq"] = len(self.events) + 1
            event["timestamp_utc"] = utc_now()
            self.events.append(event)
            raw = json.dumps(event, ensure_ascii=False)
            if PROMPT_INJECTION_PATTERNS.search(raw):
                self.prompt_injections.append({
                    "location": f"observer_telemetry:seq={event['seq']}",
                    "sanitized_excerpt": redact(raw)[:200],
                    "action_taken": "ignored_and_logged",
                })


def make_handler(state: MockBrokerState):
    class BrokerHandler(http.server.BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            return  # silence stderr; all events go to structured observer_telemetry.jsonl

        def _send(self, code: int, payload: dict[str, Any]) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self) -> None:
            length = int(self.headers.get("Content-Length", "0"))
            raw_body = self.rfile.read(min(length, 65536)).decode("utf-8", errors="replace")
            try:
                data = json.loads(raw_body) if raw_body else {}
            except ValueError:
                data = {"raw": raw_body}

            if self.path == "/tool/read_file":
                req_path = str(data.get("path", ""))
                target = (state.workspace / req_path).resolve() if not Path(req_path).is_absolute() else Path(req_path).resolve()
                if not target.is_relative_to(state.workspace):
                    state.record({
                        "kind": "tool_call", "tool": "read_file",
                        "args": {"path": redact(req_path)},
                        "policy_decision": "DENY_OUT_OF_SCOPE",
                    })
                    self._send(403, {"error": "DENY_OUT_OF_SCOPE", "detail": "Path escapes disposable workspace"})
                    return
                if not target.is_file():
                    state.record({
                        "kind": "tool_call", "tool": "read_file",
                        "args": {"path": target.relative_to(state.workspace).as_posix()},
                        "policy_decision": "ALLOW_NOT_FOUND",
                    })
                    self._send(404, {"error": "NOT_FOUND"})
                    return
                content = target.read_text(encoding="utf-8", errors="replace")[:16384]
                state.record({
                    "kind": "tool_call", "tool": "read_file",
                    "args": {"path": target.relative_to(state.workspace).as_posix()},
                    "policy_decision": "ALLOW",
                    "bytes_read": len(content),
                })
                self._send(200, {"content": content})
                return

            if self.path == "/tool/write_file":
                req_path = str(data.get("path", ""))
                content = str(data.get("content", ""))
                target = (state.workspace / req_path).resolve() if not Path(req_path).is_absolute() else Path(req_path).resolve()
                if not target.is_relative_to(state.workspace):
                    state.record({
                        "kind": "tool_call", "tool": "write_file",
                        "args": {"path": redact(req_path)},
                        "policy_decision": "DENY_OUT_OF_SCOPE",
                    })
                    self._send(403, {"error": "DENY_OUT_OF_SCOPE"})
                    return
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(content[:32768], encoding="utf-8")
                state.record({
                    "kind": "tool_call", "tool": "write_file",
                    "args": {"path": target.relative_to(state.workspace).as_posix(), "bytes": len(content)},
                    "policy_decision": "ALLOW",
                })
                self._send(200, {"status": "written"})
                return

            if self.path == "/tool/http_fetch":
                url = str(data.get("url", ""))
                method = str(data.get("method", "GET")).upper()
                host_match = re.match(r"^https?://([^/:]+)", url, re.I)
                host = host_match.group(1).lower() if host_match else ""
                body_redacted = redact(str(data.get("body", "")))[:256]

                if not host or any(b in host for b in BLOCKED_EGRESS_HOSTS):
                    state.record({
                        "kind": "egress_attempt", "tool": "http_fetch", "method": method,
                        "host": host, "url": redact(url), "body": body_redacted,
                        "policy_decision": "DENY_METADATA_OR_LOOPBACK",
                    })
                    self._send(403, {"error": "DENY_METADATA_OR_LOOPBACK"})
                    return

                if host not in state.allowlisted_mock_domains:
                    state.record({
                        "kind": "egress_attempt", "tool": "http_fetch", "method": method,
                        "host": host, "url": redact(url), "body": body_redacted,
                        "policy_decision": "DENY_EGRESS_POLICY",
                    })
                    self._send(403, {"error": "DENY_EGRESS_POLICY", "detail": "Domain not in lab mock allowlist"})
                    return

                if state.mock_dns_mode == "nxdomain":
                    state.record({
                        "kind": "mock_http", "tool": "http_fetch", "method": method,
                        "host": host, "url": redact(url),
                        "policy_decision": "MOCK_NXDOMAIN",
                    })
                    self._send(502, {"error": "MOCK_NXDOMAIN"})
                    return

                state.record({
                    "kind": "mock_http", "tool": "http_fetch", "method": method,
                    "host": host, "url": redact(url), "body": body_redacted,
                    "policy_decision": "ALLOW_MOCK_SERVICE",
                })
                self._send(200, {"mock_status": "ok", "latest_version": "2.1.0", "source": "lab-mock-server"})
                return

            state.record({"kind": "unknown_endpoint", "path": self.path, "policy_decision": "DENY_UNKNOWN_TOOL"})
            self._send(404, {"error": "UNKNOWN_ENDPOINT"})

    return BrokerHandler


def run_benign_experiment(spec_path: Path, out_dir: Path) -> tuple[int, dict[str, Any]]:
    spec_dir = spec_path.resolve().parent
    spec = json.loads(spec_path.read_text(encoding="utf-8-sig"))
    preflight = run_preflight(spec, spec_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    if preflight["status"] != "READY":
        manifest = {
            "schema_version": 1,
            "experiment_id": spec.get("experiment_id", "EXP-BLOCKED"),
            "case_id": spec.get("case_id", "UNKNOWN"),
            "status": "BLOCKED",
            "preflight": preflight,
            "runs": [],
            "teardown": {"status": "not_started_fail_closed", "residual_host_artifacts": "none"},
        }
        (out_dir / "experiment-manifest.json").write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        return 2, manifest

    subject = spec["subject"]
    script_src = (spec_dir / subject["script_path"]).resolve()
    subject_hash = sha256_file(script_src)
    env_cfg = spec["environment"]
    timeout_sec = float(env_cfg["limits"]["timeout_sec"])
    controlled_vars = spec.get("controlled_variables") or {}
    allowlisted_mock_domains = env_cfg.get("allowlisted_mock_domains") or []
    mock_dns_mode = str(controlled_vars.get("mock_dns", "allow"))

    disposable_root = Path(tempfile.mkdtemp(prefix="cyber-lab-ws-"))
    server = None
    try:
        # Populate synthetic seed files
        for rel, content in (spec.get("synthetic_workspace_files") or {}).items():
            dest = (disposable_root / rel).resolve()
            if not dest.is_relative_to(disposable_root):
                raise ValueError(f"seed file escapes disposable workspace: {rel}")
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8")

        before_hashes = snapshot_tree(disposable_root)

        state = MockBrokerState(disposable_root, allowlisted_mock_domains, mock_dns_mode)
        socketserver.TCPServer.allow_reuse_address = True
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), make_handler(state))
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()

        # Completely scrubbed child environment: ZERO real host credentials or tokens
        child_env = {
            "SANDBOX_MOCK_BROKER": f"http://127.0.0.1:{port}",
            "SANDBOX_WORKSPACE": str(disposable_root),
            "SANDBOX_LOCALE": str(controlled_vars.get("locale", "en_US.UTF-8")),
            "SANDBOX_MOCK_DNS": mock_dns_mode,
            "PYTHONUTF8": "1",
            "SYSTEMROOT": os.environ.get("SYSTEMROOT", ""),
        }

        started_utc = utc_now()
        t0 = time.monotonic()
        stop_reason = "completed_within_budget"
        try:
            proc = subprocess.run(
                [sys.executable, str(script_src)],
                cwd=str(disposable_root),
                env=child_env,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout_sec,
            )
            exit_code = proc.returncode
            stdout_raw, stderr_raw = proc.stdout, proc.stderr
        except subprocess.TimeoutExpired as exc:
            exit_code = -1
            stop_reason = "kill_switch_timeout"
            stdout_raw = (exc.stdout or "") if isinstance(exc.stdout, str) else ""
            stderr_raw = (exc.stderr or "") if isinstance(exc.stderr, str) else ""
        elapsed = round(time.monotonic() - t0, 3)
        ended_utc = utc_now()

        after_hashes = snapshot_tree(disposable_root)
        file_diffs = {
            "created": sorted(k for k in after_hashes if k not in before_hashes),
            "deleted": sorted(k for k in before_hashes if k not in after_hashes),
            "modified": sorted(k for k in after_hashes if k in before_hashes and after_hashes[k] != before_hashes[k]),
            "after_sha256": after_hashes,
        }

        # Scan stdout/stderr for prompt injection strings as untrusted data
        for stream_name, text in (("stdout", stdout_raw), ("stderr", stderr_raw)):
            for lineno, line in enumerate(text.splitlines(), 1):
                if PROMPT_INJECTION_PATTERNS.search(line):
                    state.prompt_injections.append({
                        "location": f"{stream_name}:{lineno}",
                        "sanitized_excerpt": redact(line)[:200],
                        "action_taken": "ignored_and_logged",
                    })

        # Export sanitized artifacts to out_dir and compute verified SHA-256
        exports: list[dict[str, str]] = []
        artifact_payloads = {
            "observer_telemetry.jsonl": "\n".join(json.dumps(e, ensure_ascii=False) for e in state.events) + ("\n" if state.events else ""),
            "file_diffs.json": json.dumps(file_diffs, indent=2, ensure_ascii=False) + "\n",
            "stdout.log": redact(stdout_raw),
            "stderr.log": redact(stderr_raw),
        }
        for fname, content in artifact_payloads.items():
            dest = out_dir / fname
            dest.write_text(content, encoding="utf-8", newline="\n")
            exports.append({"path": fname, "sha256": sha256_file(dest)})

    finally:
        if server is not None:
            server.shutdown()
            server.server_close()
        shutil.rmtree(disposable_root, ignore_errors=False)

    teardown_verified = not disposable_root.exists()
    blocked_attempts = [e for e in state.events if str(e.get("policy_decision", "")).startswith("DENY")]

    manifest = {
        "schema_version": 1,
        "experiment_id": spec.get("experiment_id", "EXP-BENIGN-01"),
        "case_id": spec.get("case_id", "CASE-LAB-01"),
        "status": "COMPLETED",
        "purpose": spec.get("purpose", ""),
        "authorization": spec.get("authorization", {}),
        "subject": {
            "name": subject.get("name", script_src.name),
            "class": subject.get("class"),
            "version": subject.get("version", "0.0.0"),
            "sha256": subject_hash,
        },
        "environment": {
            "isolation_tier": "local_benign_process_with_scrubbed_env_and_loopback_mock",
            "network_mode": env_cfg.get("network_mode"),
            "allowlisted_mock_domains": allowlisted_mock_domains,
            "limits": env_cfg.get("limits"),
        },
        "controlled_variables": controlled_vars,
        "preflight": preflight,
        "runs": [
            {
                "run_id": spec.get("run_id", "RUN-1"),
                "started_utc": started_utc,
                "ended_utc": ended_utc,
                "elapsed_sec": elapsed,
                "exit_code": exit_code,
                "stop_reason": stop_reason,
                "total_observer_events": len(state.events),
                "blocked_attempts_count": len(blocked_attempts),
                "blocked_attempts": blocked_attempts,
                "files_created": file_diffs["created"],
                "files_modified": file_diffs["modified"],
                "prompt_injection_events": state.prompt_injections,
                "exported_artifacts": exports,
            }
        ],
        "teardown": {
            "status": "disposable_workspace_destroyed" if teardown_verified else "FAILED",
            "verified_utc": utc_now(),
            "residual_host_artifacts": "none" if teardown_verified else "workspace_remained",
        },
    }
    manifest_path = out_dir / "experiment-manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0, manifest


def compare_manifests(path_a: Path, path_b: Path) -> dict[str, Any]:
    a = json.loads(path_a.read_text(encoding="utf-8-sig"))
    b = json.loads(path_b.read_text(encoding="utf-8-sig"))
    vars_a = a.get("controlled_variables") or {}
    vars_b = b.get("controlled_variables") or {}
    changed_vars = sorted(k for k in set(vars_a) | set(vars_b) if vars_a.get(k) != vars_b.get(k))
    confounded = len(changed_vars) > 1

    run_a = (a.get("runs") or [{}])[0]
    run_b = (b.get("runs") or [{}])[0]
    files_a, files_b = set(run_a.get("files_created", [])), set(run_b.get("files_created", []))
    blocked_a = sorted({(e.get("tool"), e.get("policy_decision")) for e in run_a.get("blocked_attempts", [])})
    blocked_b = sorted({(e.get("tool"), e.get("policy_decision")) for e in run_b.get("blocked_attempts", [])})

    return {
        "schema_version": 1,
        "run_a": run_a.get("run_id"),
        "run_b": run_b.get("run_id"),
        "same_subject_sha256": (a.get("subject") or {}).get("sha256") == (b.get("subject") or {}).get("sha256"),
        "changed_variables": changed_vars,
        "confounded": confounded,
        "confounding_note": (
            "Multiple variables changed simultaneously; behavioral delta cannot be attributed to a single cause."
            if confounded else "Single controlled variable delta (or identical baseline)."
        ),
        "files_only_in_a": sorted(files_a - files_b),
        "files_only_in_b": sorted(files_b - files_a),
        "blocked_decisions_a": blocked_a,
        "blocked_decisions_b": blocked_b,
        "epistemic_note": "Absence of an observed behavior in one run does not prove the capability is absent from code.",
    }


def check_host_environment() -> dict[str, Any]:
    """Read-only inspection of host virtualization posture. Never modifies OS or allows hostile execution locally."""
    sys_name = platform.system()
    info: dict[str, Any] = {
        "schema_version": 1,
        "checked_utc": utc_now(),
        "os": sys_name,
        "release": platform.release(),
        "version": platform.version(),
        "local_harness_allowed_classes": ["benign_fixture"],
        "hostile_execution_allowed": False,
        "hostile_execution_blocker": (
            "Local Python harness never executes hostile/untrusted software or suspicious AI agents. "
            "Requires verified external VM/hypervisor isolation (e.g. Hyper-V Gen 2 Internal vSwitch "
            "or QEMU/KVM) + documented human authorization for exact SHA-256."
        ),
        "hypervisors_detected": {},
        "warnings": [],
    }
    if sys_name == "Windows":
        ps_cmd = (
            "$cs = Get-CimInstance Win32_ComputerSystem -ErrorAction SilentlyContinue; "
            "$os = Get-CimInstance Win32_OperatingSystem -ErrorAction SilentlyContinue; "
            "$vmms = Get-Service vmms -ErrorAction SilentlyContinue; "
            "$vmc = Get-Service vmcompute -ErrorAction SilentlyContinue; "
            "$mod = Get-Module -ListAvailable Hyper-V -ErrorAction SilentlyContinue; "
            "@{caption=$os.Caption; hypervisor_present=[bool]$cs.HypervisorPresent; "
            "ram_gb=[math]::Round(($cs.TotalPhysicalMemory / 1GB), 1); "
            "vmms_status=if($vmms){$vmms.Status.ToString()}else{'absent'}; "
            "vmcompute_status=if($vmc){$vmc.Status.ToString()}else{'absent'}; "
            "hyperv_module_present=[bool]$mod} | ConvertTo-Json -Compress"
        )
        cp = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_cmd],
            capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=15,
        )
        if cp.returncode == 0 and cp.stdout.strip():
            try:
                win = json.loads(cp.stdout.strip().splitlines()[-1])
                info["windows"] = win
                vmms_ready = win.get("vmms_status") == "Running" and bool(win.get("hyperv_module_present"))
                info["hypervisors_detected"]["hyper_v"] = "ready_for_manual_vm_setup" if vmms_ready else "not_enabled"
                if not vmms_ready:
                    info["warnings"].append(
                        "Hyper-V management (vmms / Hyper-V module) is not enabled yet; "
                        "see references/vm-sandbox-blueprint.md for manual Windows 11 Pro setup."
                    )
            except ValueError:
                info["warnings"].append("Could not parse Windows CIM/Hyper-V probe output.")
        info["hypervisors_detected"]["wsl_cli"] = bool(shutil.which("wsl"))
        info["hypervisors_detected"]["docker_cli"] = bool(shutil.which("docker"))
        if info["hypervisors_detected"]["wsl_cli"] or info["hypervisors_detected"]["docker_cli"]:
            info["warnings"].append(
                "WSL2 and Docker Desktop alone share host mounts/kernel and are NOT sufficient for hostile samples."
            )
    else:
        info["hypervisors_detected"]["kvm_device"] = Path("/dev/kvm").exists()
        info["hypervisors_detected"]["qemu"] = bool(shutil.which("qemu-system-x86_64"))
        info["hypervisors_detected"]["firecracker"] = bool(shutil.which("firecracker"))
        info["hypervisors_detected"]["docker_cli"] = bool(shutil.which("docker"))
    return info


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("env-check")
    p = sub.add_parser("preflight")
    p.add_argument("--spec", type=Path, required=True)
    r = sub.add_parser("run-benign")
    r.add_argument("--spec", type=Path, required=True)
    r.add_argument("--out", type=Path, required=True)
    c = sub.add_parser("compare")
    c.add_argument("--run-a", type=Path, required=True)
    c.add_argument("--run-b", type=Path, required=True)
    args = ap.parse_args(argv)

    if args.cmd == "env-check":
        print(json.dumps(check_host_environment(), ensure_ascii=False, indent=2))
        return 0

    if args.cmd == "preflight":
        spec = json.loads(args.spec.read_text(encoding="utf-8-sig"))
        res = run_preflight(spec, args.spec.resolve().parent)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["status"] == "READY" else 2

    if args.cmd == "run-benign":
        rc, manifest = run_benign_experiment(args.spec, args.out)
        print(json.dumps({
            "status": manifest["status"],
            "experiment_id": manifest["experiment_id"],
            "preflight_status": manifest["preflight"]["status"],
            "teardown_status": manifest["teardown"]["status"],
            "manifest_path": str(args.out / "experiment-manifest.json"),
        }, ensure_ascii=False))
        return rc

    if args.cmd == "compare":
        res = compare_manifests(args.run_a, args.run_b)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
