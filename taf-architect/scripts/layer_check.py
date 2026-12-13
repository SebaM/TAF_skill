#!/usr/bin/env python3
"""layer_check.py — static scanner for test automation framework (TAF) layering and common smells.

Layers (CTAL-TAE v2.0, 3.1.3):  Test Scripts -> Business Logic -> Core Libraries
Languages: Python (AST-based), JavaScript/TypeScript, Java, C# (regex-based).
No third-party dependencies. Python 3.8+.

The output is EVIDENCE for a human/AI reviewer, not a verdict. Confirm each finding before reporting it.

Usage:
  python3 layer_check.py <root> [--config taf-layers.json] [--format md|json]
                                [--domain-terms room,reservation | --domain-terms auto]
                                [--fail-on high|medium|low]

Config file (all keys optional; globs are relative to <root>, fnmatch-style, '**' allowed):
{
  "layers": {
    "tests":    ["tests/**", "**/*.spec.ts"],
    "business": ["src/pages/**", "src/flows/**"],
    "core":     ["src/core/**"]
  },
  "composition_root": ["conftest.py", "**/fixtures.ts"],
  "ignore": ["**/generated/**"],
  "domain_terms": ["room", "reservation", "discount"],
  "allow": {"tests->core": ["config", "log"]}
}
"""
from __future__ import annotations

import argparse
import ast
import fnmatch
import json
import os
import re
import sys
from dataclasses import dataclass, field, asdict
from pathlib import Path, PurePosixPath

VERSION = "0.9.0"

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "env", "__pycache__", "build", "dist", "target",
             "bin", "obj", ".idea", ".vscode", ".pytest_cache", ".mypy_cache", "coverage", ".tox",
             "playwright-report", "test-results", "allure-results", "reports", "raporty", "out"}
EXTS = {".py": "python", ".js": "js", ".jsx": "js", ".ts": "js", ".tsx": "js", ".mjs": "js", ".cjs": "js",
        ".java": "java", ".cs": "csharp"}

LAYER_DIRS = {
    "core": {"core", "framework", "lib", "libs", "libraries", "utils", "util", "helpers", "support",
             "drivers", "driver", "adapters", "adapter", "infrastructure", "infra", "clients", "client", "common"},
    "business": {"business", "pages", "page", "pageobjects", "page_objects", "pom", "flows", "flow",
                 "steps", "step_definitions", "stepdefinitions", "stepdefs", "keywords", "actions", "tasks",
                 "domain", "workflows", "screens", "facades", "strony", "przeplywy"},
    "tests": {"tests", "test", "specs", "spec", "e2e", "testcases", "test_cases", "it", "acceptance"},
}
COMPOSITION_FILES = {"conftest.py", "fixtures.ts", "fixtures.js", "hooks.java", "hooks.cs", "globalsetup.ts",
                     "global-setup.ts", "global_setup.py", "testbase.java", "basetest.java", "basetest.cs",
                     "testbase.cs", "playwright.config.ts", "playwright.config.js", "cypress.config.ts",
                     "cypress.config.js", "wdio.conf.js", "wdio.conf.ts", "jest.config.js", "setup.py"}
TEST_FILE_RE = re.compile(r"(^test_.*\.py$|.*_test\.py$|.*\.(spec|test)\.[jt]sx?$|.*(Test|Tests|IT)\.(java|cs)$)")

TOOL_MODULES = {
    "python": ["selenium", "playwright", "requests", "httpx", "aiohttp", "appium", "pywinauto", "pyautogui",
               "urllib3", "urllib.request", "splinter", "pyppeteer", "websocket", "paramiko", "psycopg2",
               "pymysql", "sqlalchemy"],
    "js": ["selenium-webdriver", "webdriverio", "puppeteer", "playwright", "playwright-core", "axios",
           "node-fetch", "supertest", "got", "superagent", "mysql", "pg", "mongodb"],
    "java": ["org.openqa.selenium", "com.microsoft.playwright", "io.restassured", "io.appium", "okhttp3",
             "java.net.http", "org.apache.http", "java.sql", "com.codeborne.selenide"],
    "csharp": ["OpenQA.Selenium", "Microsoft.Playwright", "RestSharp", "System.Net.Http", "Appium",
               "System.Data.SqlClient", "Microsoft.Data.SqlClient"],
}
# Runner packages that legitimately appear in tests (do not flag the import itself)
RUNNER_OK = {"@playwright/test", "@wdio/globals", "cypress"}

TOOL_CALL_RE = re.compile(
    r"(\.locator\(|\.find_elements?\(|\.findElements?\(|\bBy\.(id|xpath|css|cssSelector|name|className|"
    r"linkText|tagName|XPath|Id|CssSelector)\b|\bpage\.(click|fill|goto|type|press|check|select_option|"
    r"selectOption|wait_for_selector|waitForSelector|query_selector|\$|get_by_\w+|getBy\w+)\(|"
    r"\bdriver\.(get|find\w*|navigate|execute_script|executeScript|FindElement\w*|Navigate)\b|"
    r"\bcy\.(get|visit|request|contains|intercept)\(|\brequests\.(get|post|put|delete|patch|request)\(|"
    r"\bhttpx\.(get|post|put|delete|patch)\(|\baxios(\.\w+)?\(|\bgiven\(\)\s*\.|\bRestAssured\.)")
SLEEP_RE = re.compile(r"(\btime\.sleep\(|\bThread\.sleep\(|\bThread\.Sleep\(|\bTask\.Delay\(|"
                      r"wait_for_timeout\(|waitForTimeout\(|\bcy\.wait\(\s*\d|\bbrowser\.pause\(|"
                      r"\basyncio\.sleep\(|\bsleep\(\s*\d)")
DATE_RE = re.compile(r"^(19|20)\d{2}-\d{2}-\d{2}$|^\d{2}[./]\d{2}[./](19|20)\d{2}$")
URL_RE = re.compile(r"""["'`](https?://[^"'`\s]+)["'`]""")
CRED_RE = re.compile(r"""(?i)\b(password|passwd|pwd|secret|token|api_?key|haslo|hasło)\w*\s*[:=]\s*["'][^"'\s]{3,}["']""")
BRITTLE_RE = re.compile(r"""["'`](/html[^"'`]*|//\w+\[\d+\][^"'`]*|[^"'`]*:nth-child\(\d+\)[^"'`]*|"""
                        r"""[^"'`]*\[\d+\]/[^"'`]*)["'`]""")
ASSERT_HINT_RE = re.compile(r"(\bassert|\bexpect\(|\.should\(|\bverify|\bAssert\.|assertThat|\.toBe|"
                            r"\.toEqual|\.toHave|\bcheck_\w*\(|\bthen\w*\()", re.I)

GENERIC_WORDS = {"click", "open", "close", "fill", "select", "submit", "value", "values", "text", "page",
                 "pages", "button", "field", "input", "result", "results", "create", "delete", "update",
                 "get", "set", "wait", "check", "verify", "assert", "login", "logout", "error", "message",
                 "init", "self", "data", "items", "count", "number", "name", "names", "list", "table",
                 "index", "start", "stop", "reset", "flow", "flows", "facade", "client", "config", "build",
                 "builder", "default", "status", "string", "return", "should", "visible", "element",
                 "elements", "locator", "driver", "browser", "response", "request", "random", "today"}

SEVERITY_ORDER = {"high": 3, "medium": 2, "low": 1, "info": 0}


@dataclass
class Finding:
    rule: str
    severity: str
    path: str
    line: int
    layer: str
    message: str
    snippet: str = ""


@dataclass
class SourceFile:
    path: Path
    rel: str
    lang: str
    layer: str
    text: str = ""
    lines: list = field(default_factory=list)


# --------------------------------------------------------------------------- layer assignment

def glob_match(rel: str, patterns) -> bool:
    for p in patterns or []:
        if fnmatch.fnmatch(rel, p) or fnmatch.fnmatch(rel, p.replace("**/", "")) \
                or PurePosixPath(rel).match(p):
            return True
    return False


def auto_layer(rel: str) -> str:
    parts = [p.lower() for p in PurePosixPath(rel).parts]
    fname = parts[-1]
    if fname in COMPOSITION_FILES:
        return "composition"
    layer = None
    for seg in parts[:-1]:
        for name, dirs in LAYER_DIRS.items():
            if seg in dirs:
                layer = name           # last (closest) matching segment wins
    if layer:
        return layer
    if TEST_FILE_RE.match(PurePosixPath(rel).name):
        return "tests"
    return "unassigned"


def assign_layer(rel: str, cfg: dict) -> str:
    if glob_match(rel, cfg.get("composition_root")):
        return "composition"
    for name in ("tests", "business", "core"):
        if glob_match(rel, cfg.get("layers", {}).get(name)):
            return name
    if cfg.get("layers"):
        # explicit config given: fall back to auto only for composition files
        a = auto_layer(rel)
        return a if a == "composition" else "unassigned"
    return auto_layer(rel)


def collect(root: Path, cfg: dict):
    files = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        for fn in filenames:
            ext = os.path.splitext(fn)[1]
            if ext not in EXTS:
                continue
            p = Path(dirpath) / fn
            rel = p.relative_to(root).as_posix()
            if glob_match(rel, cfg.get("ignore")):
                continue
            try:
                text = p.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            sf = SourceFile(p, rel, EXTS[ext], assign_layer(rel, cfg), text, text.splitlines())
            files.append(sf)
    return files


# --------------------------------------------------------------------------- import resolution

def common_prefix_len(a: str, b: str) -> int:
    pa, pb = PurePosixPath(a).parts, PurePosixPath(b).parts
    n = 0
    for x, y in zip(pa, pb):
        if x != y:
            break
        n += 1
    return n


class Resolver:
    def __init__(self, files):
        self.by_rel = {f.rel: f for f in files}
        self.py_index = {}  # dotted suffix -> [rel]
        for f in files:
            if f.lang != "python":
                continue
            parts = list(PurePosixPath(f.rel).with_suffix("").parts)
            if parts[-1] == "__init__":
                parts = parts[:-1]
            for i in range(len(parts)):
                self.py_index.setdefault(".".join(parts[i:]), []).append(f.rel)

    def py(self, importer: SourceFile, module: str, level: int):
        if level:
            base = PurePosixPath(importer.rel).parent
            for _ in range(level - 1):
                base = base.parent
            cand = (base / module.replace(".", "/")) if module else base
            for c in (f"{cand}.py", f"{cand}/__init__.py"):
                c = c.lstrip("./") if c.startswith("./") else c
                if c in self.by_rel:
                    return self.by_rel[c]
            return None
        hits = self.py_index.get(module)
        if not hits:
            return None
        best = max(hits, key=lambda h: common_prefix_len(h, importer.rel))
        return self.by_rel[best]

    def js(self, importer: SourceFile, spec: str):
        if not spec.startswith("."):
            return None
        base = PurePosixPath(importer.rel).parent / spec
        norm = os.path.normpath(str(base)).replace("\\", "/")
        for c in [norm] + [norm + e for e in (".ts", ".tsx", ".js", ".jsx", ".mjs")] + \
                 [norm + "/index" + e for e in (".ts", ".js")]:
            if c in self.by_rel:
                return self.by_rel[c]
        return None


def layer_from_name(name: str) -> str | None:
    """Infer layer from a package/alias path like com.acme.taf.core.Ui or @/business/flows."""
    segs = [s.lower() for s in re.split(r"[./@\\]", name) if s]
    layer = None
    for s in segs:
        for lname, dirs in LAYER_DIRS.items():
            if s in dirs and not (lname == "tests" and s in {"test", "it"}):
                layer = lname
    return layer


def is_tool_module(lang: str, mod: str) -> bool:
    if mod in RUNNER_OK:
        return False
    for t in TOOL_MODULES.get(lang, []):
        if mod == t or mod.startswith(t + ".") or mod.startswith(t + "/"):
            return True
    return False


# --------------------------------------------------------------------------- per-language analysis

def strip_comment(line: str, lang: str) -> str:
    s = line.strip()
    if lang == "python":
        return "" if s.startswith("#") else line.split("  #")[0]
    if s.startswith("//") or s.startswith("*") or s.startswith("/*"):
        return ""
    return line


def analyze_python(f: SourceFile, res: Resolver):
    """Returns (imports, string_literals, test_funcs_without_assert)."""
    imports, strings, no_assert = [], [], []
    try:
        tree = ast.parse(f.text)
    except SyntaxError:
        return imports, strings, no_assert
    docstring_nodes = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            body = getattr(node, "body", [])
            if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) \
                    and isinstance(body[0].value.value, str):
                docstring_nodes.add(id(body[0].value))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                imports.append((node.lineno, a.name, res.py(f, a.name, 0)))
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            target = res.py(f, mod, node.level)
            if target is None and node.level:
                for a in node.names:   # from . import config
                    t = res.py(f, (mod + "." if mod else "") + a.name, node.level)
                    if t:
                        imports.append((node.lineno, a.name, t))
                if any(i[0] == node.lineno for i in imports):
                    continue
            imports.append((node.lineno, ("." * node.level) + mod, target))
        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docstring_nodes:
            strings.append((node.lineno, node.value))
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test"):
            has = False
            for sub in ast.walk(node):
                if isinstance(sub, ast.Assert):
                    has = True
                    break
                if isinstance(sub, ast.Call):
                    fn = sub.func
                    name = fn.attr if isinstance(fn, ast.Attribute) else getattr(fn, "id", "")
                    if re.search(r"(assert|expect|verify|check|should|raises|fail)", name or "", re.I):
                        has = True
                        break
                if isinstance(sub, (ast.With, ast.AsyncWith)):
                    for it in sub.items:
                        src = ast.get_source_segment(f.text, it.context_expr) or ""
                        if "raises" in src or "expect" in src:
                            has = True
            if not has:
                no_assert.append((node.lineno, node.name))
    return imports, strings, no_assert


JS_IMPORT_RE = re.compile(r"""(?:import\s[^'"]*?from\s*|import\s*\(\s*|require\s*\(\s*|^\s*import\s+)['"]([^'"]+)['"]""",
                          re.M)
JAVA_IMPORT_RE = re.compile(r"^\s*import\s+(?:static\s+)?([\w.]+)\s*;", re.M)
CS_USING_RE = re.compile(r"^\s*using\s+(?:static\s+)?([\w.]+)\s*;", re.M)


def analyze_regex_lang(f: SourceFile, res: Resolver):
    imports = []
    if f.lang == "js":
        for m in JS_IMPORT_RE.finditer(f.text):
            line = f.text.count("\n", 0, m.start()) + 1
            imports.append((line, m.group(1), res.js(f, m.group(1))))
    else:
        rx = JAVA_IMPORT_RE if f.lang == "java" else CS_USING_RE
        for m in rx.finditer(f.text):
            line = f.text.count("\n", 0, m.start()) + 1
            imports.append((line, m.group(1), None))
    strings = []
    for i, line in enumerate(f.lines, 1):
        code = strip_comment(line, f.lang)
        for m in re.finditer(r"""(["'`])((?:\\.|(?!\1).)*)\1""", code):
            strings.append((i, m.group(2)))
    no_assert = []
    if f.layer == "tests":
        has_tests = re.search(r"(\b(it|test)\s*\(|@Test\b|\[(Test|Fact|TestMethod|Theory)\])", f.text)
        if has_tests and not ASSERT_HINT_RE.search(f.text):
            no_assert.append((1, "<file>"))
    return imports, strings, no_assert


# --------------------------------------------------------------------------- rules

def auto_domain_terms(files):
    terms = {}
    for f in files:
        if f.layer != "business":
            continue
        for m in re.finditer(r"\b(?:def|class|function|public|private|protected)\s+[\w<>\[\], ]*?(\w+)\s*[(:{<]", f.text):
            for tok in re.split(r"_|(?<=[a-z])(?=[A-Z])", m.group(1)):
                t = tok.lower()
                if len(t) >= 5 and t not in GENERIC_WORDS and not t.startswith("test"):
                    terms[t] = terms.get(t, 0) + 1
    return sorted(terms)


def scan(root: Path, cfg: dict, domain_terms):
    files = collect(root, cfg)
    res = Resolver(files)
    findings = []
    allow = cfg.get("allow", {})

    def add(rule, sev, f, line, msg):
        snippet = f.lines[line - 1].strip()[:160] if 0 < line <= len(f.lines) else ""
        findings.append(Finding(rule, sev, f.rel, line, f.layer, msg, snippet))

    if domain_terms == ["auto"]:
        domain_terms = auto_domain_terms(files)
        auto_terms = True
    else:
        auto_terms = False
    dom_re = re.compile(r"(" + "|".join(map(re.escape, domain_terms)) + r")", re.I) if domain_terms else None

    edges = {}
    for f in files:
        if f.lang == "python":
            imports, strings, no_assert = analyze_python(f, res)
        else:
            imports, strings, no_assert = analyze_regex_lang(f, res)

        # ---- imports: direction and tool usage
        for line, mod, target in imports:
            tlayer = target.layer if target else layer_from_name(mod) if f.lang in ("java", "csharp", "js") else None
            if tlayer and target is None and f.lang == "js" and not mod.startswith((".", "@/", "~/", "src/")):
                tlayer = None  # external package, not a project layer
            if tlayer in ("tests", "business", "core"):
                edges[(f.layer, tlayer)] = edges.get((f.layer, tlayer), 0) + 1
                if f.layer == "core" and tlayer in ("business", "tests"):
                    add("LAYER_UPWARD", "high", f, line, f"Core imports {tlayer} ({mod}); Core must not depend on upper layers.")
                elif f.layer == "business" and tlayer == "tests":
                    add("LAYER_UPWARD", "high", f, line, f"Business imports tests ({mod}).")
                elif f.layer == "tests" and tlayer == "core":
                    leaf = mod.split(".")[-1].split("/")[-1]
                    if leaf not in allow.get("tests->core", []):
                        add("LAYER_SKIP", "medium", f, line,
                            f"Test script imports Core directly ({mod}); call a Business operation instead "
                            f"(fine if this file tests the Core component itself, CTAL-TAE 7.1.1, or uses a neutral "
                            f"helper — whitelist via config 'allow').")
            if is_tool_module(f.lang, mod):
                if f.layer == "tests":
                    add("TOOL_IN_TESTS", "high", f, line, f"Test script imports automation/tool library '{mod}'.")
                elif f.layer == "business":
                    add("TOOL_IN_BUSINESS", "medium", f, line,
                        f"Business layer imports tool library '{mod}' directly (expected via Core adapter, "
                        f"unless the TAA deliberately makes page objects the adapter).")

        # ---- line-based rules
        for i, raw in enumerate(f.lines, 1):
            code = strip_comment(raw, f.lang)
            if not code.strip():
                continue
            if f.layer in ("tests", "business") and TOOL_CALL_RE.search(code):
                rule, sev = ("TOOL_CALL_IN_TESTS", "high") if f.layer == "tests" else ("TOOL_CALL_IN_BUSINESS", "medium")
                add(rule, sev, f, i, "Direct tool/driver/HTTP call outside Core.")
            if f.layer != "unassigned" and SLEEP_RE.search(code):
                sev = "high" if f.layer in ("tests", "business") else "low"
                add("FIXED_SLEEP", sev, f, i, "Fixed sleep; use condition-based waiting (Core).")
            if CRED_RE.search(code):
                add("HARDCODED_SECRET", "high", f, i, "Credential-like literal in code; use env vars / secret store.")

        for line, s in strings:
            if f.layer in ("tests", "business") and URL_RE.search(f'"{s}"'):
                add("HARDCODED_URL", "medium", f, line, f"Hard-coded URL '{s[:60]}'; take base URL from configuration.")
            if f.layer in ("tests", "business") and DATE_RE.match(s.strip()):
                add("HARDCODED_DATE", "medium", f, line, f"Fixed calendar date '{s}'; use relative dates (data aging) — "
                    f"unless it is an expected value computed against a frozen/injected clock.")
            if f.layer in ("tests", "business", "core") and BRITTLE_RE.search(f'"{s}"'):
                add("BRITTLE_LOCATOR", "medium", f, line, f"Brittle locator '{s[:60]}' (absolute/index-based).")
            if f.layer == "core" and dom_re and dom_re.search(s):
                add("DOMAIN_IN_CORE", "low" if auto_terms else "medium", f, line,
                    f"Domain term in Core literal '{s[:60]}' — business knowledge may live in Core.")

        if f.layer == "core" and dom_re:
            for i, raw in enumerate(f.lines, 1):
                code = strip_comment(raw, f.lang)
                m = re.match(r"\s*(?:def|class|function|public|private|protected|static)\s+[\w<>\[\], ]*?(\w+)", code)
                if m and dom_re.search(m.group(1)):
                    add("DOMAIN_IN_CORE", "low" if auto_terms else "medium", f, i,
                        f"Core defines '{m.group(1)}' which uses a domain term — check if it belongs in Business.")

        if f.layer == "tests":
            for line, name in no_assert:
                add("NO_ASSERTION", "high", f, line,
                    f"Test '{name}' has no visible assertion (or assertion is hidden in a helper — verify).")

    layers = {}
    for f in files:
        layers.setdefault(f.layer, []).append(f.rel)
    return files, findings, layers, edges, (domain_terms if dom_re else [])


# --------------------------------------------------------------------------- output

def to_markdown(root, files, findings, layers, edges, terms):
    out = [f"# layer_check report — `{root}`", "", f"Scanner v{VERSION}. Findings are candidates; confirm each one.", ""]
    out.append("## Layer map")
    out.append("| Layer | Files | Examples |")
    out.append("|---|---|---|")
    for name in ("tests", "business", "core", "composition", "unassigned"):
        fl = layers.get(name, [])
        ex = ", ".join(f"`{x}`" for x in fl[:3]) + (" …" if len(fl) > 3 else "")
        out.append(f"| {name} | {len(fl)} | {ex} |")
    if not layers.get("business") and not layers.get("core"):
        out += ["", "> No Business or Core layer detected: either the TAF is unlayered (scripts only) "
                    "or the folder names are not recognised — provide `--config`."]
    if layers.get("unassigned"):
        out += ["", f"> {len(layers['unassigned'])} file(s) unassigned; map them via `--config` for a complete check."]
    out += ["", "## Observed dependencies between layers", "| From → To | Imports |", "|---|---|"]
    for (a, b), n in sorted(edges.items()):
        bad = (a == "core" and b in ("business", "tests")) or (a == "business" and b == "tests")
        out.append(f"| {a} → {b}{' ⚠️' if bad else ''} | {n} |")
    if terms:
        out += ["", f"Domain terms used: {', '.join(terms[:40])}{' …' if len(terms) > 40 else ''}"]
    counts = {}
    for fd in findings:
        counts[(fd.severity, fd.rule)] = counts.get((fd.severity, fd.rule), 0) + 1
    out += ["", "## Summary by rule", "| Severity | Rule | Count |", "|---|---|---|"]
    for (sev, rule), n in sorted(counts.items(), key=lambda x: (-SEVERITY_ORDER[x[0][0]], x[0][1])):
        out.append(f"| {sev} | {rule} | {n} |")
    if not findings:
        out.append("| – | none | 0 |")
    out += ["", "## Findings"]
    for fd in sorted(findings, key=lambda x: (-SEVERITY_ORDER[x.severity], x.rule, x.path, x.line)):
        out.append(f"- **{fd.severity.upper()} {fd.rule}** `{fd.path}:{fd.line}` [{fd.layer}] — {fd.message}"
                   + (f"\n  `{fd.snippet}`" if fd.snippet else ""))
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Static layering/smell scanner for test automation frameworks.")
    ap.add_argument("root")
    ap.add_argument("--config")
    ap.add_argument("--format", choices=["md", "json"], default="md")
    ap.add_argument("--domain-terms", default="", help="comma-separated terms, or 'auto'")
    ap.add_argument("--fail-on", choices=["high", "medium", "low"], help="exit 1 if a finding of this severity or higher exists")
    a = ap.parse_args(argv)

    root = Path(a.root).resolve()
    cfg = {}
    cfg_path = Path(a.config) if a.config else root / "taf-layers.json"
    if cfg_path.exists():
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    terms = [t.strip() for t in a.domain_terms.split(",") if t.strip()] or cfg.get("domain_terms", [])
    files, findings, layers, edges, used_terms = scan(root, cfg, terms)

    if a.format == "json":
        print(json.dumps({"version": VERSION, "root": str(root),
                          "layers": layers,
                          "edges": [{"from": k[0], "to": k[1], "count": v} for k, v in edges.items()],
                          "domain_terms": used_terms,
                          "findings": [asdict(x) for x in findings]}, indent=2, ensure_ascii=False))
    else:
        print(to_markdown(root, files, findings, layers, edges, used_terms))

    if a.fail_on:
        lim = SEVERITY_ORDER[a.fail_on]
        if any(SEVERITY_ORDER[x.severity] >= lim for x in findings):
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
