#!/usr/bin/env python3
"""
Run all backend + frontend tests and generate a single combined HTML report.
Usage: python generate_report.py
"""
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent
BACKEND = ROOT / "backend"
FRONTEND = ROOT / "frontend"
VENV_PYTHON = ROOT.parent / ".venv" / "bin" / "python"
VENV_PYTEST = ROOT.parent / ".venv" / "bin" / "pytest"
REPORT_OUT = ROOT / "combined_test_report.html"
REPORT_MD = ROOT / "combined_test_report.md"
PYTEST_JSON = ROOT / "pytest_results.json"
VITEST_JSON = ROOT / "vitest_results.json"


def run_backend():
    print("Running backend tests (pytest)...")
    r = subprocess.run(
        [str(VENV_PYTEST), "tests/", "-v",
         "--json-report", f"--json-report-file={PYTEST_JSON}", "--tb=short", "-q"],
        cwd=BACKEND, capture_output=True, text=True
    )
    print(f"  → {r.returncode == 0 and 'PASSED' or 'SOME FAILED'}")
    return json.loads(PYTEST_JSON.read_text())


def run_frontend():
    print("Running frontend tests (Vitest)...")
    vitest_bin = FRONTEND / "node_modules" / ".bin" / "vitest"
    r = subprocess.run(
        [str(vitest_bin), "run", "--reporter=json", f"--outputFile={VITEST_JSON}"],
        cwd=FRONTEND, capture_output=True, text=True
    )
    print(f"  → {r.returncode == 0 and 'PASSED' or 'SOME FAILED'}")
    if VITEST_JSON.exists():
        return json.loads(VITEST_JSON.read_text())
    # fallback: scan stdout for JSON block
    for line in (r.stdout + r.stderr).splitlines():
        line = line.strip()
        if line.startswith("{") and "numTotalTests" in line:
            return json.loads(line)
    return {}


def status_badge(status):
    color = {"passed": "#16a34a", "failed": "#dc2626", "error": "#dc2626", "skipped": "#d97706"}.get(status, "#6b7280")
    label = status.upper()
    return f'<span style="background:{color};color:#fff;padding:2px 8px;border-radius:3px;font-size:11px;font-weight:600">{label}</span>'


def build_pytest_rows(data):
    rows = []
    for t in data.get("tests", []):
        node = t.get("nodeid", "")
        parts = node.split("::")
        file_part = parts[0].replace("tests/", "").replace(".py", "")
        name = "::".join(parts[1:]) if len(parts) > 1 else node
        outcome = t.get("outcome", "unknown")
        dur = f"{t.get('duration', 0):.3f}s"
        msg = ""
        if outcome == "failed":
            call = t.get("call", {})
            msg = f'<div style="font-size:11px;color:#dc2626;margin-top:4px;white-space:pre-wrap;max-height:80px;overflow:auto">{call.get("longrepr","")[:300]}</div>'
        rows.append(f"""
        <tr>
          <td style="padding:7px 10px;border-bottom:1px solid #f3f4f6;font-size:13px;color:#6b7280">{file_part}</td>
          <td style="padding:7px 10px;border-bottom:1px solid #f3f4f6;font-size:13px">{name}{msg}</td>
          <td style="padding:7px 10px;border-bottom:1px solid #f3f4f6;text-align:center">{status_badge(outcome)}</td>
          <td style="padding:7px 10px;border-bottom:1px solid #f3f4f6;font-size:12px;color:#9ca3af;text-align:right">{dur}</td>
        </tr>""")
    return "\n".join(rows)


def build_vitest_rows(data):
    rows = []
    for suite in data.get("testResults", []):
        file_path = suite.get("name", suite.get("testFilePath", ""))
        file_name = Path(file_path).stem.replace(".test", "")
        # Vitest uses "assertionResults"; Jest uses "testResults"
        tests = suite.get("assertionResults") or suite.get("testResults") or []
        for t in tests:
            name = t.get("fullName") or t.get("title", "")
            status = t.get("status", "unknown")
            dur_ms = t.get("duration") or 0
            dur = f"{dur_ms:.0f}ms" if dur_ms else "—"
            msg = ""
            if status == "failed":
                err = (t.get("failureMessages") or [""])[0][:400]
                msg = f'<div style="font-size:11px;color:#dc2626;margin-top:4px;white-space:pre-wrap;max-height:80px;overflow:auto">{err}</div>'
            rows.append(f"""
        <tr>
          <td style="padding:7px 10px;border-bottom:1px solid #f3f4f6;font-size:13px;color:#6b7280">{file_name}</td>
          <td style="padding:7px 10px;border-bottom:1px solid #f3f4f6;font-size:13px">{name}{msg}</td>
          <td style="padding:7px 10px;border-bottom:1px solid #f3f4f6;text-align:center">{status_badge(status)}</td>
          <td style="padding:7px 10px;border-bottom:1px solid #f3f4f6;font-size:12px;color:#9ca3af;text-align:right">{dur}</td>
        </tr>""")
    return "\n".join(rows)


def summary_card(label, passed, failed, total, color):
    pct = int(passed / total * 100) if total else 0
    bar_color = "#16a34a" if failed == 0 else "#dc2626"
    return f"""
    <div style="background:#fff;border:1px solid #e5e7eb;border-radius:8px;padding:20px;min-width:220px;flex:1">
      <div style="font-size:13px;color:#6b7280;margin-bottom:6px">{label}</div>
      <div style="font-size:28px;font-weight:700;color:{color}">{passed}<span style="font-size:16px;color:#9ca3af">/{total}</span></div>
      <div style="font-size:12px;color:#6b7280;margin:4px 0">passed &nbsp;·&nbsp; <span style="color:#dc2626">{failed} failed</span></div>
      <div style="background:#f3f4f6;border-radius:4px;height:6px;margin-top:8px">
        <div style="background:{bar_color};border-radius:4px;height:6px;width:{pct}%"></div>
      </div>
    </div>"""


def generate_html(pytest_data, vitest_data):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    summary = pytest_data.get("summary", {})
    py_passed = summary.get("passed", 0)
    py_failed = summary.get("failed", 0)
    py_total = summary.get("total", 0)

    vt_passed = vitest_data.get("numPassedTests", 0)
    vt_failed = vitest_data.get("numFailedTests", 0)
    vt_total = vitest_data.get("numTotalTests", 0)

    total_passed = py_passed + vt_passed
    total_failed = py_failed + vt_failed
    total_all = py_total + vt_total
    overall_color = "#16a34a" if total_failed == 0 else "#dc2626"
    overall_label = "ALL TESTS PASSED" if total_failed == 0 else f"{total_failed} TESTS FAILED"

    pytest_rows = build_pytest_rows(pytest_data)
    vitest_rows = build_vitest_rows(vitest_data)
    py_duration = f"{pytest_data.get('duration', 0):.1f}s"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>One Eye Clinic — Combined Test Report</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #f9fafb; color: #111827; }}
  h2 {{ font-size: 16px; font-weight: 600; margin-bottom: 14px; color: #374151; }}
  table {{ width: 100%; border-collapse: collapse; background: #fff; border-radius: 8px; overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,.08); }}
  thead th {{ background: #f9fafb; padding: 10px 10px; font-size: 12px; font-weight: 600; color: #6b7280; text-align: left; border-bottom: 1px solid #e5e7eb; }}
  .section {{ margin-bottom: 32px; }}
</style>
</head>
<body>
<div style="max-width:1100px;margin:0 auto;padding:32px 24px">

  <!-- Header -->
  <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:28px">
    <div>
      <h1 style="font-size:22px;font-weight:700">One Eye Clinic — Test Report</h1>
      <div style="font-size:13px;color:#6b7280;margin-top:4px">Generated: {now}</div>
    </div>
    <div style="background:{overall_color};color:#fff;padding:8px 20px;border-radius:6px;font-weight:700;font-size:14px">
      {overall_label}
    </div>
  </div>

  <!-- Summary cards -->
  <div style="display:flex;gap:16px;margin-bottom:32px;flex-wrap:wrap">
    {summary_card("Overall", total_passed, total_failed, total_all, overall_color)}
    {summary_card("Backend (pytest)", py_passed, py_failed, py_total, "#2563eb")}
    {summary_card("Frontend (Vitest)", vt_passed, vt_failed, vt_total, "#7c3aed")}
  </div>

  <!-- Backend tests -->
  <div class="section">
    <h2>Backend Tests &nbsp;<span style="font-size:12px;font-weight:400;color:#6b7280">pytest · {py_duration} · {py_total} tests</span></h2>
    <table>
      <thead>
        <tr>
          <th style="width:160px">Suite</th>
          <th>Test</th>
          <th style="width:90px;text-align:center">Status</th>
          <th style="width:80px;text-align:right">Duration</th>
        </tr>
      </thead>
      <tbody>
        {pytest_rows}
      </tbody>
    </table>
  </div>

  <!-- Frontend tests -->
  <div class="section">
    <h2>Frontend Tests &nbsp;<span style="font-size:12px;font-weight:400;color:#6b7280">Vitest · {vt_total} tests</span></h2>
    <table>
      <thead>
        <tr>
          <th style="width:160px">Suite</th>
          <th>Test</th>
          <th style="width:90px;text-align:center">Status</th>
          <th style="width:80px;text-align:right">Duration</th>
        </tr>
      </thead>
      <tbody>
        {vitest_rows}
      </tbody>
    </table>
  </div>

</div>
</body>
</html>"""


def md_status(status):
    return "✅ PASSED" if status == "passed" else ("❌ FAILED" if status == "failed" else f"⚠️ {status.upper()}")


def generate_markdown(pytest_data, vitest_data):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    summary = pytest_data.get("summary", {})
    py_passed = summary.get("passed", 0)
    py_failed = summary.get("failed", 0)
    py_total = summary.get("total", 0)
    py_duration = f"{pytest_data.get('duration', 0):.1f}s"

    vt_passed = vitest_data.get("numPassedTests", 0)
    vt_failed = vitest_data.get("numFailedTests", 0)
    vt_total = vitest_data.get("numTotalTests", 0)

    total_passed = py_passed + vt_passed
    total_failed = py_failed + vt_failed
    total_all = py_total + vt_total
    overall = "✅ ALL TESTS PASSED" if total_failed == 0 else f"❌ {total_failed} TESTS FAILED"

    lines = [
        f"# One Eye Clinic — Combined Test Report",
        f"",
        f"**Generated:** {now}  ",
        f"**Result:** {overall}",
        f"",
        f"## Summary",
        f"",
        f"| Suite | Passed | Failed | Total |",
        f"|-------|--------|--------|-------|",
        f"| **Overall** | **{total_passed}** | **{total_failed}** | **{total_all}** |",
        f"| Backend (pytest) | {py_passed} | {py_failed} | {py_total} |",
        f"| Frontend (Vitest) | {vt_passed} | {vt_failed} | {vt_total} |",
        f"",
    ]

    # Backend tests grouped by file
    lines += [
        f"---",
        f"",
        f"## Backend Tests — pytest · {py_duration} · {py_total} tests",
        f"",
        f"| Suite | Test | Status | Duration |",
        f"|-------|------|--------|----------|",
    ]
    for t in pytest_data.get("tests", []):
        node = t.get("nodeid", "")
        parts = node.split("::")
        file_part = parts[0].replace("tests/", "").replace(".py", "")
        name = "::".join(parts[1:]) if len(parts) > 1 else node
        outcome = t.get("outcome", "unknown")
        dur = f"{t.get('duration', 0):.3f}s"
        lines.append(f"| `{file_part}` | {name} | {md_status(outcome)} | {dur} |")

    # Frontend tests grouped by file
    lines += [
        f"",
        f"---",
        f"",
        f"## Frontend Tests — Vitest · {vt_total} tests",
        f"",
        f"| Suite | Test | Status | Duration |",
        f"|-------|------|--------|----------|",
    ]
    for suite in vitest_data.get("testResults", []):
        file_path = suite.get("name", suite.get("testFilePath", ""))
        file_name = Path(file_path).stem.replace(".test", "")
        tests = suite.get("assertionResults") or suite.get("testResults") or []
        for t in tests:
            name = t.get("fullName") or t.get("title", "")
            status = t.get("status", "unknown")
            dur_ms = t.get("duration") or 0
            dur = f"{dur_ms:.0f}ms" if dur_ms else "—"
            lines.append(f"| `{file_name}` | {name} | {md_status(status)} | {dur} |")

    lines += ["", "---", f"*Report generated by `generate_report.py`*"]
    return "\n".join(lines)


def main():
    pytest_data = run_backend()
    vitest_data = run_frontend()
    html = generate_html(pytest_data, vitest_data)
    REPORT_OUT.write_text(html)
    md = generate_markdown(pytest_data, vitest_data)
    REPORT_MD.write_text(md)
    print(f"\nHTML report: {REPORT_OUT}")
    print(f"MD report:   {REPORT_MD}")
    # clean up temp files
    for f in [PYTEST_JSON, VITEST_JSON]:
        if f.exists():
            f.unlink()


if __name__ == "__main__":
    main()
