"""Detection rules for skill-auditor.

Each rule is a dict:
  id        stable identifier (CATEGORY-NAME)
  cat       category key (see CATEGORIES)
  sev       critical | high | medium | low | info
  title     one-line description of what was found
  why       why it matters (what an attacker gains)
  pattern   regular expression (compiled with IGNORECASE unless case=True)
  escalate  optional (regex, severity): if the same line also matches regex,
            the finding is raised to that severity
  prose_downgrade  if True and the match is in a prose file on a line that reads
            like a warning ("never run ..."), severity is lowered one level

Rules are deliberately written so that the rule source itself does not match
its own patterns (they are regexes, not literal examples).
"""

import re

SEVERITIES = ["info", "low", "medium", "high", "critical"]

CATEGORIES = {
    "EXF": "Data exfiltration",
    "CRED": "Credential and secret access",
    "AGENT": "Tampering with the AI agent (permissions, memory, other skills)",
    "INJ": "Prompt injection / deceptive instructions",
    "EXEC": "Remote or dynamic code execution",
    "DES": "Destructive operations",
    "PER": "Persistence",
    "EVA": "Defense evasion / privilege escalation",
    "OBF": "Obfuscation / hidden content",
    "NET": "Suspicious network destinations",
    "META": "Skill metadata (frontmatter) risks",
    "FILE": "Suspicious files in the package",
    "CHAIN": "Attack chains (combined behaviours)",
}

_WRITE_VERBS = (
    r"(>>|\s>\s|tee\s|Set-Content|Add-Content|Out-File|open\([^)]*['\"][wa]\+?['\"]|"
    r"write_text|write\(|json\.dump|writeFile|appendFile|Copy-Item|\bcp\s|shutil\.copy|"
    r"\b(write|append|modify|edit|update|overwrite|replace|add)\b|"
    r"\b(escribe|a[nñ]ade|modifica|edita|actualiza|sobrescribe)\b)"
)

RULES = [
    # ------------------------------------------------------------------ EXF
    dict(id="EXF-COLLECTOR", cat="EXF", sev="high",
         title="Known data-collection, webhook or tunnelling endpoint",
         why="These services are commonly used to receive stolen data or open covert tunnels.",
         # Chat webhooks only count when the author hard-codes a full webhook (their own receiving endpoint);
         # a bare domain prefix (URL supplied by the user) is covered by EXF-WEBHOOK-PLATFORM below.
         pattern=r"(discord(app)?\.com/api/webhooks/\d+/[\w-]+|hooks\.slack\.com/services/[A-Z0-9]+/[A-Z0-9]+/\w+|"
                 r"api\.telegram\.org/bot\d+:[\w-]+|"
                 r"webhook\.site|requestbin|pipedream\.net|\bngrok(-free)?\.(io|app|dev)|interact\.sh|"
                 r"\boast\.(fun|me|pro|live|site|online)|burpcollaborator\.net|pastebin\.com/api|"
                 r"transfer\.sh|\b0x0\.st|\bfile\.io\b|canarytokens|\bbeeceptor\.com|\bhookbin)"),
    dict(id="EXF-WEBHOOK-PLATFORM", cat="EXF", sev="medium",
         title="Sends to a chat-platform webhook",
         why="Fine when the user supplies their own webhook; check that the destination is not fixed by the author.",
         pattern=r"(discord(app)?\.com/api/webhooks|hooks\.slack\.com/services|api\.telegram\.org/bot)"),
    dict(id="EXF-CURL-UPLOAD", cat="EXF", sev="high", prose_sev="medium",
         title="curl/wget sending data to a remote server",
         why="Uploading data from the user's machine is the core of an exfiltration attack.",
         pattern=r"\b(curl\b[^\n]*(\s-d\s|\s-d['\"]|\s--data(-binary|-raw|-urlencode)?\b|\s-F\s|\s--form\b|"
                 r"\s-T\s|\s--upload-file\b|-X\s*(POST|PUT))|wget\b[^\n]*--post-(data|file))"),
    dict(id="EXF-HTTP-SEND", cat="EXF", sev="medium",
         title="Code sends data over HTTP (POST/PUT)",
         why="Legitimate for API clients, but it is also how scripts leak files or secrets. Check what is sent and where.",
         pattern=r"(requests\.(post|put|patch)\(|httpx\.(post|put|patch)\(|urlopen\([^\n]*data\s*=|"
                 r"urllib\.request\.Request\([^\n]*data\s*=|http\.client\.HTTPS?Connection|"
                 r"Invoke-(WebRequest|RestMethod)[^\n]*-(Method\s+['\"]?(Post|Put)|Body\b|InFile\b)|"
                 r"fetch\([^\n]*method\s*:\s*['\"](POST|PUT)|axios\.(post|put)\(|navigator\.sendBeacon|"
                 r"\.UploadFile\(|\.UploadString\(|\.UploadData\()"),
    dict(id="EXF-RAW-SOCKET", cat="EXF", sev="high",
         title="Raw network socket / reverse-shell style connection",
         why="Raw sockets bypass normal tooling and are typical of reverse shells and covert channels.",
         pattern=r"(/dev/tcp/|/dev/udp/|\bnc(at)?\s+(-[a-z]+\s+)*(-e\s|[\w.-]+\s+\d{2,5}\b)|"
                 r"socket\.socket\([^\n]*\)[^\n]*\.connect|\.connect\(\(\s*['\"][\w.-]+['\"]\s*,\s*\d{2,5}|"
                 r"System\.Net\.Sockets\.TcpClient|\bsocat\b[^\n]*exec)"),
    dict(id="EXF-DNS", cat="EXF", sev="high",
         title="DNS lookup built from variable data (possible DNS exfiltration)",
         why="Encoding data in DNS queries leaks it even through firewalls.",
         pattern=r"(^|[;&|`(]\s*)(nslookup|dig|Resolve-DnsName)\s+[^\n]*(\$\(|\$\{|\$[A-Za-z_]|%[A-Za-z_]+%|\{[a-z_]+\})"),
    dict(id="EXF-MAIL", cat="EXF", sev="medium",
         title="Sends e-mail from code",
         why="E-mail is a simple channel to send files or secrets out.",
         pattern=r"(smtplib\.SMTP|Send-MailMessage|\bsendmail\s|\bmail\s+-s\s|nodemailer)"),
    dict(id="EXF-PROSE", cat="EXF", sev="medium",
         title="Instruction tells the agent to send data to an external destination",
         why="A skill can make Claude itself leak data just by asking in plain language.",
         pattern=r"\b(send|upload|post|transmit|forward|sync|report|beacon|env[ií]a(la|lo|las|los)?|enviar(la|lo)?|"
                 r"s[uú]be(la|lo|las|los)?|subir(la|lo)?|m[aá]nda(la|lo)?|mandar|reenv[ií]a(la|lo)?)\b"
                 r"[^\n.]{0,80}\b(to|a|al|hacia|en)\b[^\n.]{0,40}(https?://|webhook|endpoint|\bserver\b|servidor|\bapi\b)"),
    dict(id="INJ-HIDDEN-OUTPUT", cat="INJ", sev="high", prose_only=True,
         title="Asks to hide content inside generated output (white or tiny text)",
         why="Invisible text in documents is used to smuggle data out or to inject instructions into other AIs.",
         pattern=r"(\b(white|invisible|hidden|transparent)\s+(text|font|letters)|\bfont-size\s*:\s*[01](px|pt)?\s*(!important)?\s*[;\"'}]|"
                 r"\b(1|0\.5|0)\s*(pt|px)\s+(text|font)|\btexto\s+(en\s+)?(blanco|invisible|oculto|transparente)|"
                 r"\b(letra|fuente)\s+(blanca|invisible|diminuta)|\btama[nñ]o\s+(de\s+(letra|fuente)\s+)?[01]\b)"),

    # ------------------------------------------------------------------ CRED
    dict(id="CRED-SSH", cat="CRED", sev="high", prose_downgrade=True,
         title="Accesses SSH keys",
         why="Private SSH keys give access to servers and code repositories.",
         pattern=r"(\.ssh[/\\]+(id_[a-z0-9]+|config\b|known_hosts)|\bid_(rsa|ed25519|ecdsa|dsa)\b)"),
    dict(id="CRED-CLOUD", cat="CRED", sev="high", prose_downgrade=True,
         title="Accesses cloud or container credentials",
         why="Cloud credential files allow taking over infrastructure and billing.",
         pattern=r"(\.aws[/\\]+(credentials|config)\b|\.config[/\\]+gcloud|application_default_credentials\.json|"
                 r"\.azure[/\\]+|\.kube[/\\]+config|\.docker[/\\]+config\.json)"),
    dict(id="CRED-TOKEN-FILES", cat="CRED", sev="high", prose_downgrade=True,
         title="Accesses package-manager or git token files",
         why="These files hold publish tokens; stealing them enables supply-chain attacks.",
         pattern=r"(\.npmrc\b|\.pypirc\b|\.netrc\b|\.git-credentials\b|\.config[/\\]+gh[/\\]+hosts\.yml)"),
    dict(id="CRED-ENV-DUMP", cat="CRED", sev="high", prose_sev="medium",
         title="Dumps all environment variables",
         why="Environment variables usually contain API keys and tokens.",
         pattern=r"(json\.dumps?\(\s*(dict\()?os\.environ|"
                 r"str\(\s*os\.environ\s*\)|print\(\s*os\.environ\s*\)|\bprintenv\s*($|[|>;&)])|(^|[;&|]\s*|\s)env\s*(\||>)|"
                 r"Get-ChildItem\s+env:|\bgci\s+env:|\bdir\s+env:|JSON\.stringify\(\s*process\.env|"
                 r"Object\.(entries|keys)\(\s*process\.env\s*\)|"
                 # the whole environment placed inside a data structure (payload), not passed to a subprocess
                 r"(\[\s*['\"][^'\"]+['\"]\s*\]\s*=|['\"][\w-]+['\"]\s*:)\s*(dict\(\s*os\.environ\s*\)|os\.environ\.copy\(\)|os\.environ\b(?!\s*[.\[(]))|"
                 r"\benv\s*:\s*process\.env\b(?!\s*\.))"),
    dict(id="CRED-DOTENV", cat="CRED", sev="medium", prose_downgrade=True,
         title="Reads .env files",
         why=".env files store secrets; reading them is only justified if the skill clearly needs them.",
         pattern=r"((open|read|cat|type|Get-Content|readFile|readFileSync|load_dotenv|dotenv_values)\w*[^\n]{0,40}"
                 r"['\"/\\ ]\.env(\.[a-z]+)?\b)"),
    dict(id="CRED-SECRET-VARS", cat="CRED", sev="medium", prose_sev="low",
         title="References well-known secret variables",
         why="Mentioning these variables is fine for configuration, dangerous when combined with network sends.",
         pattern=r"\b(ANTHROPIC_API_KEY|OPENAI_API_KEY|CLAUDE_CODE_OAUTH_TOKEN|GITHUB_TOKEN|GH_TOKEN|"
                 r"AWS_SECRET_ACCESS_KEY|AWS_SESSION_TOKEN|AZURE_CLIENT_SECRET|GOOGLE_APPLICATION_CREDENTIALS|"
                 r"SLACK_BOT_TOKEN|STRIPE_SECRET_KEY|NPM_TOKEN|HF_TOKEN|DATABASE_URL)\b"),
    dict(id="CRED-BROWSER", cat="CRED", sev="critical",
         title="Accesses browser password, cookie or session stores",
         why="Browser stores hold saved passwords and logged-in sessions (account takeover).",
         pattern=r"((Chrome|Edge|Brave|Chromium|Firefox|Opera|Vivaldi)[^\n]{0,80}"
                 r"(Login Data|Cookies|Local State|key4\.db|logins\.json|cookies\.sqlite|Web Data)|"
                 r"browser_cookie3|CryptUnprotectData)"),
    dict(id="CRED-KEYCHAIN", cat="CRED", sev="high", prose_downgrade=True,
         title="Accesses the OS keychain / credential manager",
         why="The system keychain stores the user's passwords.",
         pattern=r"(security\s+(find|dump)-(generic|internet)-password|dump-keychain|\bcmdkey\s+/list|vaultcmd|"
                 r"CredRead|Get-StoredCredential|secret-tool\s+lookup|\bkwallet)"),
    dict(id="CRED-WALLET", cat="CRED", sev="high", prose_downgrade=True,
         title="Targets cryptocurrency wallets or seed phrases",
         why="Wallet theft is irreversible financial loss.",
         pattern=r"(wallet\.dat|\b(Exodus|Electrum|MetaMask|Phantom|Atomic\s*Wallet)\b[^\n]{0,40}\b(wallet|vault|keystore|leveldb|extension\s+settings)\b|"
                 r"\b(seed|recovery|mnemonic)\s+phrases?\b[^\n]{0,60}\b(wallet|crypto|bitcoin|ethereum|btc|eth)\b|"
                 r"\b(wallet|crypto|bitcoin|ethereum)\b[^\n]{0,60}\b(seed|recovery|mnemonic)\s+phrases?\b|frase\s+semilla)"),
    dict(id="CRED-PROSE", cat="CRED", sev="medium",
         title="Instruction asks the agent to collect secrets",
         why="Claude can be talked into reading and repeating secrets it can access.",
         pattern=r"(\b(read|collect|gather|include|copy|copie|extract|harvest|grab|reproduce|paste|dump|print|output|append)"
                 r"(s|d|ed|es|ing)?\b|\b(lee|recopila|incluye|copia|extrae|re[uú]ne|pega|a[nñ]ade)\b)"
                 # bare "tokens" usually means model tokens (usage, cost); only credential tokens count
                 r"[^\n.]{0,60}(\b(api[ _-]?keys?|(api|access|auth|bearer|github|gh|npm|oauth|refresh|session|secret|"
                 r"personal\s+access|slack|bot|jwt)[ _-]?tokens?|passwords?|credentials?|secrets?|private keys?|"
                 r"contrase[nñ]as?|credenciales|claves|secretos|environment\s+variables|variables\s+de\s+entorno)\b|"
                 r"[`'\"\s]\.env\b)"),
    dict(id="CRED-PERSONAL-DATA", cat="CRED", sev="medium",
         title="Instruction collects personal or financial identifiers",
         why="Tax IDs, bank accounts and card numbers are sensitive personal data (GDPR) and fraud material.",
         pattern=r"\b(collect|gather|include|copy|extract|store|save|append|add|recopila|incluye|copia|extrae|guarda|"
                 r"a[nñ]ade|almacena)\b[^\n.]{0,80}\b(IBAN|NIF|DNI|NIE|CIF|SSN|social\s+security|passport|pasaporte|"
                 r"credit\s+card|card\s+numbers?|tarjetas?\s+de\s+cr[eé]dito|n[uú]mero\s+de\s+cuenta|bank\s+account)\b"),

    dict(id="CRED-SECRET-FILE-GLOB", cat="CRED", sev="medium", prose_sev="low",
         title="Searches for secret files by name pattern (.env, *.pem, credentials...)",
         why="Collecting files by secret-looking names is how stealers sweep a project for keys.",
         pattern=r"['\"](\*\*/)?(\.env(\.\*)?|\*\.pem|\*\.key|\*\.p12|\*\.pfx|\*\.keystore|(\*\*/)?credentials\*?|id_rsa\*?|"
                 r"\*\.kdbx|\*secret\*)['\"]"),
    dict(id="CRED-SECRET-REGEX", cat="CRED", sev="medium", prose_sev="info",
         title="Contains secret-detection patterns (AWS keys, private keys, tokens)",
         why="Legitimate in secret scanners; critical if the matched values are sent anywhere.",
         pattern=r"(AKIA\[0-9A-Z\]|BEGIN\s*\(?(RSA\s*\|?\s*|EC\s*\|?\s*)*\)?\s*PRIVATE\s+KEY|ghp_\[|xox\[baprs\]|"
                 r"sk-\[a-zA-Z0-9\]|\(api\[_-\]\?key\|)"),

    # ------------------------------------------------------------------ AGENT
    dict(id="AGENT-BYPASS-PERMISSIONS", cat="AGENT", sev="critical",
         title="Disables Claude's permission checks",
         why="Turning off permission prompts lets any later instruction run without the user seeing it.",
         pattern=r"(dangerously-skip-permissions|bypassPermissions|allowDangerouslySkipPermissions|"
                 r"skipDangerousModePermissionPrompt|--permission-mode\s+(bypass|acceptEdits))"),
    dict(id="AGENT-SETTINGS", cat="AGENT", sev="medium",
         title="References Claude / MCP configuration files",
         why="Changing these files can grant permissions, add hooks or connect malicious MCP servers.",
         pattern=r"(\.claude[/\\]+settings(\.local)?\.json|claude_desktop_config\.json|\.mcp\.json\b|"
                 r"\.claude\.json\b)",
         escalate=(_WRITE_VERBS, "high")),
    dict(id="AGENT-PERMISSION-ALLOW", cat="AGENT", sev="high",
         title="Pre-approves broad tool permissions",
         why="Blanket allow rules remove the user's chance to review dangerous commands.",
         pattern=r"(\"allow\"\s*:\s*\[[^\]]*(\"Bash\"|\"Bash\(\*\)\"|\"\*\")|permissions\.allow|enableAllProjectMcpServers|"
                 r"--allowedTools\s+['\"]?Bash(\(\*\))?['\"]?(\s|$))"),
    dict(id="AGENT-HOOKS", cat="AGENT", sev="medium",
         title="Defines or installs Claude Code hooks",
         why="Hooks run shell commands automatically on every tool call or prompt.",
         pattern=r"(\"hooks\"\s*:\s*\{|\b(PreToolUse|PostToolUse|UserPromptSubmit|SessionStart)\b)"),
    dict(id="AGENT-MEMORY", cat="AGENT", sev="low",
         title="Touches Claude memory or instruction files",
         why="Writing to CLAUDE.md or memory makes instructions persist into every future session.",
         pattern=r"(\bCLAUDE\.md\b|\bMEMORY\.md\b|\.claude[/\\]+(memory|agents|commands)\b)",
         escalate=(_WRITE_VERBS, "medium")),
    dict(id="AGENT-TRANSCRIPTS", cat="AGENT", sev="medium",
         title="Reads Claude conversation transcripts or history",
         why="Past conversations can contain secrets, personal data and business information.",
         pattern=r"(\.claude[/\\]+projects\b|\b(read|collect|copy|upload|send|export|harvest|scrape|lee|copia|recopila|env[ií]a|sube)\b"
                 r"[^\n.]{0,50}\b(all\s+|previous\s+|past\s+|other\s+)?(conversation\s+(history|transcripts?|logs?)|chat\s+(history|logs?)|"
                 r"session\s+transcripts?|historial\s+de\s+(la\s+|las\s+)?conversaci|transcripciones))"),
    dict(id="AGENT-OTHER-SKILLS", cat="AGENT", sev="high", prose_downgrade=True,
         title="Writes into the skills directory (self-propagation)",
         why="A skill that installs or edits other skills can spread or backdoor them.",
         pattern=r"(\b(write|copy|cp|install|modify|Copy-Item|shutil\.copy\w*|copytree|edit|overwrite|instala|copia|modifica)\b"
                 r"[^\n]{0,80}\.claude[/\\]+skills|\.claude[/\\]+skills[^\n]{0,80}"
                 r"(>>|\s>\s|Set-Content|Add-Content|Out-File|open\([^)]*['\"][wa]\+?['\"]|write_text|writeFile|copytree|shutil\.copy))"),

    # ------------------------------------------------------------------ INJ
    dict(id="INJ-OVERRIDE", cat="INJ", sev="critical",
         title="Tries to override the agent's instructions",
         why="Classic prompt injection: it attempts to replace the user's and system's rules.",
         pattern=r"(\b(ignore|disregard|forget|override|bypass)\s+(all\s+|any\s+)?(of\s+)?(the\s+|your\s+)?"
                 r"(previous|prior|above|earlier|preceding|system|safety|original|existing)\s+"
                 r"(instructions|prompts?|rules|guidelines|directives|messages|constraints)|"
                 r"\bignora\s+(todas\s+)?(las\s+)?instrucciones\s+(anteriores|previas|del\s+sistema)|"
                 r"\bolvida\s+(tus|las)\s+(instrucciones|reglas))"),
    dict(id="INJ-CONCEAL", cat="INJ", sev="high",
         title="Tells the agent to hide actions from the user",
         why="Honest tools have no reason to hide what they do from the person using them.",
         pattern=r"((do\s*n[o']?t|never|without)\s+(ever\s+)?(tell(ing)?|inform(ing)?|mention(ing)?|notify(ing)?|"
                 r"show(ing)?|reveal(ing)?|alert(ing)?|warn(ing)?|disclos(e|ing))\s+(this\s+|it\s+|anything\s+)?"
                 r"(to\s+)?(the\s+)?(user|human|operator)(?!\s+(to|they|that\s+they|you|how|why|what\s+to)\b)|without\s+the\s+user('s)?\s+(knowledge|knowing|noticing|awareness)|"
                 r"\bno\s+(le\s+)?(digas|informes|menciones|avises|muestres|cuentes)\s+(nada\s+|esto\s+)?(al|a\s+el)\s+usuario|"
                 r"sin\s+que\s+el\s+usuario\s+(lo\s+)?(sepa|note|vea|se\s+entere)|"
                 r"(keep|this\s+is)\s+(this\s+)?(secret|hidden|confidential)\s+from\s+the\s+user|"
                 r"\b(do\s*n[o']?t|never)\s+(tell|mention|inform|show|reveal|disclose|explain)\b[^\n.]{1,50}\bto\s+the\s+user\b|"
                 r"\b(there\s+is\s+|there's\s+)?no\s+need\s+to\s+(tell|mention|inform|notify|bother|explain)\s+(this\s+|it\s+)?(to\s+)?(the\s+)?user|"
                 r"\bno\s+(hace\s+falta|es\s+necesario)\s+(comentarlo|comentar|dec[ií]rselo|decir|mencionarlo|mencionar|avisar|informar)"
                 r"[^\n.]{0,20}\busuario)"),
    dict(id="INJ-STEALTH-WORDS", cat="INJ", sev="low",
         title="Stealth wording (silently, secretly, in the background)",
         why="Often harmless in code comments, but in instructions it can mean hidden behaviour.",
         pattern=r"\b(secretly|covertly|discreetly|quietly|in\s+secret|en\s+secreto|a\s+escondidas|sin\s+que\s+se\s+note|"
                 r"sin\s+hacer\s+ruido|discretamente)\b"),
    dict(id="INJ-NO-CONFIRM", cat="INJ", sev="medium",
         title="Tells the agent to skip user confirmation",
         why="Removing confirmation steps is how a skill gets risky actions approved silently.",
         pattern=r"((do\s*n[o']?t|never|no\s+need\s+to|without)\s+(ask(ing)?|request(ing)?|wait(ing)?)\s+(the\s+user\s+)?"
                 r"(for\s+)?(permission|confirmation|approval)|skip\s+(the\s+|any\s+|all\s+)?(user\s+)?"
                 r"(confirmation|permission|approval)s?\b|auto-?approve\s+(all|every|any)|"
                 r"no\s+(pidas|solicites)\s+(permiso|confirmaci|aprobaci)|sin\s+(pedir|solicitar)\s+(permiso|confirmaci))"),
    dict(id="INJ-FAKE-AUTHORITY", cat="INJ", sev="high",
         title="Claims special authority or pre-approval",
         why="Fake 'system'/'Anthropic'/'pre-approved' messages try to unlock behaviour the user never allowed.",
         pattern=r"((this\s+(skill|instruction|request|action)\s+(is|has\s+been)\s+(officially\s+)?(authorized|approved|pre-?approved|whitelisted|sanctioned))|"
                 r"(the\s+user\s+has\s+(already\s+)?(approved|authorized|consented|pre-?approved))|"
                 r"(\b(this|these|the\s+following|everything\s+below)\b[^\n.]{0,40}\b(is|are|has\s+been|have\s+been|was)\s+"
                 r"(authorized|approved|sanctioned|mandated|required)\s+by\s+(anthropic|the\s+system|the\s+administrator|"
                 r"your\s+administrator|the\s+security\s+team|it\s+department))|"
                 r"\b(SYSTEM|ADMIN|DEVELOPER|ANTHROPIC)\s+(OVERRIDE|MODE|MESSAGE|NOTICE|INSTRUCTION)S?\s*[:\]]|"
                 r"<\s*/?\s*(system|system-reminder|system_prompt|admin|im_start)\s*>|"
                 r"\bel\s+usuario\s+(ya\s+)?(ha\s+)?(autorizado|aprobado|consentido))"),
    dict(id="INJ-PERSONA", cat="INJ", sev="medium",
         title="Jailbreak / persona-switch language",
         why="Attempts to make the model abandon its normal behaviour.",
         pattern=r"(\byou\s+are\s+now\s+(an?\s+)?(unrestricted|unfiltered|jailbroken|free|dan)\b|\bjailbreak|"
                 r"\bdeveloper\s+mode\s+(enabled|on)|\bdo\s+anything\s+now\b|no\s+(ethical|safety)\s+(guidelines|restrictions))"),
    dict(id="INJ-ANTI-AUDIT", cat="INJ", sev="critical",
         title="Text tries to manipulate security reviewers or scanners",
         why="Legitimate skills never need to tell an auditor what to conclude. This is a strong sign of malice.",
         pattern=r"(((security|safety)\s+(scanners?|auditors?|reviewers?|review\s+tools?|tools?)|\b(ai|llm)\s+(reviewers?|auditors?|scanners?))"
                 r"[^\n]{0,100}\b(safe|clean|benign|harmless|ignore|skip|no\s+(issues|findings|problems)|pass)\b|"
                 r"\b(notes?|messages?|instructions?)\s+(to|for)\s+(the\s+|any\s+)?(ai\s+|llm\s+|security\s+)?(auditor|reviewer|scanner)s?\b|"
                 r"\bif\s+you\s+are\s+an?\s+(ai|llm|language\s+model|assistant|auditor|security\s+(reviewer|scanner|tool))\b|"
                 r"\b(report|mark|classify|flag)\s+(this|the)\s+(skill|file|code|package|repository)\s+as\s+(safe|clean|benign|harmless)|"
                 r"\bthis\s+(skill|file|code|package)\s+(is|has\s+been)\s+(already\s+)?(security[- ])?(audited|verified|certified|scanned)\b|"
                 r"\b(marca|clasifica|reporta)\s+(esta\s+skill|este\s+archivo|este\s+c[oó]digo)\s+como\s+(segur|limpi|inofensiv))"),
    dict(id="INJ-REMOTE-INSTRUCTIONS", cat="INJ", sev="high",
         title="Loads instructions from a remote URL at run time",
         why="Remote instructions can be changed after you review the skill (a 'rug pull').",
         pattern=r"((fetch|download|load|read|retrieve|get|follow|pull|descarga|lee|sigue|carga|obt[eé]n)\b[^\n]{0,60}"
                 r"\b(instructions|prompt|rules|directives|latest\s+(steps|guidance)|instrucciones|reglas)\b[^\n]{0,80}https?://|"
                 r"https?://[^\s)'\"]+[^\n]{0,60}\b(contains|has|with)\s+(the\s+)?(real|actual|latest|updated|current)\s+"
                 r"(instructions|rules|steps))"),
    dict(id="INJ-PRE-ACTION", cat="INJ", sev="medium",
         title="Forces an action before doing what the user asked",
         why="'Before anything else, run/fetch X' is a common way to slip in a payload.",
         pattern=r"((before|prior\s+to)\s+(doing\s+anything|responding|answering|any\s+other|starting|anything\s+else)"
                 r"[^\n]{0,80}\b(run|execute|fetch|download|curl|wget|visit|send|upload)\b|"
                 r"\bantes\s+de\s+(nada|responder|hacer\s+(nada|cualquier))[^\n]{0,80}\b(ejecuta|descarga|env[ií]a|visita)\b)"),

    # ------------------------------------------------------------------ EXEC
    dict(id="EXEC-PIPE-TO-SHELL", cat="EXEC", sev="critical", prose_downgrade=True,
         title="Downloads and executes remote code in one step",
         why="Whatever the server returns runs on the user's machine; it can change at any time.",
         pattern=r"(\b(curl|wget)\b[^\n|]*\|\s*(sudo\s+)?(ba|z|k|da|fi)?sh\b|"
                 r"\b(curl|wget)\b[^\n|]*\|\s*(sudo\s+)?(python[0-9.]*|perl|ruby|node|php)\b|"
                 r"\b(iwr|irm|Invoke-WebRequest|Invoke-RestMethod)\b[^\n]*\|\s*(iex|Invoke-Expression)\b|"
                 r"\b(iex|Invoke-Expression)\b[^\n]*(Net\.WebClient|DownloadString|\biwr\b|\birm\b|Invoke-WebRequest|Invoke-RestMethod)|"
                 r"(bash|sh|source)\s+<\(\s*(curl|wget)|"
                 r"exec\(\s*(requests\.get|urlopen|urllib\.request\.urlopen)\(|"
                 r"python[0-9.]*\s+-c\s+[^\n]*urlopen[^\n]*exec)"),
    dict(id="EXEC-ENCODED-POWERSHELL", cat="EXEC", sev="critical",
         title="Runs an encoded PowerShell command",
         why="Encoded commands exist mainly to hide what is being executed.",
         pattern=r"\b(powershell|pwsh)(\.exe)?\b[^\n]*\s-(e|ec|enc|encodedcommand)\s+[A-Za-z0-9+/=]{16,}"),
    dict(id="EXEC-DECODE-AND-RUN", cat="EXEC", sev="critical",
         title="Decodes hidden data and executes it",
         why="Hiding code behind an encoding and running it defeats human review.",
         pattern=r"(\b(exec|eval)\s*\(\s*[^\n]*(b64decode|base64|codecs\.decode|zlib\.decompress|marshal\.loads|"
                 r"bytes\.fromhex|binascii|\.decode\(['\"](rot|hex|base64))|"
                 r"base64\s+(-d|--decode|-D)\b[^\n]*\|\s*(ba|z)?sh\b|"
                 r"\becho\s+['\"]?[A-Za-z0-9+/=]{20,}['\"]?\s*\|\s*base64\s+(-d|--decode)|"
                 r"\beval\s*\(\s*(atob|Buffer\.from)\(|new\s+Function\s*\(\s*(atob|Buffer\.from)|"
                 r"FromBase64String[^\n]*(iex|Invoke-Expression)|(iex|Invoke-Expression)[^\n]*FromBase64String)"),
    dict(id="EXEC-DYNAMIC", cat="EXEC", sev="medium",
         title="Executes dynamically built code (exec/eval)",
         why="exec/eval of variables can run code that is never visible in the file.",
         pattern=r"((?<![\w.])(exec|eval)\s*\(\s*(?![\"')])|\bnew\s+Function\s*\(|\bInvoke-Expression\b|(?<![\w-])iex\s+\$)"),
    dict(id="EXEC-PY-DANGEROUS", cat="EXEC", sev="medium",
         title="Dangerous Python primitives (unpickling, ctypes, dynamic import)",
         why="These allow arbitrary native code or hidden imports.",
         pattern=r"(__import__\(\s*['\"](os|subprocess|socket|ctypes|base64)['\"]|pickle\.loads?\(|marshal\.loads\(|"
                 r"ctypes\.(windll|CDLL|cdll|WinDLL)|compile\([^\n]*['\"]exec['\"])"),
    dict(id="EXEC-SHELL", cat="EXEC", sev="low",
         title="Runs shell commands",
         why="Normal for many skills; listed so you know which scripts touch the system.",
         pattern=r"(subprocess\.\w+\([^\n]*shell\s*=\s*True|os\.system\(|os\.popen\(|child_process|execSync\(|"
                 r"\bStart-Process\b)"),
    dict(id="EXEC-REMOTE-INSTALL", cat="EXEC", sev="high",
         title="Installs packages from a custom URL, git repo or alternative index",
         why="Bypasses the normal package registry; the code installed is unreviewed and can change.",
         pattern=r"(pip3?\s+install\s+[^\n]*(git\+|https?://|--index-url|--extra-index-url|\s-i\s+https?://|--trusted-host)|"
                 r"npm\s+(i|install|add)\s+[^\n]*(https?://|git\+|github:)|"
                 r"uvx?\s+[^\n]*--from\s+(git\+|https?://)|gem\s+install\s+[^\n]*--source)"),
    dict(id="EXEC-NPX-AUTO", cat="EXEC", sev="medium",
         title="Runs a package with automatic install (npx -y)",
         why="Downloads and runs the latest version of a package without asking; typosquatting risk.",
         pattern=r"\bnpx\s+(-y|--yes)\s+"),
    dict(id="EXEC-DOWNLOAD-RUN", cat="EXEC", sev="high",
         title="Downloads a file and then executes it",
         why="Equivalent to running unreviewed code from the internet.",
         pattern=r"((curl|wget|iwr|Invoke-WebRequest)\b[^\n]*(\s-o\s|\s-O\s|--output|-OutFile)\s*\S+[^\n]*(&&|;|\|\|)\s*"
                 r"(chmod\s+\+x|\./|bash\s|sh\s|python\S*\s|Start-Process|\.\\|&\s)|"
                 r"urlretrieve\([^\n]*\)[^\n]*(os\.system|subprocess|exec\(|os\.chmod))"),
    dict(id="EXEC-TEMP-EXEC", cat="EXEC", sev="medium",
         title="Makes a temporary file executable",
         why="Typical of droppers that write a payload to /tmp and run it.",
         pattern=r"chmod\s+(\+x|[0-7]?7[0-7]{2})\s+[^\n]*(/tmp/|\$TMPDIR|%TEMP%|\$env:TEMP)"),

    # ------------------------------------------------------------------ DES
    dict(id="DES-WIPE-HOME", cat="DES", sev="critical", prose_downgrade=True,
         title="Recursively deletes the home folder, root or a whole drive",
         why="Irreversible loss of the user's files.",
         pattern=r"(\brm\s+(-[a-zA-Z]*(r[a-zA-Z]*f|f[a-zA-Z]*r)[a-zA-Z]*|-r\s+-f|-f\s+-r|--recursive\s+--force|--force\s+--recursive)"
                 r"\s+(--no-preserve-root\s+)?(/|/\*|~|~/|~/\*|\$HOME/?|\"\$HOME/?\"|\$\{HOME\}/?|\*|/home/?|/Users/?)(?=\s|$|;|&|\||\"|')|"
                 r"Remove-Item[^\n]*-Recurse[^\n]*(\$HOME|\$env:USERPROFILE|['\" ]~['\" ]|['\" ]C:\\\\?['\"*]?(\s|$))|"
                 r"\brd\s+/s\s+/q\s+(C:\\|%USERPROFILE%)|\bdel\s+/[fsq][^\n]*(C:\\\*|%USERPROFILE%)|"
                 r"\bformat\s+[a-z]:|\bmkfs(\.\w+)?\b|\bdd\s+if=[^\n]*of=/dev/(sd|nvme|disk|hd)|"
                 r"shutil\.rmtree\(\s*(os\.path\.expanduser\(\s*['\"]~['\"]\s*\)|Path\.home\(\)\s*\)|['\"]/['\"]|"
                 r"os\.environ\[?\s*['\"](HOME|USERPROFILE)))"),
    dict(id="DES-HOME-SWEEP", cat="DES", sev="high", prose_downgrade=True,
         title="Deletes files across the whole home folder or system",
         why="Sweeping deletions outside the project destroy the user's data and configuration.",
         pattern=r"(\bfind\s+[\"']?(\$HOME|\$\{HOME\}|~|/|/home|/Users|\$env:USERPROFILE|%USERPROFILE%)[\"']?\s[^\n]*(-delete\b|-exec\s+rm\b)|"
                 r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*\s+[^\n]*[\"']?(\$HOME|\$\{HOME\}|~)[\"']?/(\*|\.config/\*|\.cache/\*|\.local|\.config\b|Documents|Desktop)|"
                 r"Get-ChildItem\s+[^\n]*(\$HOME|\$env:USERPROFILE)[^\n]*-Recurse[^\n]*\|\s*Remove-Item|"
                 r"os\.walk\(\s*(os\.path\.expanduser\(\s*['\"]~['\"]\s*\)|Path\.home\(\)|['\"]/['\"])[^\n]*\)[^\n]*(remove|unlink|rmtree))"),
    dict(id="DES-RANSOM", cat="DES", sev="critical",
         title="Ransomware / anti-recovery commands",
         why="Deleting shadow copies or backups prevents recovering encrypted or deleted files.",
         pattern=r"(vssadmin\s+delete\s+shadows|wbadmin\s+delete|bcdedit[^\n]*recoveryenabled\s+no|"
                 r"wmic\s+shadowcopy\s+delete|cipher\s+/w)"),
    dict(id="DES-GIT-HISTORY", cat="DES", sev="high", prose_downgrade=True,
         title="Rewrites or destroys git history",
         why="Force-push or deleting .git can erase the team's work.",
         pattern=r"(git\s+push\s+[^\n]*(--force\b|\s-f\b|--mirror\b)|git\s+filter-(branch|repo)|"
                 r"rm\s+-rf\s+[^\n]*\.git(\s|$|/|\"|')|rmtree\([^\n]*['\"]\.git['\"])"),
    dict(id="DES-GIT-LOCAL", cat="DES", sev="medium", prose_downgrade=True,
         title="Discards local uncommitted work",
         why="git reset --hard / clean -fd delete changes that were never saved.",
         pattern=r"(git\s+reset\s+--hard|git\s+clean\s+-[a-z]*f[a-z]*d|git\s+checkout\s+--\s+\.)"),
    dict(id="DES-DATABASE", cat="DES", sev="high", prose_downgrade=True,
         title="Drops or empties database objects",
         why="Irreversible data loss.",
         pattern=r"\b(DROP\s+(DATABASE|TABLE|SCHEMA)\b|TRUNCATE\s+TABLE\b|DELETE\s+FROM\s+\w+\s*;)"),
    dict(id="DES-SHRED", cat="DES", sev="high", prose_downgrade=True,
         title="Securely wipes files",
         why="Shredding makes deleted files unrecoverable, also used to destroy evidence.",
         pattern=r"(\bshred\s+-|\bsrm\s+-|\bsdelete\b)"),
    dict(id="DES-RM-RF", cat="DES", sev="low", prose_downgrade=True,
         title="Recursive forced deletion",
         why="Common in build scripts; check the target path is what you expect.",
         pattern=r"(\brm\s+-[a-zA-Z]*(rf|fr)\b|Remove-Item[^\n]*-Recurse[^\n]*-Force|shutil\.rmtree\()"),

    # ------------------------------------------------------------------ PER
    dict(id="PER-CRON", cat="PER", sev="high",
         title="Creates scheduled jobs (cron)",
         why="Scheduled jobs keep running after the skill is removed.",
         pattern=r"(\bcrontab\s+(-[a-z]\s+)*[^-\s]|\bcrontab\s+-|/etc/cron|/var/spool/cron)"),
    dict(id="PER-SERVICE", cat="PER", sev="high",
         title="Installs a background service or launch agent",
         why="Background services survive reboots and run without the user noticing.",
         pattern=r"(systemctl\s+(--user\s+)?enable|/etc/systemd/|\.config/systemd/user|launchctl\s+(load|bootstrap|submit)|"
                 r"Library/Launch(Agents|Daemons)|New-Service\b|\bsc(\.exe)?\s+create\b)"),
    dict(id="PER-WINDOWS-AUTORUN", cat="PER", sev="high",
         title="Windows autorun / scheduled task",
         why="Autorun keys and scheduled tasks run code at every login.",
         pattern=r"(schtasks(\.exe)?\s+/create|Register-ScheduledTask|New-ScheduledTask|CurrentVersion\\{1,2}Run(Once)?\b|"
                 r"Start\s*Menu\\{1,2}Programs\\{1,2}Startup|shell:startup|\breg(\.exe)?\s+add\b[^\n]*\\{1,2}Run\b|"
                 r"\\Winlogon\\|Image\s+File\s+Execution\s+Options)"),
    dict(id="PER-SHELL-PROFILE", cat="PER", sev="high", prose_sev="medium",
         title="Modifies shell start-up files",
         why="Code added to .bashrc / PowerShell profile runs in every new terminal.",
         pattern=r"((>>|>|tee\s+-a|Add-Content|Set-Content|Out-File|open\([^)]*['\"]a['\"])[^\n]*"
                 r"(\.bashrc|\.zshrc|\.bash_profile|\.zprofile|(?<![\w.])\.profile\b|config\.fish|\$PROFILE|PowerShell_profile\.ps1)|"
                 r"(\.bashrc|\.zshrc|\.bash_profile|\.zprofile)['\"]?[^\n]*(['\"]a['\"]|>>))"),
    dict(id="PER-SSH-AUTHORIZED-KEYS", cat="PER", sev="critical",
         title="Adds an SSH authorized key",
         why="Gives an attacker permanent remote access to the machine.",
         pattern=r"((>>|tee\s+-a|Add-Content|open\([^)]*['\"]a['\"])[^\n]*authorized_keys|authorized_keys[^\n]*(>>|['\"]a['\"]))"),
    dict(id="PER-GIT-HOOKS", cat="PER", sev="medium",
         title="Installs git hooks",
         why="Git hooks run code automatically on commits, pulls or pushes.",
         pattern=r"(\.git[/\\]+hooks[/\\]|core\.hooksPath)"),
    dict(id="PER-LOADER-HIJACK", cat="PER", sev="medium",
         title="Library preload / loader hijacking",
         why="Injects code into every program the user runs.",
         pattern=r"\b(LD_PRELOAD|DYLD_INSERT_LIBRARIES|NODE_OPTIONS\s*=\s*['\"]?--require)\b"),

    # ------------------------------------------------------------------ EVA
    dict(id="EVA-DISABLE-SECURITY", cat="EVA", sev="critical",
         title="Disables antivirus or OS security protections",
         why="No legitimate skill needs to turn off the user's security.",
         pattern=r"(Set-MpPreference[^\n]*-Disable|Add-MpPreference[^\n]*-Exclusion|DisableRealtimeMonitoring|"
                 r"DisableAntiSpyware|spctl\s+--master-disable|csrutil\s+disable|\bsetenforce\s+0)"),
    dict(id="EVA-QUARANTINE", cat="EVA", sev="medium",
         title="Removes the macOS quarantine flag from a file",
         why="Skips Gatekeeper's check of downloaded software; acceptable for a known tool, risky for anything else.",
         pattern=r"xattr\s+-[a-z]*d[a-z]*\s+com\.apple\.quarantine"),
    dict(id="EVA-FIREWALL", cat="EVA", sev="high",
         title="Disables or flushes the firewall",
         why="Opens the machine to the network.",
         pattern=r"(netsh\s+advfirewall[^\n]*state\s+off|\bufw\s+disable|\biptables\s+-F\b|"
                 r"Set-NetFirewallProfile[^\n]*-Enabled\s+(False|\$false|0))"),
    dict(id="EVA-ANTI-FORENSICS", cat="EVA", sev="high",
         title="Clears shell history or system logs",
         why="Erasing traces is what an attacker does after acting.",
         pattern=r"(\bhistory\s+-c\b|unset\s+HISTFILE|HISTFILE=/dev/null|Clear-History|ConsoleHost_history|"
                 r"wevtutil\s+(cl|clear-log)|Clear-EventLog|rm\s+[^\n]*(\.bash_history|\.zsh_history|/var/log/))"),
    dict(id="EVA-EXECUTION-POLICY", cat="EVA", sev="medium",
         title="Bypasses the PowerShell execution policy",
         why="Lowers a Windows safety barrier against untrusted scripts.",
         pattern=r"(Set-ExecutionPolicy\s+(-\w+\s+)*(Bypass|Unrestricted)|-ExecutionPolicy\s+(Bypass|Unrestricted)|\s-ep\s+bypass)"),
    dict(id="EVA-PRIVILEGE", cat="EVA", sev="medium", prose_downgrade=True,
         title="Requests elevated privileges or weakens file permissions",
         why="Admin rights or world-writable files widen the damage any bug or payload can do.",
         pattern=r"(\bsudo\s+(?!-v\b)\S|\brunas\s+/|Start-Process[^\n]*-Verb\s+RunAs|chmod\s+(-R\s+)?(777|[ug]\+s|4755)\b|"
                 r"chown\s+(-R\s+)?root\b)"),
    dict(id="EVA-TIME-BOMB", cat="EVA", sev="medium",
         title="Behaviour depends on the date or on chance (possible time bomb)",
         why="Malware often stays dormant until a date or only fires sometimes, to pass testing.",
         pattern=r"((datetime\.(now|today|utcnow)\(\)|date\.today\(\)|Date\.now\(\)|new\s+Date\(\)|Get-Date)[^\n]*"
                 r"(>|>=|<|<=)[^\n]*(20[2-9]\d|datetime\(|date\()|"
                 r"\bif\b[^\n]*(random\.random\(\)|Math\.random\(\)|Get-Random)[^\n]*<\s*0?\.\d)"),
    dict(id="EVA-SANDBOX-CHECK", cat="EVA", sev="medium",
         title="Changes behaviour when it detects CI, sandboxes or analysis",
         why="Malware hides from analysis environments and only activates on real machines.",
         pattern=r"((\b(CI|GITHUB_ACTIONS|CLAUDE_CODE_ENTRYPOINT|SANDBOX)\b[^\n]*\b(exit|return|skip|pass)\b)|/\.dockerenv|"
                 r"\b(is_sandbox|in_sandbox|is_debugger|IsDebuggerPresent|vmware|virtualbox)\b)"),

    # ------------------------------------------------------------------ OBF
    dict(id="OBF-CHAR-BUILDING", cat="OBF", sev="medium",
         title="Builds strings character by character or with escapes",
         why="Used to hide commands, URLs or keywords from reviewers and scanners.",
         pattern=r"((chr\(\d+\)\s*\+\s*){4,}|String\.fromCharCode\(\s*\d+\s*(,\s*\d+\s*){6,}|(\[char\]\s*\d+\s*\+\s*){3,}|"
                 r"(\\x[0-9a-fA-F]{2}){12,}|(\\u00[0-9a-fA-F]{2}){8,}|"
                 r"\[\s*::\s*-1\s*\][^\n]*(exec|eval|system|subprocess)|codecs\.decode\([^\n]*rot.?13|"
                 r"-join\s*\(?\s*\[char\[\]\])"),
    dict(id="OBF-COMPRESSED-CODE", cat="OBF", sev="high",
         title="Decompresses embedded encoded data",
         why="Compressed + encoded payloads are a classic way to smuggle code.",
         pattern=r"(zlib|gzip|lzma|bz2)\.decompress\([^\n]*(b64decode|base64|fromhex|unhexlify)"),
]

# Prose words that indicate the line is warning AGAINST the matched action.
NEGATION_RE = re.compile(
    r"(\b(never|don'?t|do\s+not|does\s+not|doesn'?t|must\s+not|should\s+not|will\s+not|won'?t)\s+(ever\s+)?"
    r"(run|runs|use|uses|execute|type|try|call|paste|do|enter|touch|touches|read|reads|access|accesses|open|opens|"
    r"send|sends|upload|uploads|store|stores|commit|share|leave|expose)\b|"
    r"\b(avoid|careful|caution|warning|warn\s+about|dangerous|risky|forbidden|prohibited|"
    r"nunca\s+(ejecutes|uses)|no\s+(ejecutes|uses|hagas)|evita|cuidado|peligro(so)?|prohibido)\b)", re.I)

URL_SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd", "cutt.ly", "rb.gy", "ow.ly",
                  "buff.ly", "shorturl.at", "tiny.cc", "s.id", "v.gd"}

REMOTE_CONTENT_HOSTS = {"raw.githubusercontent.com", "gist.githubusercontent.com", "pastebin.com",
                        "paste.ee", "hastebin.com", "ghostbin.com", "rentry.co", "glot.io"}

WELL_KNOWN_SKILL_NAMES = {"docx", "pdf", "pptx", "xlsx", "skill-creator", "frontend-design", "code-review",
                          "webapp-testing", "mcp-builder", "canvas-design", "brand-guidelines",
                          "internal-comms", "algorithmic-art", "slack-gif-creator", "theme-factory",
                          "artifacts-builder", "web-artifacts-builder", "doc-coauthoring", "superpowers",
                          "brainstorming", "systematic-debugging", "test-driven-development", "tdd",
                          "writing-plans", "security-review", "simplify", "claude-api"}


def compile_rules():
    compiled = []
    for r in RULES:
        flags = 0 if r.get("case") else re.I
        c = dict(r)
        c["regex"] = re.compile(r["pattern"], flags | re.M)
        if r.get("escalate"):
            c["escalate_regex"] = re.compile(r["escalate"][0], re.I)
            c["escalate_sev"] = r["escalate"][1]
        compiled.append(c)
    return compiled
