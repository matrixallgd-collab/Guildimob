#!/usr/bin/env python3
"""
GUILD IMOB — Agente Sentinela Diário de Segurança (0 tokens de IA)
Varre todos os arquivos .html e .py do repositório procurando:
1. Domínios de <script> / <iframe> fora da lista branca oficial
2. Padrões suspeitos de malware / roubo de dados / injeção
3. Vazamento acidental de chaves API ou senhas em texto puro
"""
import os, re, sys, json
from datetime import datetime

ALLOWED_DOMAINS = {
    "guildimob.com", "www.guildimob.com",
    "fonts.googleapis.com", "fonts.gstatic.com",
    "www.googletagmanager.com", "www.google-analytics.com",
    "www.youtube.com", "www.youtube-nocookie.com", "youtube-nocookie.com", "youtu.be", "i.ytimg.com", "img.youtube.com",
    "unpkg.com", "cdnjs.cloudflare.com", "cdn.jsdelivr.net", "cdn.tailwindcss.com",
    "script.google.com", "script.googleusercontent.com",
    "tile.openstreetmap.org", "a.tile.openstreetmap.org", "b.tile.openstreetmap.org", "c.tile.openstreetmap.org",
    "basemaps.cartocdn.com", "parallelum.com.br", "viacep.com.br", "ipapi.co",
    "wa.me", "api.whatsapp.com", "maps.google.com", "www.google.com",
    "schema.org", "www.sitemaps.org", "www.w3.org"
}

SUSPICIOUS_PATTERNS = [
    (r"\beval\s*\(", "Uso de eval() detectado"),
    (r"document\.write\s*\(", "Uso de document.write() detectado"),
    (r"AIzaSy[0-9A-Za-z_-]{33}", "Possível Google API Key exposta em texto puro"),
    (r"ghp_[0-9A-Za-z]{36}", "Possível GitHub Personal Access Token exposto"),
    (r"sk-[0-9A-Za-z]{32,}", "Possível chave OpenAI/API exposta"),
    (r"coinhive|cryptonight|webminer", "Assinatura de criptominerador malicioso")
]

def extract_host(url):
    m = re.match(r"https?://([^/:\s\"'>]+)", url.strip(), re.I)
    return m.group(1).lower() if m else ""

def scan_repo(root="."):
    alerts = []
    scanned = 0
    for fn in sorted(os.listdir(root)):
        if not fn.endswith((".html", ".py")) or fn == "security_sentinel.py":
            continue
        fp = os.path.join(root, fn)
        if not os.path.isfile(fp):
            continue
        scanned += 1
        with open(fp, "r", encoding="utf-8", errors="ignore") as f:
            txt = f.read()

        # 1. Check external script/iframe src domains
        for tag, url in re.findall(r"<(script|iframe)[^>]+src=[\"'](https?://[^\"']+)[\"']", txt, re.I):
            host = extract_host(url)
            if host and not any(host == d or host.endswith("." + d) for d in ALLOWED_DOMAINS):
                alerts.append({"file": fn, "severity": "CRITICO", "msg": f"<{tag}> aponta para domínio fora da whitelist: {host}"})

        # 2. Check suspicious patterns
        for pat, desc in SUSPICIOUS_PATTERNS:
            if re.search(pat, txt):
                alerts.append({"file": fn, "severity": "ALTO", "msg": desc})

    report = {
        "checked_at": datetime.utcnow().isoformat() + "Z",
        "files_scanned": scanned,
        "alerts_count": len(alerts),
        "status": "OK_LIMPO" if not alerts else "ALERTA_SEGURANCA",
        "alerts": alerts
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if any(a["severity"] == "CRITICO" for a in alerts) else 0

if __name__ == "__main__":
    sys.exit(scan_repo("."))
