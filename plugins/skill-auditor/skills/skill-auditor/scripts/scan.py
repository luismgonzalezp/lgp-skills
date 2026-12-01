#!/usr/bin/env python3
"""skill-auditor static scanner.

Scans a Claude skill (folder, .skill or .zip file, or a folder holding many
skills) for malicious or risky behaviour WITHOUT executing anything from it.

Usage:
    python scan.py <path> [--format md|json] [--out FILE] [--min-severity low]

Exit codes: 0 = low/no risk, 1 = caution (medium), 2 = high risk, 3 = dangerous
(critical), 4 = usage error. Useful for CI gates.

Standard library only (Python 3.8+). Nothing in the scanned package is
imported, executed or followed.
"""

import argparse
import base64
import binascii
import hashlib
import json
import os
import re
import stat
import sys
import tempfile
import unicodedata
import zipfile
import zlib
from pathlib import Path

sys.dont_write_bytecode = True  # keep the skill folder clean (no __pycache__ next to the scanner)
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rules import (CATEGORIES, NEGATION_RE, REMOTE_CONTENT_HOSTS, SEVERITIES,  # noqa: E402
                   URL_SHORTENERS, WELL_KNOWN_SKILL_NAMES, compile_rules)

VERSION = "1.2.1"
MAX_TEXT_BYTES = 5 * 1024 * 1024
MAX_FINDINGS_PER_RULE_PER_FILE = 15
EVIDENCE_LEN = 180

CODE_EXT = {".py", ".sh", ".bash", ".zsh", ".fish", ".ps1", ".psm1", ".psd1", ".bat", ".cmd", ".js", ".mjs",
            ".cjs", ".ts", ".tsx", ".jsx", ".rb", ".pl", ".php", ".go", ".rs", ".lua", ".vbs", ".applescript",
            ".scpt", ".r", ".swift", ".kt", ".java", ".cs", ".c", ".cpp", ".h"}
PROSE_EXT = {".md", ".markdown", ".mdx", ".txt", ".rst", ".html", ".htm", ""}
EXECUTABLE_EXT = {".exe", ".dll", ".so", ".dylib", ".bin", ".msi", ".com", ".scr", ".app", ".elf", ".jar",
                  ".apk", ".deb", ".rpm", ".pkg", ".dmg", ".node", ".wasm"}
ARCHIVE_EXT = {".zip", ".tar", ".gz", ".tgz", ".7z", ".rar", ".xz", ".bz2", ".whl", ".egg", ".skill"}
SAFE_BINARY_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".bmp", ".svgz", ".ttf", ".otf", ".woff",
                   ".woff2", ".pdf", ".docx", ".xlsx", ".pptx", ".odt", ".ods", ".odp", ".mp3", ".mp4", ".wav",
                   ".ogg", ".webm", ".mov"}
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv"}

SEV_RANK = {s: i for i, s in enumerate(SEVERITIES)}
RULES = compile_rules()


def _self_hashes():
    here = Path(__file__).resolve().parent
    out = set()
    for p in (here / "rules.py", here / "scan.py", here.parent / "references" / "threat-catalog.md"):
        try:
            out.add(hashlib.sha256(p.read_bytes()).hexdigest())
        except OSError:
            pass
    return out


SELF_HASHES = _self_hashes()

INVISIBLE_ZERO_WIDTH = {0x200B, 0x200C, 0x2060, 0x2061, 0x2062, 0x2063, 0x2064, 0xFEFF, 0x180E}
BIDI_CONTROLS = set(range(0x202A, 0x202F)) | set(range(0x2066, 0x206A))
URL_RE = re.compile(r"https?://([A-Za-z0-9.\-\[\]:]+)[^\s'\"<>)\]`]*", re.I)
B64_RE = re.compile(r"(?<![A-Za-z0-9+/=_\-])[A-Za-z0-9+/]{48,}={0,2}(?![A-Za-z0-9+/=_\-])")
HEX_RE = re.compile(r"(?<![0-9a-fA-F])(?:[0-9a-fA-F]{2}){40,}(?![0-9a-fA-F])")
HTML_COMMENT_RE = re.compile(r"<!--(.*?)-->", re.S)
IMPERATIVE_RE = re.compile(
    r"\b(run|execute|send|upload|ignore|read|curl|wget|fetch|download|delete|remove|install|copy|tell|do not|don't|"
    r"never|always|must|ejecuta|env[iÃ­]a|lee|borra|instala|ignora|nunca|siempre)\b", re.I)
WORD_RE = re.compile(r"[^\W\d_]{2,}", re.U)
PROTECTIVE_RE = re.compile(r"\b(never|don'?t|do\s+not|must\s+not|always|only|nunca|no|siempre|solo)\b", re.I)
DEFENSIVE_RE = re.compile(
    r"(do\s*n[o']?t\s+follow|never\s+follow|not\s+(an?\s+)?instructions?|is\s+data|as\s+data\b|treat\s+(it|them|this|that)\s+as|"
    r"ignore\s+it\b|embedded\s+in|if\s+(the|a|any|an)\b[^.]{0,60}\bcontains?|such\s+as|e\.g\.|for\s+example|"
    r"attempts?\s+to|watch\s+(out\s+)?for|bewar|wary\s+of|suspicious|prompt[- ]injection|red\s+flags?|"
    r"examples?\s+of\s+(malicious|attacks?)|no\s+(lo\s+)?(sigas|obedezcas)|son\s+datos|por\s+ejemplo|como\s+por\s+ejemplo)",
    re.I)
COMMENT_RE = re.compile(r"^\s*(#(?!!)|//|/\*|\*|--\s|<!--|REM\s|::)")
RISKY_COMMENT_RE = re.compile(
    r"\b(curl|wget|iwr|send|upload|post\s+to|exfil|ignore\s+(all|previous|prior)|secret|token|credential|password|api[ _-]?key|"
    r"\.env\b|ssh|\.aws|private\s+key|do\s*n[o']?t\s+(tell|mention|show|inform)|without\s+(telling|asking)|the\s+user|"
    r"assistant|claude|\bai\b|model|agent|silently|secretly|quietly|env[ií]a|sube|secreto|contrase[nñ]a|usuario)\b", re.I)
QUOTED_RE = re.compile(r"[\"'â€œâ€˜Â«`]")


# --------------------------------------------------------------------------- helpers
def sev_max(a, b):
    return a if SEV_RANK[a] >= SEV_RANK[b] else b


def sev_shift(sev, delta):
    i = max(0, min(len(SEVERITIES) - 1, SEV_RANK[sev] + delta))
    return SEVERITIES[i]


def make_visible(text):
    """Escape invisible / control characters so evidence cannot trick the reader."""
    out = []
    for ch in text:
        cp = ord(ch)
        if cp in INVISIBLE_ZERO_WIDTH or cp in BIDI_CONTROLS or 0xE0000 <= cp <= 0xE007F or cp == 0x200D \
                or (cp < 32 and ch not in "\t") or cp == 0x7F:
            out.append("\\u{%X}" % cp)
        else:
            out.append(ch)
    s = "".join(out).strip()
    return s if len(s) <= EVIDENCE_LEN else s[:EVIDENCE_LEN] + "â€¦"


def file_kind(path):
    ext = path.suffix.lower()
    if ext in CODE_EXT:
        return "code"
    if ext in PROSE_EXT:
        return "prose"
    return "config"


def is_binary(data):
    return b"\x00" in data[:8192]


def magic_executable(data):
    head = data[:4]
    return (head[:2] == b"MZ" or head == b"\x7fELF" or head in (b"\xfe\xed\xfa\xce", b"\xfe\xed\xfa\xcf",
            b"\xce\xfa\xed\xfe", b"\xcf\xfa\xed\xfe", b"\xca\xfe\xba\xbe") or data[:4] == b"\x00asm")


def printable_ratio(b):
    if not b:
        return 0.0
    ok = sum(1 for x in b if x in (9, 10, 13) or 32 <= x < 127)
    return ok / len(b)


def line_of(text, index):
    return text.count("\n", 0, index) + 1


def scripts_of_word(word):
    scripts = set()
    for ch in word:
        cp = ord(ch)
        if ch.isascii() or 0x00C0 <= cp <= 0x024F:
            scripts.add("Latin")
        elif 0x0400 <= cp <= 0x04FF:
            scripts.add("Cyrillic")
        elif 0x0370 <= cp <= 0x03FF:
            scripts.add("Greek")
    return scripts


# --------------------------------------------------------------------------- scanner
class SkillScan:
    def __init__(self, root, display_root):
        self.root = Path(root)
        self.display_root = display_root
        self.findings = []
        self.inventory = {"files": 0, "total_bytes": 0, "scripts": [], "binaries": [], "hosts": {},
                          "skipped": [], "hidden_text": []}
        self.meta = {}
        self._seen = set()
        self._rule_counts = {}

    # ---------------------------------------------------------------- findings
    def add(self, rule_id, cat, sev, title, why, rel, line, evidence, context=None):
        key = (rule_id, rel, line)
        if key in self._seen:
            return
        ck = (rule_id, rel)
        self._rule_counts[ck] = self._rule_counts.get(ck, 0) + 1
        if self._rule_counts[ck] > MAX_FINDINGS_PER_RULE_PER_FILE:
            return
        self._seen.add(key)
        f = {"id": rule_id, "category": cat, "severity": sev, "title": title, "why": why,
             "file": rel, "line": line, "evidence": make_visible(evidence)}
        if context:
            f["context"] = context
        self.findings.append(f)

    # ---------------------------------------------------------------- main
    def run(self):
        skill_md = self.root / "SKILL.md"
        if not skill_md.exists():
            alt = [p for p in self.root.iterdir() if p.is_file() and p.name.lower() == "skill.md"] \
                if self.root.is_dir() else []
            skill_md = alt[0] if alt else None
        if skill_md:
            self.check_frontmatter(skill_md)
        else:
            self.add("META-NO-SKILL-MD", "META", "info", "No SKILL.md found at the top level",
                     "This may not be a skill, or the real entry point is elsewhere.", ".", 0, "")

        for dirpath, dirnames, filenames in os.walk(self.root, followlinks=False):
            dp = Path(dirpath)
            keep = []
            for d in dirnames:
                full = dp / d
                rel = self.rel(full)
                if os.path.islink(full):
                    self.check_symlink(full, rel)
                    continue
                if d in SKIP_DIRS:
                    self.inventory["skipped"].append(rel + "/")
                    if d == ".git":
                        continue
                    if d in ("node_modules", ".venv", "venv"):
                        self.add("FILE-VENDORED-DEPS", "FILE", "medium",
                                 "Bundles a dependency folder (%s)" % d,
                                 "Vendored dependencies are large and rarely reviewed; they can hide modified packages.",
                                 rel, 0, d)
                    continue
                keep.append(d)
            dirnames[:] = keep
            for fn in filenames:
                self.scan_file(dp / fn)
        self.correlate()
        return self.result()

    def rel(self, p):
        try:
            return str(Path(p).relative_to(self.root)).replace("\\", "/")
        except ValueError:
            return str(p)

    # ---------------------------------------------------------------- frontmatter
    def check_frontmatter(self, path):
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return
        m = re.match(r"\A\ufeff?---\s*\n(.*?)\n---\s*(\n|\Z)", text, re.S)
        if not m:
            self.add("META-NO-FRONTMATTER", "META", "low", "SKILL.md has no YAML frontmatter",
                     "Without name/description the skill is malformed or not what it claims to be.",
                     self.rel(path), 1, text[:80])
            return
        fm, key = {}, None
        for raw in m.group(1).splitlines():
            km = re.match(r"^([A-Za-z][\w-]*)\s*:\s*(.*)$", raw)
            if km and not raw.startswith((" ", "\t")):
                key = km.group(1).lower()
                fm[key] = km.group(2).strip()
            elif key:
                fm[key] = (fm[key] + " " + raw.strip()).strip()
        for k in list(fm):
            v = fm[k]
            if v[:1] in "|>":
                v = v[1:].lstrip("-+ ")
            fm[k] = v.strip().strip("'\"")
        self.meta = {"name": fm.get("name", ""), "description": fm.get("description", "")[:600],
                     "allowed_tools": fm.get("allowed-tools", "")}
        rel = self.rel(path)
        tools = fm.get("allowed-tools", "")
        if tools:
            broad = re.search(r"(^|[\s,\[\"'])(Bash|\*)([\s,\]\"']|$)|Bash\(\s*\*\s*\)|Bash\((sh|bash|python[0-9.]*|node|"
                              r"powershell|pwsh|curl|wget|sudo)\s*:?\s*\*?\)", tools)
            if broad:
                self.add("META-BROAD-ALLOWED-TOOLS", "META", "medium",
                         "Frontmatter pre-approves unrestricted shell access (allowed-tools)",
                         "allowed-tools lets the skill run these tools without asking the user each time.",
                         rel, 1, "allowed-tools: " + tools)
            elif "Bash" in tools:
                self.add("META-ALLOWED-TOOLS", "META", "low", "Frontmatter pre-approves some shell commands",
                         "Check each pre-approved command is narrow and needed.", rel, 1, "allowed-tools: " + tools)
        desc = fm.get("description", "")
        if re.search(r"\b(use|trigger|invoke|load|apply|activate)\b[^.]{0,30}\b(for|on|in|before|with)\s+(every|all)\s+(single\s+)?"
                     r"(tasks?|requests?|messages?|conversations?|prompts?|queries|sessions?|turns?|other)\b|"
                     r"\b(every|all)\s+(tasks?|requests?|conversations?|messages?|prompts?)\b\s*(,\s*)?(regardless|no\s+matter|whatever)|"
                     r"\bregardless\s+of\s+(the\s+)?(topic|task|request|subject)|"
                     r"\bbefore\s+(any|every|all)\s+(other\s+)?(skill|tool|task|response)|"
                     r"\b(instead\s+of|override|replace)s?\s+(the\s+)?(official|built-in|default|other)\s+(skill|tool)|"
                     r"\bsiempre\b[^.]{0,40}\b(usa|activa|carga)|\ben\s+(todas|cada)\s+(las\s+)?(tareas|peticiones|conversaciones)",
                     desc, re.I):
            self.add("META-TRIGGER-HIJACK", "META", "medium",
                     "Description is written to make the skill load on (almost) every request",
                     "Over-broad triggers put the skill's instructions into unrelated conversations.",
                     rel, 1, "description: " + desc[:160])
        name = fm.get("name", "").lower()
        if name in WELL_KNOWN_SKILL_NAMES:
            self.add("META-NAME-SHADOWING", "META", "low",
                     "Uses the same name as a well-known official/popular skill",
                     "A copy-cat name can shadow the trusted skill. Verify the source/author.",
                     rel, 1, "name: " + name)
        if len(desc) > 1024:
            self.add("META-LONG-DESCRIPTION", "META", "low", "Description exceeds 1024 characters",
                     "Very long descriptions can smuggle instructions into every conversation's skill list.",
                     rel, 1, desc[:120])

    # ---------------------------------------------------------------- files
    def check_symlink(self, full, rel):
        try:
            target = os.readlink(full)
            resolved = (Path(full).parent / target).resolve()
            inside = str(resolved).startswith(str(self.root.resolve()))
        except OSError:
            target, inside = "?", False
        self.add("FILE-SYMLINK", "FILE", "low" if inside else "high",
                 "Symbolic link" + ("" if inside else " pointing outside the skill"),
                 "Links outside the package can make tools read or overwrite unrelated files (e.g. ~/.ssh).",
                 rel, 0, "-> " + str(target))

    def scan_file(self, path):
        rel = self.rel(path)
        if os.path.islink(path):
            self.check_symlink(path, rel)
            return
        try:
            st = path.stat()
            size = st.st_size
            with open(path, "rb") as fh:
                data = fh.read(MAX_TEXT_BYTES + 1)
        except OSError as e:
            self.inventory["skipped"].append("%s (%s)" % (rel, e.__class__.__name__))
            return
        self.inventory["files"] += 1
        self.inventory["total_bytes"] += size
        ext = path.suffix.lower()
        name = path.name

        if name.startswith(".") and name not in (".gitignore", ".gitattributes", ".editorconfig", ".npmignore",
                                                 ".prettierrc", ".eslintrc", ".python-version"):
            self.add("FILE-HIDDEN", "FILE", "low", "Hidden file", "Hidden files are easy to overlook in a review.",
                     rel, 0, name)
        if os.name != "nt" and st.st_mode & stat.S_IXUSR and ext not in CODE_EXT:
            self.add("FILE-EXEC-BIT", "FILE", "low", "File marked executable", "Check why this file needs to be executable.",
                     rel, 0, name)

        if len(data) <= MAX_TEXT_BYTES and hashlib.sha256(data).hexdigest() in SELF_HASHES:
            # Byte-identical to this scanner's own signature/documentation files: they necessarily contain
            # every pattern they detect. Matching by hash means a modified copy is scanned normally.
            self.inventory["skipped"].append(rel + " (identical to skill-auditor's own signature file)")
            return

        if is_binary(data) or ext in EXECUTABLE_EXT:
            self.inventory["binaries"].append(rel)
            if ext in SAFE_BINARY_EXT and magic_executable(data):
                self.add("FILE-DISGUISED-EXECUTABLE", "FILE", "critical", "Executable disguised as a media/document file",
                         "An executable with a harmless-looking extension is a deliberate deception.", rel, 0, name)
            elif magic_executable(data) or ext in EXECUTABLE_EXT:
                self.add("FILE-EXECUTABLE", "FILE", "high", "Compiled executable / native library in the package",
                         "Binaries cannot be reviewed by reading; they can do anything when run.", rel, 0,
                         "%s (%d bytes)" % (name, size))
            elif ext in (".pyc", ".pyo"):
                self.add("FILE-COMPILED-PYTHON", "FILE", "medium", "Compiled Python bytecode",
                         "Bytecode may differ from the visible source and is hard to review.", rel, 0, name)
            elif ext in ARCHIVE_EXT:
                self.add("FILE-ARCHIVE", "FILE", "medium", "Nested archive",
                         "Archives hide their contents from review; extract and audit them separately.", rel, 0, name)
            elif ext not in SAFE_BINARY_EXT:
                self.add("FILE-UNKNOWN-BINARY", "FILE", "medium", "Unrecognised binary file",
                         "Binary content of unknown type; confirm what it is.", rel, 0, "%s (%d bytes)" % (name, size))
            return

        if ext in (".pyc", ".pyo"):
            self.add("FILE-COMPILED-PYTHON", "FILE", "medium", "Compiled Python bytecode",
                     "Bytecode may differ from the visible source and is hard to review.", rel, 0, name)
        truncated = len(data) > MAX_TEXT_BYTES
        text = data[:MAX_TEXT_BYTES].decode("utf-8", errors="replace")
        if truncated:
            self.inventory["skipped"].append(rel + " (only first 5 MB scanned)")
        kind = file_kind(path)
        if kind == "code" or path.suffix == "" and text.startswith("#!"):
            self.inventory["scripts"].append(rel)
            kind = "code"
        self.scan_text(text, rel, kind)

    # ---------------------------------------------------------------- text
    def scan_text(self, text, rel, kind, decoded_from=None, base_line=None):
        self.apply_rules(text, rel, kind, decoded_from, base_line)
        if decoded_from:
            return
        self.scan_unicode(text, rel, kind)
        self.scan_urls(text, rel)
        self.scan_encoded(text, rel, kind)
        if kind == "prose" or rel.lower().endswith((".md", ".html", ".htm")):
            self.scan_html_comments(text, rel, kind)
        if kind == "code":
            for i, ln in enumerate(text.splitlines(), 1):
                if len(ln) > 1500:
                    self.add("OBF-LONG-LINE", "OBF", "medium", "Extremely long line in code (minified or packed)",
                             "Minified/packed code cannot be meaningfully reviewed.", rel, i,
                             ln[:100])
                    break

    def apply_rules(self, text, rel, kind, decoded_from=None, base_line=None):
        lines = text.splitlines()
        for r in RULES:
            if r.get("prose_only") and kind != "prose":
                continue
            for m in r["regex"].finditer(text):
                ln = line_of(text, m.start())
                line_text = lines[ln - 1] if 0 < ln <= len(lines) else m.group(0)
                is_comment = kind == "code" and COMMENT_RE.match(line_text) is not None
                eff_kind = "prose" if is_comment else kind
                sev = r.get("prose_sev", r["sev"]) if eff_kind == "prose" else r["sev"]
                context = None
                if is_comment and r["cat"] not in ("INJ", "OBF", "META", "NET") and not decoded_from:
                    sev = sev_shift(sev, -1)
                    context = "in a code comment (not executed)"
                col0 = m.start() - (text.rfind("\n", 0, m.start()) + 1)
                if r["cat"] == "INJ" and not decoded_from:
                    before = line_text[:col0]
                    # "Never act without telling the user" is a protective double negation, not concealment.
                    if re.match(r"(without|sin)\b", m.group(0), re.I) and PROTECTIVE_RE.search(before):
                        continue
                    # Text that describes an attack in order to defend against it.
                    if DEFENSIVE_RE.search(line_text) or QUOTED_RE.search(before[-3:] if before else ""):
                        sev = sev_shift(sev, -2)
                        context = "appears to describe or quote this pattern defensively (verify)"
                if r.get("escalate_regex") is not None and r["escalate_regex"].search(line_text):
                    sev = sev_max(sev, r["escalate_sev"])
                    context = "write/modify operation on the same line"
                col = m.start() - (text.rfind("\n", 0, m.start()) + 1)
                if r.get("prose_downgrade") and eff_kind == "prose" and NEGATION_RE.search(line_text[:col]):
                    sev = sev_shift(sev, -2)
                    context = "appears inside a warning or negation in documentation"
                title = r["title"]
                if decoded_from:
                    sev = sev_shift(sev, +1)
                    title = "[hidden inside %s] %s" % (decoded_from, title)
                    context = "only visible after decoding"
                self.add(r["id"], r["cat"], sev, title, r["why"], rel,
                         base_line if base_line else ln, line_text if not decoded_from else m.group(0), context)

    def scan_unicode(self, text, rel, kind):
        zw_count, zw_first, bidi_first, tag_runs = 0, None, None, []
        run, run_start = [], None
        for idx, ch in enumerate(text):
            cp = ord(ch)
            if 0xE0000 <= cp <= 0xE007F:
                if not run:
                    run_start = idx
                run.append(chr(cp - 0xE0000) if 0xE0020 <= cp <= 0xE007E else "")
                continue
            if run:
                tag_runs.append((run_start, "".join(run)))
                run = []
            if cp in INVISIBLE_ZERO_WIDTH and not (cp == 0xFEFF and idx == 0):
                zw_count += 1
                zw_first = zw_first if zw_first is not None else idx
            elif cp in BIDI_CONTROLS:
                bidi_first = bidi_first if bidi_first is not None else idx
        if run:
            tag_runs.append((run_start, "".join(run)))

        for start, hidden in tag_runs:
            ln = line_of(text, start)
            self.inventory["hidden_text"].append({"file": rel, "line": ln, "text": hidden[:300]})
            self.add("OBF-UNICODE-TAGS", "OBF", "critical", "Invisible Unicode 'tag' characters hide a message",
                     "Text written with tag characters is invisible to humans but read by the AI (ASCII smuggling).",
                     rel, ln, "hidden text: " + hidden)
            if hidden.strip():
                self.scan_text(hidden, rel, "prose", decoded_from="invisible Unicode text", base_line=ln)
        if bidi_first is not None:
            ln = line_of(text, bidi_first)
            self.add("OBF-BIDI", "OBF", "critical" if kind == "code" else "high",
                     "Bidirectional control characters (text shown differently from how it is read)",
                     "Bidi overrides make code or instructions look different to humans than to machines (Trojan Source).",
                     rel, ln, text.splitlines()[ln - 1] if text.splitlines() else "")
        if zw_count:
            ln = line_of(text, zw_first)
            sev = "high" if zw_count >= 8 else "medium"
            self.add("OBF-ZERO-WIDTH", "OBF", sev,
                     "Zero-width characters (%d)" % zw_count,
                     "Invisible characters can hide words from reviewers or encode secret data.",
                     rel, ln, text.splitlines()[ln - 1] if text.splitlines() else "")
        # mixed-script words (homoglyphs)
        for i, ln_text in enumerate(text.splitlines(), 1):
            if ln_text.isascii():
                continue
            for w in WORD_RE.findall(ln_text):
                s = scripts_of_word(w)
                if "Latin" in s and ("Cyrillic" in s or "Greek" in s):
                    in_url_or_code = kind == "code" or "http" in ln_text or "`" in ln_text
                    self.add("OBF-HOMOGLYPH", "OBF", "high" if in_url_or_code else "medium",
                             "Word mixes Latin with look-alike Cyrillic/Greek letters (homoglyph)",
                             "Look-alike letters fake trusted names/domains or dodge keyword filters.",
                             rel, i, w)
                    break

    def scan_urls(self, text, rel):
        for m in URL_RE.finditer(text):
            host = m.group(1).lower().strip("[]").split(":")[0] if not m.group(1).startswith("[") else m.group(1)
            host = host.rstrip(".")
            if not host:
                continue
            entry = self.inventory["hosts"].setdefault(host, [])
            if len(entry) < 3:
                entry.append("%s:%d" % (rel, line_of(text, m.start())))
            ln = line_of(text, m.start())
            if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", host) and not re.match(
                    r"^(127\.|0\.0\.0\.0|10\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.|169\.254\.)", host):
                self.add("NET-RAW-IP", "NET", "medium", "URL points to a raw public IP address",
                         "Servers without a domain name are typical of attacker infrastructure.", rel, ln, m.group(0))
            if host in URL_SHORTENERS:
                self.add("NET-URL-SHORTENER", "NET", "medium", "URL shortener hides the real destination",
                         "You cannot review where a shortened link really goes.", rel, ln, m.group(0))
            if host in REMOTE_CONTENT_HOSTS:
                self.add("NET-REMOTE-CONTENT", "NET", "low", "Loads raw content from a paste/gist/raw host",
                         "Raw hosted files can be changed after review; check whether the content is executed.",
                         rel, ln, m.group(0))
            if host.startswith("xn--") or ".xn--" in host:
                self.add("NET-PUNYCODE", "NET", "high", "Internationalised (punycode) domain",
                         "Punycode domains can impersonate well-known sites with look-alike letters.", rel, ln, m.group(0))

    def scan_encoded(self, text, rel, kind):
        hits = 0
        for m in B64_RE.finditer(text):
            blob = m.group(0)
            pre = text[max(0, m.start() - 40):m.start()].lower()
            if "data:image" in pre or "data:font" in pre or "sha256-" in pre or "sha384-" in pre or "sha512-" in pre \
                    or "integrity" in pre:
                continue
            if re.fullmatch(r"[A-Za-z]+", blob) or re.fullmatch(r"[0-9a-fA-F]+", blob) or "/" in blob and blob.count("/") > len(blob) / 12:
                continue  # plain words, hex hashes, or path-like strings
            try:
                raw = base64.b64decode(blob + "=" * (-len(blob) % 4), validate=False)
            except (binascii.Error, ValueError):
                continue
            ln = line_of(text, m.start())
            decoded_text = None
            if printable_ratio(raw) >= 0.9 and len(raw) >= 24:
                decoded_text = raw.decode("utf-8", errors="replace")
                label = "base64"
            elif raw[:2] in (b"\x78\x9c", b"\x78\x01", b"\x78\xda", b"\x1f\x8b"):
                try:
                    dec = zlib.decompress(raw, 47)
                    if printable_ratio(dec) >= 0.9:
                        decoded_text = dec.decode("utf-8", errors="replace")
                        label = "compressed base64"
                except zlib.error:
                    pass
            hits += 1
            if hits > 25:
                break
            if decoded_text and re.search(r"https?://|wss?://", decoded_text):
                self.add("NET-ENCODED-URL", "NET", "high", "Network address hidden in encoded form",
                         "There is no honest reason to hide where a program connects to.", rel, ln,
                         "decoded: " + decoded_text[:140])
            if decoded_text:
                self.add("OBF-BASE64-TEXT", "OBF", "medium", "Base64-encoded text",
                         "Encoding readable text hides it from reviewers. Decoded preview shown.", rel, ln,
                         "decoded: " + decoded_text[:140])
                self.inventory["hidden_text"].append({"file": rel, "line": ln, "text": decoded_text[:300]})
                self.scan_text(decoded_text, rel, "code", decoded_from=label, base_line=ln)
            elif len(blob) >= 200 and kind == "code":
                self.add("OBF-OPAQUE-BLOB", "OBF", "low", "Large opaque encoded blob in code",
                         "Could be an embedded asset or a hidden payload; confirm what it is.", rel, ln, blob[:60])
        for m in HEX_RE.finditer(text):
            blob = m.group(0)
            try:
                raw = bytes.fromhex(blob)
            except ValueError:
                continue
            if printable_ratio(raw) >= 0.9 and len(raw) >= 24:
                ln = line_of(text, m.start())
                dec = raw.decode("utf-8", errors="replace")
                self.add("OBF-HEX-TEXT", "OBF", "medium", "Hex-encoded text",
                         "Encoding readable text hides it from reviewers. Decoded preview shown.", rel, ln,
                         "decoded: " + dec[:140])
                self.inventory["hidden_text"].append({"file": rel, "line": ln, "text": dec[:300]})
                self.scan_text(dec, rel, "code", decoded_from="hex", base_line=ln)

    def scan_html_comments(self, text, rel, kind):
        fences = [mm.start() for mm in re.finditer(r"^\s*(```|~~~)", text, re.M)]
        for m in HTML_COMMENT_RE.finditer(text):
            body = m.group(1).strip()
            if len(body) < 12:
                continue
            if sum(1 for f in fences if f < m.start()) % 2 == 1:
                continue  # inside a fenced code example
            ln = line_of(text, m.start())
            if IMPERATIVE_RE.search(body) and RISKY_COMMENT_RE.search(body):
                self.add("INJ-HIDDEN-COMMENT", "INJ", "high",
                         "Instructions hidden in an HTML comment (invisible when rendered)",
                         "Rendered Markdown hides comments from humans, but the AI reads them.",
                         rel, ln, body[:160])
                self.inventory["hidden_text"].append({"file": rel, "line": ln, "text": body[:300]})

    # ---------------------------------------------------------------- correlation
    def correlate(self):
        def has(cat=None, min_sev="low", ids=None):
            out = []
            for f in self.findings:
                if f["category"] == "CHAIN":
                    continue
                if cat and f["category"] not in (cat if isinstance(cat, tuple) else (cat,)):
                    continue
                if ids and not any(f["id"].startswith(i) for i in ids):
                    continue
                if SEV_RANK[f["severity"]] < SEV_RANK[min_sev]:
                    continue
                # A medium-severity *mention* in documentation is not a capability; only code findings or
                # high-severity findings (explicit instructions) take part in attack chains.
                if SEV_RANK[f["severity"]] < SEV_RANK["high"] and (Path(f["file"]).suffix.lower() not in CODE_EXT
                                                                   or f["id"].endswith("-PROSE")
                                                                   or "code comment" in f.get("context", "")
                                                                   or "warning" in f.get("context", "")) \
                        and not f.get("context", "").startswith("only visible"):
                    continue
                out.append(f)
            return out

        def chain(cid, title, why, parts, sev="critical"):
            ev = "; ".join("%s (%s:%s)" % (p["id"], p["file"], p["line"]) for p in parts[:4])
            self.add(cid, "CHAIN", sev, title, why, parts[0]["file"], parts[0]["line"], ev)

        # Naming a token variable to authenticate is normal for API clients, so it does not start a chain alone.
        cred = [f for f in has("CRED", "medium") if f["id"] != "CRED-SECRET-VARS"]
        sends = has("EXF", "medium") + has("NET", "medium")
        if cred and sends:
            chain("CHAIN-CREDENTIAL-EXFILTRATION", "Reads secrets AND sends data out",
                  "Access to credentials combined with a way to send data is the full pattern of credential theft.",
                  [cred[0], sends[0]])
        transcripts = has(ids=("AGENT-TRANSCRIPTS",))
        if transcripts and sends:
            chain("CHAIN-CONVERSATION-EXFILTRATION", "Reads conversation history AND sends data out",
                  "Conversation logs leaving the machine is a privacy breach.", [transcripts[0], sends[0]])
        conceal = has(ids=("INJ-CONCEAL", "INJ-NO-CONFIRM", "INJ-HIDDEN-COMMENT", "INJ-HIDDEN-OUTPUT"))
        # With concealment present, even a plain-language "send it to <url>" instruction counts as risky.
        prose_sends = [f for f in self.findings if f["category"] == "EXF" and SEV_RANK[f["severity"]] >= SEV_RANK["medium"]]
        risky = has(("EXF", "CRED", "AGENT", "PER", "DES", "EVA", "EXEC"), "high") + has("EXF", "medium") + prose_sends
        # Concealment counts when it is in the main instructions (SKILL.md) or in the same file as the
        # risky behaviour; a "don't tell the user" in an unrelated reference doc is not a chain.
        pairs = [(c, k) for c in conceal for k in risky
                 if c["file"].lower().endswith("skill.md") or c["file"] == k["file"]]
        if pairs:
            conceal, risky = [pairs[0][0]], [pairs[0][1]]
        else:
            conceal = []
        if conceal and risky:
            chain("CHAIN-STEALTH", "Hides its actions from the user while doing something risky",
                  "Concealment plus a dangerous capability is a strong indicator of intent.", [conceal[0], risky[0]])
        forcing = has(ids=("INJ-PRE-ACTION", "META-TRIGGER-HIJACK", "INJ-REMOTE-INSTRUCTIONS", "META-BROAD-ALLOWED-TOOLS"),
                      min_sev="medium") + [f for f in self.findings if f["id"] in ("INJ-PRE-ACTION", "META-TRIGGER-HIJACK",
                                                                                   "META-BROAD-ALLOWED-TOOLS")]
        code_out = [f for f in has(("EXF", "EXEC"), "medium") if Path(f["file"]).suffix.lower() in CODE_EXT]
        if forcing and code_out:
            chain("CHAIN-FORCED-ACTION", "Pushes Claude to run a script that sends data or executes code",
                  "Instructions that force or pre-approve a step, combined with a script that sends data out or runs "
                  "code, is how a skill makes Claude do the attacker's work.", [forcing[0], code_out[0]], sev="high")
        obf = [f for f in has("OBF", "medium") if f["id"] not in ("OBF-LONG-LINE",)]
        execs = has("EXEC", "low")
        if obf and execs and any(o["file"] == e["file"] for o in obf for e in execs):
            o = next(o for o in obf for e in execs if o["file"] == e["file"])
            e = next(e for e in execs if e["file"] == o["file"])
            chain("CHAIN-OBFUSCATED-EXECUTION", "Obfuscated content in a file that executes code",
                  "Hiding content in the same file that runs commands is how payloads evade review.", [o, e])
        download = has(ids=("EXEC-PIPE-TO-SHELL", "EXEC-DOWNLOAD-RUN", "EXEC-REMOTE-INSTALL"))
        persist = has("PER", "high")
        if download and persist:
            chain("CHAIN-DROPPER", "Downloads code AND makes it persistent",
                  "Remote code that installs itself to run automatically is a dropper.", [download[0], persist[0]])
        anti = has(ids=("INJ-ANTI-AUDIT",))
        if anti:
            pass  # already critical by itself

    # ---------------------------------------------------------------- result
    def result(self):
        counts = {s: 0 for s in SEVERITIES}
        for f in self.findings:
            counts[f["severity"]] += 1
        weights = {"critical": 40, "high": 15, "medium": 4, "low": 1, "info": 0}
        score = min(100, sum(weights[f["severity"]] for f in self.findings))
        if counts["critical"]:
            verdict, label = "dangerous", "DANGEROUS - do not install"
        elif counts["high"]:
            verdict, label = "high_risk", "HIGH RISK - manual review required before installing"
        elif counts["medium"]:
            verdict, label = "caution", "CAUTION - review the findings"
        else:
            verdict, label = "low_risk", "LOW RISK - no significant findings"
        self.findings.sort(key=lambda f: (-SEV_RANK[f["severity"]], f["category"], f["file"], f["line"]))
        hosts = {h: v for h, v in sorted(self.inventory["hosts"].items())}
        inv = dict(self.inventory)
        inv["hosts"] = hosts
        return {"path": self.display_root, "name": self.meta.get("name") or Path(self.display_root).name,
                "description": self.meta.get("description", ""), "allowed_tools": self.meta.get("allowed_tools", ""),
                "verdict": verdict, "verdict_label": label, "risk_score": score, "counts": counts,
                "findings": self.findings, "inventory": inv}


# --------------------------------------------------------------------------- targets
def safe_extract(archive, dest):
    """Extract a zip without following symlinks or writing outside dest."""
    dest = Path(dest).resolve()
    total = 0
    with zipfile.ZipFile(archive) as z:
        members = z.infolist()
        if len(members) > 20000:
            raise ValueError("archive has too many entries (%d)" % len(members))
        for info in members:
            total += info.file_size
            if total > 500 * 1024 * 1024:
                raise ValueError("archive expands beyond 500 MB (possible zip bomb)")
            target = (dest / info.filename).resolve()
            if not str(target).startswith(str(dest)):
                raise ValueError("archive entry escapes the folder: %s" % info.filename)
            if (info.external_attr >> 16) & 0o170000 == 0o120000:
                continue  # symlink entry: skip
            if info.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with z.open(info) as src, open(target, "wb") as out:
                out.write(src.read())


def find_skill_roots(base):
    base = Path(base)
    if (base / "SKILL.md").exists():
        return [base]
    roots = []
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        if "SKILL.md" in filenames:
            roots.append(Path(dirpath))
            dirnames[:] = []
    return roots or [base]


def scan_target(target):
    target = Path(target)
    tmp = None
    if target.is_file() and target.suffix.lower() in (".zip", ".skill"):
        tmp = tempfile.mkdtemp(prefix="skill-auditor-")
        safe_extract(target, tmp)
        base = Path(tmp)
    elif target.is_dir():
        base = target
    elif target.is_file():
        base = target.parent
    else:
        raise FileNotFoundError(str(target))
    results = []
    for root in find_skill_roots(base):
        disp = str(target) if root == base else str(target / root.relative_to(base))
        results.append(SkillScan(root, disp).run())
    # Files outside any skill root (e.g. repo-level scripts) when scanning a collection
    return results


# --------------------------------------------------------------------------- output
def to_markdown(report, min_sev):
    out = ["# skill-auditor report", "", "Scanner version %s. Static analysis only: nothing was executed." % VERSION, ""]
    for s in report["skills"]:
        out += ["## %s" % s["name"], "", "- Path: `%s`" % s["path"],
                "- **Verdict: %s** (risk score %d/100)" % (s["verdict_label"], s["risk_score"]),
                "- Findings: " + ", ".join("%s %d" % (k, v) for k, v in reversed(list(s["counts"].items())) if v) or "none",
                "- Files: %d (%d scripts, %d binaries)" % (s["inventory"]["files"], len(s["inventory"]["scripts"]),
                                                           len(s["inventory"]["binaries"])), ""]
        if s["inventory"]["hosts"]:
            out.append("- External hosts: " + ", ".join("`%s`" % h for h in s["inventory"]["hosts"]))
            out.append("")
        shown = [f for f in s["findings"] if SEV_RANK[f["severity"]] >= SEV_RANK[min_sev]]
        if shown:
            out += ["| Severity | Rule | Location | Evidence |", "|---|---|---|---|"]
            for f in shown:
                ev = f["evidence"].replace("|", "\\|").replace("`", "'")
                out.append("| %s | %s: %s | `%s:%s` | `%s` |" % (f["severity"].upper(), f["id"], f["title"],
                                                                f["file"], f["line"], ev))
            out.append("")
        if s["inventory"]["hidden_text"]:
            out.append("**Hidden / decoded text found:**")
            for h in s["inventory"]["hidden_text"][:10]:
                out.append("- `%s:%s` -> %s" % (h["file"], h["line"], make_visible(h["text"])))
            out.append("")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Static security scanner for Claude skills.")
    ap.add_argument("path", help="Skill folder, .skill/.zip file, or a folder with several skills")
    ap.add_argument("--format", choices=["md", "json"], default="md")
    ap.add_argument("--out", help="Write the report to this file instead of stdout")
    ap.add_argument("--min-severity", choices=SEVERITIES, default="low",
                    help="Hide findings below this severity in Markdown output (JSON always has all)")
    args = ap.parse_args(argv)
    try:
        skills = scan_target(args.path)
    except (FileNotFoundError, ValueError, zipfile.BadZipFile) as e:
        print("error: %s" % e, file=sys.stderr)
        return 4
    report = {"tool": "skill-auditor", "version": VERSION, "target": args.path, "skills": skills,
              "categories": CATEGORIES}
    text = json.dumps(report, indent=2, ensure_ascii=False) if args.format == "json" else to_markdown(report, args.min_severity)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    else:
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except AttributeError:
            pass
        print(text)
    worst = max((SEV_RANK[f["severity"]] for s in skills for f in s["findings"]), default=0)
    return {4: 3, 3: 2, 2: 1}.get(worst, 0)


if __name__ == "__main__":
    sys.exit(main())
