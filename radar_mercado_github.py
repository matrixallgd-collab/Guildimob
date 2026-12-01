#!/usr/bin/env python3
"""
GUILD IMOB — Coletor Híbrido GitHub Actions (V1.0)
- Postes Fixos (bairros, vilas, jardins, núcleos, chácaras, loteamentos, condomínios e edifícios)
- Algoritmo Probabilístico Anti-Duplicação (Score 0-100 + cruzamento de área + dHash visual opcional)
- Avaliação de Apartamentos por Andar (Baixo 1-4, Médio 5-10, Alto 11+, Cobertura) + fallback Geral
- Trava Anti-Outlier + Mediana IQR
- Gera mercado_bauru.json no formato 100% compatível com guildimob.com
"""
import hashlib
import io
import json
import math
import os
import re
import statistics
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from urllib.parse import urljoin

import requests

try:
    from PIL import Image
    HAS_PIL = True
except Exception:
    HAS_PIL = False

AGENCY_URLS = [
  "http://luisguaraldoimoveis.com.br",
  "http://luisguaraldoimoveis.com.br/",
  "http://www.estelalourenco.com.br",
  "http://www.estelalourenco.com.br/bairro/bauru/quinta-ranieri",
  "http://www.lucroimob.com.br/imoveis/venda",
  "https://admbauru.com.br/imoveis/venda/casa",
  "https://aeroimoveis.com.br",
  "https://aeroimoveis.com.br/imoveis/venda/apartamento/sp/bauru",
  "https://aeroimoveis.com.br/imoveis/venda/casa/sp/bauru",
  "https://aeroimoveis.com.br/imoveis/venda/terreno/sp/bauru",
  "https://britoimobiliaria.com.br",
  "https://britoimobiliaria.com.br/",
  "https://busch.com.br",
  "https://busch.com.br/imoveis/venda",
  "https://centrospimobiliaria.com.br",
  "https://centrospimobiliaria.com.br/imoveis/venda/casa",
  "https://concretizeimoveisbauru.com.br",
  "https://concretizeimoveisbauru.com.br/imoveis/venda",
  "https://eduardoharoutiounian.com.br",
  "https://eduardoharoutiounian.com.br/imoveis/venda",
  "https://elianachab.com.br",
  "https://elianachab.com.br/condominio/90",
  "https://eliasimoveis.com.br/imoveis/venda/apartamento/sp/bauru/bairro/centro",
  "https://exitoimobiliariabauru.com.br",
  "https://exitoimobiliariabauru.com.br/imoveis/venda",
  "https://expandeimobiliaria.com.br",
  "https://expandeimobiliaria.com.br/imoveis/venda",
  "https://g1.globo.com/rss/g1/economia/",
  "https://g1.globo.com/rss/g1/sp/bauru-marilia/",
  "https://guerreroimoveis.com.br",
  "https://guerreroimoveis.com.br/",
  "https://gustavoimoveisbauru.com.br",
  "https://gustavoimoveisbauru.com.br/imoveis",
  "https://gutavicentinimoveis.com.br",
  "https://gutavicentinimoveis.com.br/",
  "https://hanischimoveis.com.br/busca/venda/2-casa",
  "https://hometwoimobiliaria.com.br",
  "https://hometwoimobiliaria.com.br/imoveis-venda",
  "https://imobiliariabolsa.com.br",
  "https://imobiliariabolsa.com.br/imoveis/venda",
  "https://imobiliariabolsa.com.br/imoveis/venda/apartamento/sp/bauru",
  "https://imobiliariabolsa.com.br/imoveis/venda/casa/sp/bauru",
  "https://imobiliariabolsa.com.br/imoveis/venda/terreno/sp/bauru",
  "https://imobiliariafama.com.br",
  "https://imobiliariafama.com.br/imoveis/venda",
  "https://imobiliariah2.com.br",
  "https://imobiliariah2.com.br/imoveis/venda",
  "https://imobiliariainnovar.com.br",
  "https://imobiliariainnovar.com.br/busca/venda",
  "https://imobiliariakaza.com.br",
  "https://imobiliariakaza.com.br/busca/venda",
  "https://imobiliariamorada360.com.br",
  "https://imobiliariamorada360.com.br/imoveis/venda",
  "https://imobiliariaprincipal.com.br",
  "https://imobiliariaprincipal.com.br/imoveis/venda/imovel/sp/piratininga",
  "https://jluisimoveis.com.br",
  "https://jluisimoveis.com.br/casas-em-bauru",
  "https://joaoluizimoveis.com.br",
  "https://joaoluizimoveis.com.br/imoveis/a-venda/bauru-sp",
  "https://liban.imb.br",
  "https://liban.imb.br/imoveis/venda",
  "https://limaimoveis.com.br",
  "https://limaimoveis.com.br/imoveis/venda",
  "https://mansanoimobiliaria.com.br",
  "https://mansanoimobiliaria.com.br/imoveis/venda/apartamento",
  "https://mansanoimobiliaria.com.br/imoveis/venda/casa",
  "https://mansanoimobiliaria.com.br/imoveis/venda/terreno",
  "https://moradaprime.com",
  "https://moradaprime.com/imoveis/a-venda/bauru-sp/ate-1-milhao",
  "https://portaoimoveis.com.br",
  "https://portaoimoveis.com.br/imoveis/venda",
  "https://primeimobiliariabauru.com.br",
  "https://primeimobiliariabauru.com.br/buscar/comprar/qualquer-localidade/",
  "https://r3broker.com.br",
  "https://r3broker.com.br/imoveis/venda",
  "https://rlealimoveis.com.br",
  "https://rlealimoveis.com.br/imoveis/venda",
  "https://simplesolucoesimobiliarias.com.br",
  "https://simplesolucoesimobiliarias.com.br/imoveis/venda",
  "https://taniimobiliaria.com.br",
  "https://taniimobiliaria.com.br/",
  "https://travainimoveis.com.br",
  "https://travainimoveis.com.br/imoveis/venda/casa/sp/agudos",
  "https://www.addadvolpe.com.br",
  "https://www.addadvolpe.com.br/comprar/Bauru/Casa",
  "https://www.admbauru.com.br",
  "https://www.anapauladomingues.com",
  "https://www.anapauladomingues.com/",
  "https://www.aximobiliaria.com.br",
  "https://www.aximobiliaria.com.br/imoveis/a-venda/apartamento/bauru",
  "https://www.aximobiliaria.com.br/imoveis/a-venda/casa/bauru",
  "https://www.aximobiliaria.com.br/imoveis/a-venda/terreno/bauru",
  "https://www.aximobiliaria.com.br/imoveis/piratininga",
  "https://www.b2bimoveis.com.br",
  "https://www.b2bimoveis.com.br/imoveis/a-venda/apartamento/bauru",
  "https://www.b2bimoveis.com.br/imoveis/a-venda/casa/bauru",
  "https://www.b2bimoveis.com.br/imoveis/a-venda/terreno/bauru",
  "https://www.b2bimoveis.com.br/imoveis/piratininga",
  "https://www.brunomartinsimoveis.com.br",
  "https://www.brunomartinsimoveis.com.br/",
  "https://www.canalimobiliaria.com.br",
  "https://www.canalimobiliaria.com.br/imoveis/venda",
  "https://www.canalimobiliaria.com.br/imoveis/venda/apartamento",
  "https://www.canalimobiliaria.com.br/imoveis/venda/casa",
  "https://www.casaecia.com.br",
  "https://www.casaecia.com.br/imobiliaria/casa/imoveis/59",
  "https://www.concretoimoveis.com.br",
  "https://www.concretoimoveis.com.br/comprar/Bauru/Apartamento",
  "https://www.concretoimoveis.com.br/comprar/Bauru/Casa",
  "https://www.concretoimoveis.com.br/comprar/Bauru/Terreno",
  "https://www.concretoimoveis.com.br/comprar/Piratininga/Casa",
  "https://www.concretoimoveis.com.br/comprar/Piratininga/Terreno",
  "https://www.denisegarciaimoveis.com.br",
  "https://www.denisegarciaimoveis.com.br/imoveis/a-venda/bauru",
  "https://www.eliasimoveis.com.br",
  "https://www.fabiocoppiimoveis.com.br",
  "https://www.fabiocoppiimoveis.com.br/imoveis/a-venda/casa/bauru/alphaville",
  "https://www.fenixbauru.com.br",
  "https://www.fenixbauru.com.br/",
  "https://www.gabrielaimoveis.com.br",
  "https://www.gabrielaimoveis.com.br/",
  "https://www.hanischimoveis.com.br",
  "https://www.hbtimoveis.com.br",
  "https://www.hbtimoveis.com.br/imoveis/a-venda/bauru-sp",
  "https://www.holimoveis.com",
  "https://www.holimoveis.com/imoveis/bauru/vila-industrial",
  "https://www.imobiliariaalfaeomega.com.br",
  "https://www.imobiliariaalfaeomega.com.br/buscar/comprar/imoveis/1-bauru/condominio/516-porto-fino",
  "https://www.imobiliariabauru.com.br",
  "https://www.imobiliariabauru.com.br/imoveis/bauru/vila-aviacao",
  "https://www.imobiliariacentral.com",
  "https://www.imobiliariacentral.com/venda/",
  "https://www.imobiliariagrizoni.com.br",
  "https://www.imobiliariagrizoni.com.br/venda/casa--casa-em-condominio--casa-de-praia--casa-terrea--casa-assombrada--casa-geminada/todas-as-cidades/todos-os-bairros/0-quartos/0-suite-ou-mais/0-vaga/0-banheiro-ou-mais/todos-os-condominios?valorminimo=0&valormaximo=0&pagina=1",
  "https://www.invictusimobiliaria.com.br",
  "https://www.invictusimobiliaria.com.br/imoveis/venda",
  "https://www.jaguariimoveis.com.br",
  "https://www.jaguariimoveis.com.br/",
  "https://www.jdellimoveis.com.br",
  "https://www.jdellimoveis.com.br/busca/venda",
  "https://www.jfdesouzafilho.com.br",
  "https://www.jfdesouzafilho.com.br/",
  "https://www.joelimoveis.com.br",
  "https://www.joelimoveis.com.br/",
  "https://www.jrimoveisbauru.com.br",
  "https://www.jrimoveisbauru.com.br/imoveis/a-venda/bauru-sp",
  "https://www.ksolucoesimobiliarias.com.br",
  "https://www.ksolucoesimobiliarias.com.br/imoveis/a-venda/bauru",
  "https://www.lucroimob.com.br",
  "https://www.mfximobiliaria.com.br",
  "https://www.mfximobiliaria.com.br/comprar/Agudos/Terreno/Condominio/Recanto-dos-Nobres-I",
  "https://www.mfximobiliaria.com.br/comprar/Bauru/Apartamento",
  "https://www.mfximobiliaria.com.br/comprar/Bauru/Casa",
  "https://www.mfximobiliaria.com.br/comprar/Bauru/Terreno",
  "https://www.mfximobiliaria.com.br/comprar/Piratininga/Casa/Condominio",
  "https://www.moraesimobiliaria.com.br",
  "https://www.moraesimobiliaria.com.br/imoveis/a-venda/apartamento/bauru",
  "https://www.moraesimobiliaria.com.br/imoveis/a-venda/casa/bauru",
  "https://www.moraesimobiliaria.com.br/imoveis/a-venda/terreno",
  "https://www.oa2imoveis.com.br",
  "https://www.oa2imoveis.com.br/imobiliaria/vila-aviacao/imoveis/2676",
  "https://www.padovini.com.br",
  "https://www.padovini.com.br/venda",
  "https://www.pavaniimoveis.com.br",
  "https://www.pavaniimoveis.com.br/imoveis/a-venda/apartamento/bauru",
  "https://www.pavaniimoveis.com.br/imoveis/a-venda/casa/bauru",
  "https://www.pavaniimoveis.com.br/imoveis/a-venda/terreno/bauru",
  "https://www.persichetoimoveis.com.br",
  "https://www.persichetoimoveis.com.br/imoveis",
  "https://www.portoimobiliaria.com",
  "https://www.portoimobiliaria.com/imobiliaria/venda/imoveis/5",
  "https://www.rafaelsanchesimoveis.com.br",
  "https://www.rafaelsanchesimoveis.com.br/",
  "https://www.rcoutinhoimoveis.com.br",
  "https://www.rcoutinhoimoveis.com.br/imoveis/bauru/vila-aviacao",
  "https://www.residem.com.br",
  "https://www.residem.com.br/imoveis/a-venda",
  "https://www.residem.com.br/terreno-lote/a-venda/bauru-sp",
  "https://www.residem.com.br/terreno-lote/a-venda/piratininga-sp",
  "https://www.seven7imoveis.com.br",
  "https://www.seven7imoveis.com.br/imoveis/a-venda/jardim-estoril-bauru-sp-brasil",
  "https://www.sevenaltopadrao.com.br",
  "https://www.sevenaltopadrao.com.br/",
  "https://www.taniaamorim.com.br",
  "https://www.taniaamorim.com.br/imoveis/piratininga/residencial-primavera",
  "https://www.topimoveisbauru.com.br",
  "https://www.topimoveisbauru.com.br/imoveis/a-venda/apartamento/bauru",
  "https://www.topimoveisbauru.com.br/imoveis/a-venda/casa/bauru",
  "https://www.topimoveisbauru.com.br/imoveis/terreno",
  "https://www.up7negociosimobiliarios.com.br",
  "https://www.up7negociosimobiliarios.com.br/",
  "https://www.v7negociosepropriedades.com.br",
  "https://www.v7negociosepropriedades.com.br/imoveis/venda",
  "https://www.zwickerimoveis.com.br",
  "https://www.zwickerimoveis.com.br/imoveis/a-venda/bauru-sp"
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8",
}

RARE_FEATURES = [
    "piscina aquecida", "energia solar", "fotovoltaic", "elevador",
    "esquina", "ilha gourmet", "pe direito duplo", "automacao", "sauna"
]

def norm(s: str) -> str:
    s = unicodedata.normalize("NFD", str(s or "").lower())
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return re.sub(r"[^a-z0-9\s-]", " ", s).strip()

def load_postes(path="postes_fixos_bauru.json"):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    postes = data.get("postes", {})
    keys = sorted(postes.keys(), key=len, reverse=True)
    return postes, keys

def canonical_poste_key(raw_text: str, postes: dict, sorted_keys: list):
    s = norm(raw_text)
    if not s:
        return None, None
    # Canonical condo aliases first
    rules = [
        (r"\b(guestier\s+)?(residencial\s+)?boutique\s*(iii|3)\b|\bguestier\s*(iii|3)\b", "guestier 3"),
        (r"\b(guestier\s+)?(residencial\s+)?boutique\s*(ii|2)\b|\bguestier\s*(ii|2)\b", "guestier 2"),
        (r"\b(guestier\s+)?(residencial\s+)?boutique\s*(i|1)\b|\bguestier\s*(i|1)\b", "guestier 1"),
        (r"\bharmonis\b", "harmonis"),
        (r"\btambore\b", "tambore bauru"),
        (r"\balphaville\b", "alphaville bauru"),
        (r"\blago\s+sul\b", "lago sul"),
        (r"\bvil+a\s+de\s+leon\s*(ii|2)\b", "villa de leon ii"),
        (r"\bvil+a\s+de\s+leon\s*(i|1)?\b", "villa de leon i"),
        (r"\bvil+a\s+dumont\s*(ii|2)\b", "villa dumont ii"),
        (r"\bvil+a\s+dumont\s*(i|1)?\b", "villa dumont i"),
        (r"\bvillaggio\s+di\s+roma\b", "villaggio di roma"),
        (r"\bvillaggio\s*(iii|3)\b", "villaggio iii"),
        (r"\bvillaggio\s*(ii|2)\b", "villaggio ii"),
        (r"\bvillaggio\s*(i|1)?\b", "villaggio i"),
        (r"\bspazio\s+verde\b", "spazio verde"),
        (r"\bnova\s+quinta\b", "nova quinta"),
        (r"\bterre\s+di\s+toscana\b", "terre di toscana"),
    ]
    for pat, target in rules:
        if re.search(pat, s) and target in postes:
            return target, postes[target]
    for k in sorted_keys:
        if len(k) >= 5 and k in s:
            return k, postes[k]
    return None, None

def detect_floor_band(text: str):
    s = norm(text)
    if "cobertura" in s or "penthouse" in s:
        return "cobertura"
    m = re.search(r"(\d{1,2})\s*(?:o|º|°)?\s*andar", s)
    if m:
        fl = int(m.group(1))
        if 1 <= fl <= 4:
            return "baixo"
        if 5 <= fl <= 10:
            return "medio"
        if 11 <= fl <= 45:
            return "alto"
    if "andar alto" in s:
        return "alto"
    if "andar medio" in s or "andar intermediario" in s:
        return "medio"
    if "andar baixo" in s or "terreo" in s:
        return "baixo"
    return None

def detect_type(text: str):
    s = norm(text)
    if re.search(r"\b(aluguel|locacao|aluga-se|para alugar)\b", s):
        return "locacao"
    if re.search(r"\b(apartamento|apto|cobertura|flat|studio|kitnet)\b", s):
        return "apto"
    if re.search(r"\b(chacara|sitio|fazenda|estancia|haras)\b", s):
        return "chacara"
    if re.search(r"\b(terreno|lote|area|gleba)\b", s) and not re.search(r"\b(casa|sobrado|residencia)\b", s):
        return "terreno"
    return "casa"

def parse_price(txt: str):
    m = re.search(r"R\$\s*([0-9]{1,3}(?:\.[0-9]{3})+(?:,[0-9]{2})?)", txt)
    if not m:
        return 0.0
    raw = m.group(1).replace(".", "").replace(",", ".")
    try:
        return float(raw)
    except Exception:
        return 0.0

def parse_areas(txt: str):
    vals = []
    for m in re.finditer(r"(\d{2,5}(?:[.,]\d{1,2})?)\s*m(?:2|²)", txt, re.I):
        try:
            v = float(m.group(1).replace(",", "."))
            if 20 <= v <= 50000:
                vals.append(v)
        except Exception:
            pass
    if not vals:
        return 0.0, 0.0
    if len(vals) == 1:
        return vals[0], vals[0]
    return min(vals), max(vals)

def compute_dhash(img_url: str):
    if not HAS_PIL or not img_url:
        return None
    try:
        r = requests.get(img_url, headers=HEADERS, timeout=5)
        if r.status_code != 200 or len(r.content) < 2000:
            return None
        im = Image.open(io.BytesIO(r.content)).convert("L").resize((9, 8), Image.Resampling.LANCZOS)
        px = list(im.getdata())
        bits = 0
        for row in range(8):
            for col in range(8):
                bits = (bits << 1) | (1 if px[row * 9 + col] > px[row * 9 + col + 1] else 0)
        return bits
    except Exception:
        return None

def hamming(h1, h2):
    if h1 is None or h2 is None:
        return 99
    return bin(h1 ^ h2).count("1")

def similarity_score(a: dict, b: dict) -> int:
    # 1. Visual photo match (dHash <= 8 bits => near-certain same property)
    if a.get("dhash") is not None and b.get("dhash") is not None:
        if hamming(a["dhash"], b["dhash"]) <= 8:
            return 95
    score = 0
    # 2. Price within ±5% (+35)
    p1, p2 = a["preco"], b["preco"]
    if p1 > 0 and p2 > 0 and abs(p1 - p2) / max(p1, p2) <= 0.05:
        score += 35
    # 3. Rooms/suites/parking match (+25)
    if a["quartos"] > 0 and a["quartos"] == b["quartos"] and a["vagas"] == b["vagas"]:
        score += 25
    # 4. Cross-area match ±5% (handles construída vs terreno swap!) (+25)
    areas_a = [x for x in (a["area_const"], a["area_terr"]) if x > 0]
    areas_b = [x for x in (b["area_const"], b["area_terr"]) if x > 0]
    if any(abs(x - y) / max(x, y) <= 0.05 for x in areas_a for y in areas_b):
        score += 25
    # 5. Rare features overlap (+15)
    if a["feats"] and b["feats"] and (a["feats"] & b["feats"]):
        score += 15
    return score

def deduplicate_listings(items: list) -> list:
    # Block by (poste_key, tipo) and cluster items with similarity_score >= 75
    blocks = {}
    for it in items:
        bk = (it["poste"], it["tipo"])
        blocks.setdefault(bk, []).append(it)

    unique = []
    for _, group in blocks.items():
        clusters = []
        for it in group:
            placed = False
            for cl in clusters:
                if similarity_score(it, cl[0]) >= 75:
                    cl.append(it)
                    placed = True
                    break
            if not placed:
                clusters.append([it])
        for cl in clusters:
            rep = dict(cl[0])
            rep["preco"] = statistics.median([x["preco"] for x in cl])
            rep["m2"] = statistics.median([x["m2"] for x in cl])
            rep["fontes_agrupadas"] = len(cl)
            unique.append(rep)
    return unique

def iqr_median(values: list):
    vals = sorted(v for v in values if v > 0)
    if not vals:
        return 0
    if len(vals) >= 4:
        q1 = vals[len(vals) // 4]
        q3 = vals[(3 * len(vals)) // 4]
        iqr = q3 - q1
        lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        filtered = [v for v in vals if lo <= v <= hi]
        if filtered:
            vals = filtered
    return round(statistics.median(vals))


LAZER_PATTERNS = {
    "Piscina": r"\bpiscina\b",
    "Academia": r"\b(academia|fitness|gym)\b",
    "Salão de Festas": r"salao\s+de\s+festas",
    "Churrasqueira": r"\bchurrasqueira\b",
    "Área Gourmet": r"(area\s+gourmet|espaco\s+gourmet|varanda\s+gourmet)",
    "Quadra": r"\bquadra\b",
    "Beach Tennis": r"beach\s+tennis",
    "Playground": r"\bplayground\b",
    "Portaria 24h": r"portaria\s*24",
    "Coworking": r"\bcoworking\b",
    "Pet Place": r"pet\s+place",
    "Minimercado": r"(minimercado|market\s*24)"
}

def extract_rich_signals(raw_txt: str) -> dict:
    s = norm(raw_txt)
    su_m = re.search(r"(\d)\s*suites?", s)
    ba_m = re.search(r"(\d)\s*(?:banheiros?|wcs?|banh\b)", s)
    cond_m = re.search(r"(?:condominio|cond)\s*(?:r\s*)?(\d{3,4}(?:[.,]\d{2})?)", s)
    taxa_cond = 0
    if cond_m:
        try:
            v = float(cond_m.group(1).replace(",", "."))
            if 120 <= v <= 5500:
                taxa_cond = int(round(v))
        except Exception:
            pass

    if re.search(r"(lancamento|pre\s+lancamento|na\s+planta|novo|primeira\s+locacao|entregue\s+202[4-9])", s):
        classe_idade = "novo"
    elif re.search(r"(todo\s+reformado|recem\s+reformado|reformado|sao\s+gabriel|alto\s+padrao\s+interno|cozinha\s+planejada)", s):
        classe_idade = "reformado"
    elif re.search(r"(precisa\s+reforma|original\s+de\s+epoca|antigo|sem\s+elevador|anos\s+80|anos\s+90|198\d|199\d)", s):
        classe_idade = "antigo"
    else:
        classe_idade = "seminovo"

    sem_elev = bool(re.search(r"sem\s+elevador", s))
    com_elev = bool(re.search(r"\belevador\b", s)) and not sem_elev
    lazer = [label for label, rx in LAZER_PATTERNS.items() if re.search(rx, s)]
    return {
        "suites": int(su_m.group(1)) if su_m else 0,
        "banheiros": int(ba_m.group(1)) if ba_m else 0,
        "taxa_cond": taxa_cond,
        "classe_idade": classe_idade,
        "elevador": False if sem_elev else (True if com_elev else None),
        "lazer": lazer
    }

def extract_from_url(url: str, postes: dict, sorted_keys: list):
    found = []
    try:
        r = requests.get(url, headers=HEADERS, timeout=12)
        if r.status_code != 200 or len(r.text) < 500:
            return found
        if "cf-browser-verification" in r.text or "Just a moment..." in r.text:
            return found
        html_txt = r.text[:450000]
        # 1) Try JSON-LD RealEstateListing / Product / Offer blocks first
        for jm in re.finditer(r"<script[^>]+type=[\x22\x27]application/ld\+json[\x22\x27][^>]*>(.*?)</script>", html_txt, re.S | re.I):
            try:
                obj = json.loads(jm.group(1))
                nodes = obj if isinstance(obj, list) else (obj.get("@graph", [obj]) if isinstance(obj, dict) else [])
                for nd in nodes:
                    if not isinstance(nd, dict):
                        continue
                    name = str(nd.get("name", "")) + " " + str(nd.get("description", ""))
                    offers = nd.get("offers") or {}
                    if isinstance(offers, list) and offers:
                        offers = offers[0]
                    price = float(offers.get("price", 0) or 0) if isinstance(offers, dict) else 0.0
                    if price < 60000:
                        continue
                    a_c, a_t = parse_areas(name)
                    if a_c <= 0:
                        continue
                    tipo = detect_type(name)
                    if tipo == "locacao":
                        continue
                    m2 = price / a_c
                    if (tipo in ("casa", "apto") and not (1200 <= m2 <= 25000)) or (tipo == "terreno" and not (280 <= m2 <= 6000)) or (tipo == "chacara" and not (150 <= m2 <= 4500)):
                        continue
                    pk, coords = canonical_poste_key(name, postes, sorted_keys)
                    if not pk:
                        continue
                    s_n = norm(name)
                    q_m = re.search(r"(\d)\s*(?:quartos?|dorms?|suites?)", s_n)
                    v_m = re.search(r"(\d)\s*(?:vagas?|garagem)", s_n)
                    found.append({
                        "poste": pk, "coords": coords, "tipo": tipo,
                        "preco": price, "area_const": a_c, "area_terr": a_t, "m2": m2,
                        "quartos": int(q_m.group(1)) if q_m else 0,
                        "vagas": int(v_m.group(1)) if v_m else 0,
                        "andar": detect_floor_band(name) if tipo == "apto" else None,
                        "feats": set(f for f in RARE_FEATURES if f in s_n),
                        "rich": extract_rich_signals(name),
                        "dhash": None
                    })
            except Exception:
                pass
        # 2) Fallback: lightweight card chunk extraction
        chunks = re.split(r"<(?:article|li|div)[^>]+class=[\x22\x27][^\x22\x27]*(?:card|imovel|property|listing|item)[^\x22\x27]*[\x22\x27][^>]*>", html_txt, flags=re.I)
        for ch in chunks[1:45]:
            clean = re.sub(r"<[^>]+>", " ", ch[:2800])
            price = parse_price(clean)
            if price < 60000 or price > 25000000:
                continue
            a_c, a_t = parse_areas(clean)
            if a_c <= 0:
                continue
            tipo = detect_type(clean)
            if tipo == "locacao":
                continue
            m2 = price / a_c
            if (tipo in ("casa", "apto") and not (1200 <= m2 <= 25000)) or (tipo == "terreno" and not (280 <= m2 <= 6000)) or (tipo == "chacara" and not (150 <= m2 <= 4500)):
                continue
            pk, coords = canonical_poste_key(clean, postes, sorted_keys)
            if not pk:
                continue
            s_n = norm(clean)
            q_m = re.search(r"(\d)\s*(?:quartos?|dorms?|suites?)", s_n)
            v_m = re.search(r"(\d)\s*(?:vagas?|garagem)", s_n)
            found.append({
                "poste": pk, "coords": coords, "tipo": tipo,
                "preco": price, "area_const": a_c, "area_terr": a_t, "m2": m2,
                "quartos": int(q_m.group(1)) if q_m else 0,
                "vagas": int(v_m.group(1)) if v_m else 0,
                "andar": detect_floor_band(clean) if tipo == "apto" else None,
                "feats": set(f for f in RARE_FEATURES if f in s_n),
                "rich": extract_rich_signals(clean),
                "dhash": None
            })
    except Exception:
        pass
    return found


ZONA_MAP = {
    "Zona Sul": ("vila aviacao", "jardim estoril", "estoril", "jardim america", "infante", "tambore", "villaggio", "villa de leon", "lago sul", "spazio verde", "shangri", "tivoli", "samambaia", "jardim europa", "jardim contorno", "recanto dos nobres", "terracota", "terre di toscana"),
    "Piratininga": ("piratininga", "guestier", "harmonis", "vale florido", "avila", "altaris", "vila do golf"),
    "Centro / Altos": ("centro", "altos da cidade", "higienopolis", "vila universitaria", "vila cardia", "vila falcao", "jardim brasil"),
    "Zona Norte": ("nacoes", "mary dota", "beija flor", "gasparini", "santa edwiges", "parque das nacoes", "jaragua"),
    "Zona Leste / Oeste": ("geisel", "redentor", "pagani", "vila souto", "bela vista", "terra branca", "aeroporto", "independencia", "ouro verde", "nova bauru")
}

def classify_zona(pk: str) -> str:
    s = norm(pk)
    for z, kws in ZONA_MAP.items():
        if any(kw in s for kw in kws):
            return z
    return "Outras Regiões"

def update_bolsa_history(payload: dict, unique_items: list, hist_path: str = "historico_bolsa_bauru.json"):
    now_iso = payload.get("updatedAt") or datetime.now(timezone.utc).isoformat()
    if os.path.exists(hist_path):
        try:
            with open(hist_path, "r", encoding="utf-8") as f:
                hist = json.load(f)
        except Exception:
            hist = {}
    else:
        hist = {}

    snapshots = hist.get("snapshots", [])
    tracked = hist.get("tracked", {})
    price_events = hist.get("price_events", [])

    # 1) Calcula médias globais por tipo e por zona para este snapshot (6h)
    all_casas = [x["m2"] for x in unique_items if x["tipo"] == "casa"]
    all_aptos = [x["m2"] for x in unique_items if x["tipo"] == "apto"]
    all_terr = [x["m2"] for x in unique_items if x["tipo"] == "terreno"]
    all_res = all_casas + all_aptos

    zonas_snap = {}
    for z in ZONA_MAP.keys():
        z_vals = [x["m2"] for x in unique_items if x["tipo"] in ("casa", "apto") and classify_zona(x["poste"]) == z]
        if z_vals:
            zonas_snap[z] = {"m2": iqr_median(z_vals), "qtd": len(z_vals)}

    bairros_snap = {}
    for k, rec in (payload.get("bairros") or {}).items():
        m2v = rec.get("casaProntaM2") or rec.get("aptoM2") or rec.get("terrenoInteiroM2") or 0
        if m2v:
            bairros_snap[k] = {"nome": rec.get("nome", k.title()), "m2": int(round(m2v)), "aptoM2": int(round(rec.get("aptoM2") or 0)), "casaM2": int(round(rec.get("casaProntaM2") or 0)), "qtd": int(rec.get("amostras") or 0)}

    condos_snap = {}
    for k, rec in (payload.get("condominios") or {}).items():
        m2v = rec.get("casaCondM2") or rec.get("aptoM2") or rec.get("terrenoCondM2") or 0
        if m2v:
            condos_snap[k] = {"nome": rec.get("nome", k.title()), "m2": int(round(m2v)), "qtd": int(rec.get("amostras") or 0)}

    snap = {
        "ts": now_iso,
        "geralM2": int(round(iqr_median(all_res))) if all_res else 0,
        "casaM2": int(round(iqr_median(all_casas))) if all_casas else 0,
        "aptoM2": int(round(iqr_median(all_aptos))) if all_aptos else 0,
        "terrenoM2": int(round(iqr_median(all_terr))) if all_terr else 0,
        "amostras": len(unique_items),
        "zonas": zonas_snap,
        "bairros": bairros_snap,
        "condominios": condos_snap
    }
    snapshots.append(snap)
    snapshots = snapshots[-360:]  # retém últimos 90 dias (4 leituras/dia)

    # 2) Rastreador de Quedas & Altas Reais no MESMO imóvel (fingerprint leve)
    for it in unique_items:
        fp = f"{it['poste']}|{it['tipo']}|{int(round(it['area_const']/5.0)*5)}|{it.get('quartos',0)}|{it.get('vagas',0)}"
        preco_now = int(round(it["preco"]))
        prev = tracked.get(fp)
        if prev:
            old_p = int(prev.get("preco", 0))
            if old_p > 0 and preco_now != old_p:
                diff_pct = ((preco_now - old_p) / old_p) * 100.0
                # Ignora ruídos extremos (>35% costuma ser outro imóvel no mesmo poste) ou <1.5%
                if 1.5 <= abs(diff_pct) <= 35.0:
                    price_events.insert(0, {
                        "ts": now_iso,
                        "poste": it["poste"].title(),
                        "zona": classify_zona(it["poste"]),
                        "tipo": it["tipo"],
                        "area": int(round(it["area_const"])),
                        "quartos": it.get("quartos", 0),
                        "precoAnterior": old_p,
                        "precoAtual": preco_now,
                        "diffPct": round(diff_pct, 1)
                    })
            tracked[fp] = {"preco": preco_now, "lastSeen": now_iso}
        else:
            tracked[fp] = {"preco": preco_now, "lastSeen": now_iso}

    # Mantém tracked enxuto (últimos 2500 fingerprints) e últimos 80 eventos reais
    if len(tracked) > 2500:
        sorted_fps = sorted(tracked.items(), key=lambda kv: kv[1].get("lastSeen", ""), reverse=True)[:2500]
        tracked = dict(sorted_fps)
    price_events = price_events[:80]

    # Arquivo diário permanente (1 fechamento/dia por anos — nunca apaga!)
    daily_archive = hist.get("daily_archive", [])
    day_key = now_iso[:10]
    daily_rec = {
        "day": day_key, "ts": now_iso,
        "geralM2": snap["geralM2"], "casaM2": snap["casaM2"], "aptoM2": snap["aptoM2"], "terrenoM2": snap["terrenoM2"],
        "amostras": snap["amostras"], "zonas": snap["zonas"]
    }
    if daily_archive and daily_archive[-1].get("day") == day_key:
        daily_archive[-1] = daily_rec
    else:
        daily_archive.append(daily_rec)

    hist_out = {
        "ok": True,
        "version": "bolsa_v3_binance",
        "updatedAt": now_iso,
        "totalSnapshots": len(snapshots),
        "totalDays": len(daily_archive),
        "snapshots": snapshots,
        "daily_archive": daily_archive,
        "price_events": price_events,
        "tracked": tracked
    }
    with open(hist_path, "w", encoding="utf-8") as f:
        json.dump(hist_out, f, ensure_ascii=False, separators=(",", ":"))
    print(f"OK {hist_path}: snapshots={len(snapshots)} events={len(price_events)} tracked={len(tracked)}")

def main():
    t0 = time.time()
    postes, sorted_keys = load_postes()
    all_raw = []
    ok_sites = 0
    with ThreadPoolExecutor(max_workers=10) as ex:
        futs = {ex.submit(extract_from_url, u, postes, sorted_keys): u for u in AGENCY_URLS}
        for fut in as_completed(futs):
            res = fut.result()
            if res:
                ok_sites += 1
                all_raw.extend(res)

    unique_items = deduplicate_listings(all_raw)
    by_poste = {}
    for it in unique_items:
        by_poste.setdefault(it["poste"], []).append(it)

    bairros_out = {}
    condos_out = {}
    condo_kw = ("guestier", "harmonis", "tambore", "alphaville", "lago sul", "villa de leon", "villa dumont", "villaggio", "spazio", "quinta ranieri", "nova quinta", "terre di toscana", "avila", "altaris", "vale florido", "tivoli", "samambaia", "sauipe", "castelbello")

    for pk, items in by_poste.items():
        casas = [x["m2"] for x in items if x["tipo"] == "casa"]
        terrenos = [x["m2"] for x in items if x["tipo"] == "terreno"]
        aptos = [x for x in items if x["tipo"] == "apto"]
        chacaras = [x["m2"] for x in items if x["tipo"] == "chacara"]

        apto_por_andar = {}
        for band in ("baixo", "medio", "alto", "cobertura"):
            band_vals = [x["m2"] for x in aptos if x.get("andar") == band]
            if band_vals:
                apto_por_andar[band] = {"m2": iqr_median(band_vals), "qtd": len(band_vals)}

        # V2.0 — Médias segmentadas por idade/padrão, quartos, lazer, elevador e taxa de condomínio
        casas_items = [x for x in items if x["tipo"] == "casa"]
        apto_por_idade = {}
        casa_por_idade = {}
        for cls_id in ("novo", "reformado", "seminovo", "antigo"):
            a_vals = [x["m2"] for x in aptos if (x.get("rich") or {}).get("classe_idade") == cls_id]
            if a_vals:
                apto_por_idade[cls_id] = {"m2": iqr_median(a_vals), "qtd": len(a_vals)}
            c_vals = [x["m2"] for x in casas_items if (x.get("rich") or {}).get("classe_idade") == cls_id]
            if c_vals:
                casa_por_idade[cls_id] = {"m2": iqr_median(c_vals), "qtd": len(c_vals)}

        apto_por_quartos = {}
        for q_lbl, q_fn in (("1q", lambda q: q == 1), ("2q", lambda q: q == 2), ("3q", lambda q: q == 3), ("4q+", lambda q: q >= 4)):
            qv = [x["m2"] for x in aptos if q_fn(int(x.get("quartos") or 0))]
            if qv:
                apto_por_quartos[q_lbl] = {"m2": iqr_median(qv), "qtd": len(qv)}

        lazer_freq = {}
        taxas_cond = []
        elev_known = []
        q_list = [int(x["quartos"]) for x in items if int(x.get("quartos") or 0) > 0]
        v_list = [int(x["vagas"]) for x in items if int(x.get("vagas") or 0) > 0]
        for x in items:
            rc = x.get("rich") or {}
            for lz in rc.get("lazer", []):
                lazer_freq[lz] = lazer_freq.get(lz, 0) + 1
            if rc.get("taxa_cond", 0) > 0:
                taxas_cond.append(rc["taxa_cond"])
            if rc.get("elevador") is not None:
                elev_known.append(1 if rc["elevador"] else 0)

        lazer_top = [k for k, _ in sorted(lazer_freq.items(), key=lambda kv: -kv[1])[:8]]
        perfil_local = {
            "lazerTop": lazer_top,
            "taxaCondMediana": iqr_median(taxas_cond) if taxas_cond else 0,
            "pctComElevador": int(round((sum(elev_known) / len(elev_known)) * 100)) if elev_known else None,
            "quartosMediana": int(round(iqr_median(q_list))) if q_list else 0,
            "vagasMediana": int(round(iqr_median(v_list))) if v_list else 0
        }

        coords = items[0]["coords"]
        rec = {
            "nome": pk.title(),
            "cidade": "Piratininga" if any(w in pk for w in ("guestier", "villa de leon", "avila", "altaris", "piratininga", "vale florido")) else "Bauru",
            "lat": coords[0],
            "lng": coords[1],
            "amostras": len(items),
            "casaProntaM2": iqr_median(casas),
            "terrenoInteiroM2": iqr_median(terrenos),
            "aptoM2": iqr_median([x["m2"] for x in aptos]),
            "aptoAvaliados": len(aptos),
            "aptoPorAndar": apto_por_andar,
            "aptoPorIdade": apto_por_idade,
            "casaPorIdade": casa_por_idade,
            "aptoPorQuartos": apto_por_quartos,
            "perfilLocal": perfil_local,
            "chacaraM2": iqr_median(chacaras),
            "fonte": "github_hybrid_v2_rico"
        }
        if any(kw in pk for kw in condo_kw):
            rec["terrenoCondM2"] = rec["terrenoInteiroM2"]
            rec["casaCondM2"] = rec["casaProntaM2"]
            condos_out[pk] = rec
        else:
            bairros_out[pk] = rec

    payload = {
        "ok": True,
        "source": "github_actions_hybrid_v2_rico",
        "updatedAt": datetime.now(timezone.utc).isoformat(),
        "stats": {
            "sites_consultados": len(AGENCY_URLS),
            "sites_com_dados": ok_sites,
            "anuncios_brutos": len(all_raw),
            "imoveis_unicos": len(unique_items),
            "postes_ativos": len(bairros_out) + len(condos_out),
            "duracao_seg": round(time.time() - t0, 1)
        },
        "bairros": bairros_out,
        "condominios": condos_out
    }
    with open("mercado_bauru.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
    print("OK mercado_bauru.json:", payload["stats"])
    update_bolsa_history(payload, unique_items)

if __name__ == "__main__":
    main()
