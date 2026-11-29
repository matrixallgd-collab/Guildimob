#!/usr/bin/env python3
"""
GUILD IMOB — Gerador SEO Automático V3 (100% Gratuito via GitHub Actions)
- Gera 1 página HTML estática completa e SEM redirecionamento (zero cloaking!) por imóvel em /imovel/<slug>/index.html
- Gera 1 página-hub estática rica por Bairro e Condomínio em /bairros/<slug>.html com preço/m² real (81 imobiliárias), lazer oficial, imóveis disponíveis e FAQPage Schema
- Gera sitemap.xml completo e atualizado automaticamente
"""
import os, re, json, html, urllib.request, unicodedata
from datetime import datetime, timezone

SITE_URL = "https://guildimob.com"
API_URL = "https://script.google.com/macros/s/AKfycbx8WPOIIrLHjj_e9s_ZgXpriYzY4pTQi1N0a-LTbSSlacUMxE9l0dHioUTAga7-_LTp4A/exec"
GA4_ID = "G-BTB03PK7LE"

STATIC_TOOLS = [
    ("quanto-vale-meu-imovel-bauru.html", "0.95", "weekly"),
    ("construir-ou-comprar-bauru.html", "0.90", "weekly"),
    ("simulador-financiamento-itbi-bauru.html", "0.90", "weekly"),
    ("simulador-permuta-bauru.html", "0.90", "weekly"),
    ("preco-metro-quadrado-bauru.html", "0.95", "daily"),
    ("anunciar-imovel-gratis-bauru.html", "0.95", "weekly"),
]

CONDO_LAZER = {
    "guestier": ["Portaria 24h", "Praia Privativa", "Acqua Park", "Piscina c/ Bar Molhado", "Spa & Sauna", "Arena Beach Tennis", "Quadra de Tênis", "Cinema ao Ar Livre", "Restaurante Temático", "Trilha de Caminhada"],
    "harmonis": ["Portaria 24h", "5 Clubes Exclusivos", "Clube de Golfe", "Clube dos Lagos (Pesca)", "Clube Reserve", "Clube Social & Restaurante", "Clube Sports", "Parque Urbano 240 mil m²", "Rede Elétrica Subterrânea"],
    "tambore": ["Portaria 24h", "Clube 7 mil m²", "Piscina Raia 25m", "Academia Fitness", "Salão de Festas Gourmet", "Quadras de Tênis", "Quadra Poliesportiva", "Campo de Futebol", "Ciclovia"],
    "alphaville": ["Portaria 24h", "Clube Completo", "Piscina Adulto/Infantil", "Academia", "Salão de Festas", "Quadra de Tênis", "Quadra Poliesportiva", "Campo de Futebol"],
    "lago sul": ["Portaria 24h", "Lago Contemplativo", "Pista de Caminhada", "Quadra de Tênis", "Quadra Poliesportiva", "Salão de Festas", "Academia"],
    "villaggio": ["Portaria 24h", "Salão de Festas", "Quadra Poliesportiva", "Quadra de Tênis", "Playground", "Pista de Caminhada", "Área Verde"],
    "terre di toscana": ["Portaria 24h", "Piscinas", "Sauna", "Academia", "Salão de Festas", "Beach Tennis", "Quadra de Tênis", "Coworking", "Área Verde 40 mil m²"],
    "spazio verde": ["Portaria 24h", "Piscina", "Academia", "Salão de Festas", "Espaço Gourmet", "Quadra de Tênis", "Playground"],
    "terracota": ["Portaria 24h", "Piscinas Climatizadas", "Academia Completa", "Salão de Festas", "Beach Tennis", "Quadra de Tênis", "Pista de Caminhada 3 km"],
    "recanto dos nobres": ["Portaria 24h", "Ronda Noturna", "Poço Artesiano", "Área de Lazer", "Área Verde Preservada"],
    "villa de leon": ["Portaria 24h", "Área de Lazer Completa", "Piscina", "Salão de Festas", "Quadras Esportivas", "Área Verde"],
    "vale do igapo": ["Portaria 24h", "Lagos", "Clube Social", "Quadras Esportivas", "Área Verde Preservada"],
}

FAVICON_HEAD = f"""  <link rel="icon" type="image/png" sizes="48x48" href="{SITE_URL}/favicon-48x48.png">
  <link rel="icon" type="image/png" sizes="96x96" href="{SITE_URL}/favicon-96x96.png">
  <link rel="icon" type="image/png" sizes="192x192" href="{SITE_URL}/favicon.png">
  <link rel="shortcut icon" href="{SITE_URL}/favicon.ico">
  <link rel="apple-touch-icon" sizes="180x180" href="{SITE_URL}/apple-touch-icon.png">
  <link rel="manifest" href="{SITE_URL}/site.webmanifest">"""

BASE_CSS = """
  :root{--bg:#060D1A;--card:rgba(11,21,40,.88);--gold:#D4AF37;--gold2:#F3E5AB;--em:#34D399;--txt:#F8FAFC;--mut:#94A3B8;--bd:rgba(212,175,55,.26)}
  *{box-sizing:border-box}body{margin:0;font-family:'Plus Jakarta Sans',system-ui,-apple-system,sans-serif;background:radial-gradient(circle at 20% 0%,#11203B,#060D1A 65%);color:var(--txt);line-height:1.55}
  h1,h2,.serif{font-family:'Cormorant Garamond',Georgia,serif;letter-spacing:.015em}
  header{position:sticky;top:0;z-index:50;backdrop-filter:blur(16px);background:rgba(6,13,26,.92);border-bottom:1px solid var(--bd);padding:10px 14px;display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap}
  .brand{display:flex;align-items:center;gap:9px;text-decoration:none;color:var(--gold2);font-weight:700;font-size:1.15rem;font-family:'Cormorant Garamond',Georgia,serif}
  .brand img{width:30px;height:30px;border-radius:8px}
  .nav{display:flex;gap:6px;flex-wrap:wrap}.nb{text-decoration:none;color:var(--gold2);border:1px solid var(--bd);border-radius:999px;padding:6px 11px;font-size:.75rem;font-weight:700;background:rgba(11,21,40,.75)}
  .nb-g{background:linear-gradient(135deg,#F3E5AB,#D4AF37,#B58E24);color:#060D1A;border:none}
  main{max-width:920px;margin:0 auto;padding:18px 14px 48px}
  .card{background:var(--card);border:1px solid var(--bd);border-radius:20px;padding:18px;margin-bottom:16px;box-shadow:0 18px 40px rgba(0,0,0,.4)}
  h1{margin:0 0 8px;color:var(--gold2);font-size:clamp(1.5rem,4.5vw,2.2rem);line-height:1.18}
  h2{margin:0 0 10px;color:var(--gold2);font-size:1.3rem}
  .price{color:var(--em);font-size:1.45rem;font-weight:800;margin:8px 0}
  .hero-img{width:100%;max-height:420px;object-fit:cover;border-radius:14px;border:1px solid var(--bd);margin:10px 0}
  .pills{display:flex;gap:7px;flex-wrap:wrap;margin:10px 0}.pill{background:rgba(6,13,26,.8);border:1px solid var(--bd);border-radius:999px;padding:5px 11px;font-size:.76rem;font-weight:700;color:#e2e8f0}
  .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px;margin-top:12px}
  .mini{background:rgba(6,13,26,.78);border:1px solid var(--bd);border-radius:15px;padding:13px;text-decoration:none;color:inherit;display:flex;flex-direction:column;gap:5px}
  .mini img{width:100%;height:150px;object-fit:cover;border-radius:10px}
  .btn{display:inline-flex;align-items:center;justify-content:center;gap:7px;padding:11px 16px;border-radius:12px;font-weight:800;font-size:.86rem;text-decoration:none}
  .btn-g{background:linear-gradient(135deg,#F3E5AB,#D4AF37,#B58E24);color:#060D1A}.btn-e{background:linear-gradient(135deg,#34D399,#10B981,#059669);color:#04120C}
  .kpi-row{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:9px;margin:12px 0}
  .kpi{background:rgba(6,13,26,.8);border:1px solid var(--bd);border-radius:13px;padding:11px;text-align:center}
  .kpi small{display:block;font-size:.68rem;color:var(--mut);text-transform:uppercase;font-weight:700}.kpi strong{font-size:1.15rem;color:var(--gold2)}
  .faq h3{margin:10px 0 4px;font-size:.92rem;color:#fff}.faq p{margin:0 0 8px;font-size:.82rem;color:#cbd5e1}
  .bc{font-size:.74rem;color:var(--mut);margin-bottom:10px}.bc a{color:var(--gold2);text-decoration:none}
  footer{max-width:920px;margin:0 auto;padding:0 14px 36px;display:flex;gap:7px;flex-wrap:wrap;justify-content:center}
"""

def norm_str(s):
    s = unicodedata.normalize("NFD", str(s or "").lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn").strip()

def slugify(s):
    s = norm_str(s)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:85] or "imovel"

def title_pt(s):
    s = re.sub(r"\s*-\s*$", "", str(s or "").strip()).lower()
    words = s.split()
    minor = {"de", "da", "do", "dos", "das", "e", "em", "no", "na"}
    roman = {"i": "I", "ii": "II", "iii": "III", "iv": "IV"}
    out = []
    for i, w in enumerate(words):
        if w in roman: out.append(roman[w])
        elif i > 0 and w in minor: out.append(w)
        else: out.append(w.capitalize())
    return " ".join(out)

def brl(val):
    try:
        n = float(val or 0)
        if n <= 0: return ""
        return "R$ " + f"{int(round(n)):,}".replace(",", ".")
    except Exception:
        return ""

def make_prop_title(it):
    tipo = str(it.get("tipo") or "Imóvel").strip()
    bairro_raw = str(it.get("bairro") or "Bauru").strip()
    bairro = title_pt(bairro_raw.split("—")[0].split("-")[0].strip() or "Bauru")
    is_land = any(w in norm_str(tipo) for w in ("terreno", "lote", "area", "gleba"))
    suites = int(float(it.get("suites") or 0))
    quartos = int(float(it.get("quartos") or 0))
    q_txt = ""
    if not is_land:
        if suites == 1: q_txt = " 1 Suíte"
        elif suites > 1: q_txt = f" {suites} Suítes"
        elif quartos == 1: q_txt = " 1 Quarto"
        elif quartos > 1: q_txt = f" {quartos} Quartos"
    return f"{tipo}{q_txt} em {bairro} — GUILD IMOB"[:64]

def header_html():
    return f"""<header>
  <a class="brand" href="{SITE_URL}/"><img src="{SITE_URL}/favicon-48x48.png" alt="GUILD IMOB"><span>GUILD IMOB</span></a>
  <div class="nav">
    <a class="nb" href="{SITE_URL}/">🏠 Imóveis</a>
    <a class="nb" href="{SITE_URL}/quanto-vale-meu-imovel-bauru.html">💰 Avaliador</a>
    <a class="nb" href="{SITE_URL}/construir-ou-comprar-bauru.html">🏗️ Construir</a>
    <a class="nb nb-g" href="{SITE_URL}/#anunciar">🏛️ Anunciar Grátis</a>
  </div>
</header>"""

def footer_links_html():
    return f"""<footer>
  <a class="nb" href="{SITE_URL}/">🏠 Catálogo GUILD IMOB</a>
  <a class="nb" href="{SITE_URL}/quanto-vale-meu-imovel-bauru.html">💰 Quanto Vale Meu Imóvel</a>
  <a class="nb" href="{SITE_URL}/construir-ou-comprar-bauru.html">🏗️ Construir ou Comprar</a>
  <a class="nb" href="{SITE_URL}/simulador-financiamento-itbi-bauru.html">🏦 Financiamento + ITBI</a>
  <a class="nb" href="{SITE_URL}/simulador-permuta-bauru.html">🔄 Permuta</a>
  <a class="nb" href="{SITE_URL}/preco-metro-quadrado-bauru.html">📊 Ranking m² Bauru</a>
</footer>"""

def render_property_page(it, slug, bairro_slug):
    page_url = f"{SITE_URL}/imovel/{slug}/"
    target_url = f"{SITE_URL}/?imovel={slug}"
    title = make_prop_title(it)
    tipo = str(it.get("tipo") or "Imóvel").strip()
    bairro = title_pt(str(it.get("bairro") or "Bauru").split("—")[0].strip())
    cidade = str(it.get("cidade") or "Bauru - SP").strip()
    val = float(it.get("valor") or it.get("preco") or 0)
    val_str = brl(val)
    area = float(it.get("area") or it.get("areaConstruida") or it.get("metragem") or 0)
    terreno = float(it.get("areaTerreno") or it.get("terreno") or 0)
    quartos = int(float(it.get("quartos") or 0))
    suites = int(float(it.get("suites") or 0))
    vagas = int(float(it.get("vagas") or 0))
    codigo = str(it.get("codigo") or it.get("id") or "").strip()
    desc_raw = str(it.get("descricao") or f"{tipo} disponível em {bairro}, {cidade}. Curadoria GUILD IMOB.").strip()
    meta_desc = f"{tipo} à venda em {bairro} ({cidade})" + (f" com {int(area)} m²" if area > 0 else "") + (f" por {val_str}" if val_str else "") + ". Curadoria GUILD IMOB CRECI J-50143."
    imgs = it.get("imagens") or it.get("fotos") or []
    hero_img = ""
    if isinstance(imgs, list) and imgs:
        first = imgs[0]
        hero_img = first.get("url") or first.get("full") or "" if isinstance(first, dict) else str(first)
    if not hero_img or hero_img.startswith("data:"):
        hero_img = f"{SITE_URL}/favicon.png"

    pills = []
    if area > 0: pills.append(f"📐 {int(area)} m² construídos")
    if terreno > 0: pills.append(f"🗺️ {int(terreno)} m² terreno")
    if quartos > 0: pills.append(f"🛏️ {quartos} {'quarto' if quartos==1 else 'quartos'}")
    if suites > 0: pills.append(f"👑 {suites} {'suíte' if suites==1 else 'suítes'}")
    if vagas > 0: pills.append(f"🚗 {vagas} {'vaga' if vagas==1 else 'vagas'}")
    if codigo: pills.append(f"🔖 Cód. {codigo}")

    ld = {
        "@context": "https://schema.org",
        "@type": "RealEstateListing",
        "name": title,
        "description": meta_desc,
        "url": page_url,
        "image": hero_img,
        "offers": {"@type": "Offer", "priceCurrency": "BRL", "price": int(round(val))} if val > 0 else None,
        "address": {"@type": "PostalAddress", "addressLocality": cidade, "addressRegion": "SP", "addressCountry": "BR"}
    }
    ld = {k: v for k, v in ld.items() if v is not None}

    return f"""<!DOCTYPE html>
<html lang="pt-BR"><head>
  <meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(meta_desc[:160])}">
  <link rel="canonical" href="{html.escape(page_url)}">
{FAVICON_HEAD}
  <meta property="og:type" content="website"><meta property="og:site_name" content="GUILD IMOB">
  <meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(meta_desc[:160])}">
  <meta property="og:url" content="{html.escape(page_url)}"><meta property="og:image" content="{html.escape(hero_img)}">
  <link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap" rel="stylesheet" media="print" onload="this.media='all'">
  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
  <script async src="https://www.googletagmanager.com/gtag/js?id={GA4_ID}"></script>
  <script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{GA4_ID}');</script>
  <style>{BASE_CSS}</style>
</head><body>
{header_html()}
<main>
  <div class="bc"><a href="{SITE_URL}/">GUILD IMOB</a> › <a href="{SITE_URL}/bairros/{bairro_slug}.html">{html.escape(bairro)}</a> › {html.escape(tipo)}</div>
  <article class="card">
    <h1>{html.escape(title.replace(" — GUILD IMOB", ""))}</h1>
    <div style="font-size:.85rem;color:#cbd5e1;">📍 {html.escape(bairro)} — {html.escape(cidade)}</div>
    {f'<div class="price">{html.escape(val_str)}</div>' if val_str else ''}
    {f'<img class="hero-img" src="{html.escape(hero_img)}" alt="{html.escape(title)}" loading="eager">' if hero_img and not hero_img.endswith('favicon.png') else ''}
    <div class="pills">{''.join(f'<span class="pill">{html.escape(p)}</span>' for p in pills)}</div>
    <p style="font-size:.9rem;color:#e2e8f0;white-space:pre-line;">{html.escape(desc_raw[:1400])}</p>
    <div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:16px;">
      <a class="btn btn-g" href="{html.escape(target_url)}">🏛️ Ver Fotos, Mapa e Simular Parcelas →</a>
      <a class="btn btn-e" href="{SITE_URL}/bairros/{bairro_slug}.html">📍 Ver Mais Imóveis e Preço/m² em {html.escape(bairro)}</a>
    </div>
  </article>
</main>
{footer_links_html()}
</body></html>"""

def render_bairro_page(b_obj, b_slug, props_in_bairro, neighbor_links):
    nome = title_pt(b_obj.get("nome") or b_slug.replace("-", " "))
    cidade = str(b_obj.get("cidade") or "Bauru - SP").strip()
    cid_short = cidade.split("-")[0].strip() or "Bauru"
    amostras = int(b_obj.get("amostras") or 0)
    casa_m2 = float(b_obj.get("casaProntaM2") or b_obj.get("casaM2") or 0)
    alto_m2 = float(b_obj.get("casaCompletaM2") or 0)
    apto_m2 = float(b_obj.get("aptoM2") or 0)
    terr_m2 = float(b_obj.get("terrenoInteiroM2") or b_obj.get("terrenoM2") or 0)

    page_url = f"{SITE_URL}/bairros/{b_slug}.html"
    title = f"Casas e Imóveis à Venda em {nome}, {cid_short} | Preço m² 2026 — GUILD IMOB"[:68]
    desc = f"Veja casas, terrenos e o preço real do metro quadrado em {nome} ({cid_short}). " + (f"Média de casas: {brl(casa_m2)}/m². " if casa_m2 > 0 else "") + "Curadoria e avaliação grátis GUILD IMOB."

    # Lazer oficial se for condomínio
    nk = norm_str(nome)
    lazer = []
    for k, arr in CONDO_LAZER.items():
        if k in nk:
            lazer = arr
            break

    kpis = []
    if casa_m2 > 0: kpis.append(("Casa Pronta / m²", f"{brl(casa_m2)}/m²"))
    if alto_m2 > 0: kpis.append(("Alto Padrão / m²", f"{brl(alto_m2)}/m²"))
    if apto_m2 > 0: kpis.append(("Apartamento / m²", f"{brl(apto_m2)}/m²"))
    if terr_m2 > 0: kpis.append(("Terreno / m²", f"{brl(terr_m2)}/m²"))

    faq_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": f"Quanto custa o metro quadrado em {nome}, {cid_short}?",
                "acceptedAnswer": {"@type": "Answer", "text": f"Com base em {amostras} amostras monitoradas pela GUILD IMOB em {nome}, o valor mediano de referência é " + (f"{brl(casa_m2)}/m² para casas" if casa_m2 > 0 else "atualizado semanalmente no nosso Radar de Mercado") + (f" e {brl(terr_m2)}/m² para terrenos." if terr_m2 > 0 else ".")}
            },
            {
                "@type": "Question",
                "name": f"Como avaliar ou vender meu imóvel em {nome}?",
                "acceptedAnswer": {"@type": "Answer", "text": f"Você pode usar o Avaliador Gratuito da GUILD IMOB para calcular o valor estimado por metragem, terreno, cômodos e acabamento, ou cadastrar seu imóvel gratuitamente em guildimob.com/#anunciar."}
            }
        ]
    }
    bc_ld = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "GUILD IMOB", "item": f"{SITE_URL}/"},
            {"@type": "ListItem", "position": 2, "name": f"Imóveis em {nome}", "item": page_url}
        ]
    }

    cards_html = ""
    if props_in_bairro:
        items_html = []
        for p, p_slug in props_in_bairro[:12]:
            pt = make_prop_title(p).replace(" — GUILD IMOB", "")
            pv = brl(p.get("valor") or p.get("preco") or 0)
            p_imgs = p.get("imagens") or p.get("fotos") or []
            p_img = ""
            if isinstance(p_imgs, list) and p_imgs:
                f0 = p_imgs[0]
                p_img = f0.get("url") or f0.get("full") or "" if isinstance(f0, dict) else str(f0)
            items_html.append(f'<a class="mini" href="{SITE_URL}/imovel/{p_slug}/">{f"<img src={json.dumps(p_img)} alt={json.dumps(pt)} loading=lazy>" if p_img and not p_img.startswith("data:") else ""}<strong>{html.escape(pt)}</strong><span style="color:#34D399;font-weight:800;">{html.escape(pv or "Consulte")}</span></a>')
        cards_html = f'<section class="card"><h2>🏡 Imóveis Selecionados em {html.escape(nome)}</h2><div class="grid">{"".join(items_html)}</div></section>'
    else:
        cards_html = f'<section class="card"><h2>🏡 Procurando ou Vendendo Imóvel em {html.escape(nome)}?</h2><p style="font-size:.88rem;color:#cbd5e1;">Nosso estoque em {html.escape(nome)} gira rápido e trabalhamos com captação ativa e rede de parceiros em {html.escape(cid_short)}. Veja o catálogo completo ao vivo ou cadastre seu imóvel gratuitamente.</p><div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:10px;"><a class="btn btn-g" href="{SITE_URL}/">🔍 Ver Catálogo Completo</a><a class="btn btn-e" href="{SITE_URL}/#anunciar">🏛️ Cadastrar Imóvel em {html.escape(nome)}</a></div></section>'

    lazer_html = f'<div class="pills">{"".join(f"<span class=pill>✨ {html.escape(x)}</span>" for x in lazer)}</div>' if lazer else ""
    nb_html = "".join(f'<a class="nb" href="{SITE_URL}/bairros/{ns}.html">{html.escape(nn)}</a>' for nn, ns in neighbor_links[:10])

    return f"""<!DOCTYPE html>
<html lang="pt-BR"><head>
  <meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc[:160])}">
  <link rel="canonical" href="{html.escape(page_url)}">
{FAVICON_HEAD}
  <meta property="og:type" content="website"><meta property="og:site_name" content="GUILD IMOB">
  <meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc[:160])}">
  <meta property="og:url" content="{html.escape(page_url)}"><meta property="og:image" content="{SITE_URL}/favicon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap" rel="stylesheet" media="print" onload="this.media='all'">
  <script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script>
  <script type="application/ld+json">{json.dumps(bc_ld, ensure_ascii=False)}</script>
  <script async src="https://www.googletagmanager.com/gtag/js?id={GA4_ID}"></script>
  <script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{GA4_ID}');</script>
  <style>{BASE_CSS}</style>
</head><body>
{header_html()}
<main>
  <div class="bc"><a href="{SITE_URL}/">GUILD IMOB</a> › <a href="{SITE_URL}/preco-metro-quadrado-bauru.html">Bairros e Condomínios</a> › {html.escape(nome)}</div>
  <section class="card">
    <h1>Casas e Imóveis à Venda em {html.escape(nome)} — {html.escape(cid_short)}/SP</h1>
    <p style="font-size:.88rem;color:#cbd5e1;">Raio-X atualizado do mercado imobiliário em <strong>{html.escape(nome)}</strong> com base em <strong>{amostras} amostras reais</strong> monitoradas pela GUILD IMOB na região de Bauru e Piratininga.</p>
    {f'<div class="kpi-row">{"".join(f"<div class=kpi><small>{k}</small><strong>{v}</strong></div>" for k,v in kpis)}</div>' if kpis else ''}
    {lazer_html}
    <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:12px;">
      <a class="btn btn-g" href="{SITE_URL}/quanto-vale-meu-imovel-bauru.html">💰 Avaliar Meu Imóvel em {html.escape(nome)}</a>
      <a class="btn btn-e" href="{SITE_URL}/construir-ou-comprar-bauru.html">🏗️ Simular Construção vs. Pronta</a>
    </div>
  </section>
  {cards_html}
  <section class="card faq">
    <h2>📌 Perguntas Frequentes sobre {html.escape(nome)}</h2>
    <h3>Quanto custa o metro quadrado em {html.escape(nome)}?</h3>
    <p>Pelo monitoramento regional da GUILD IMOB ({amostras} amostras ativas), {f"casas prontas têm mediana de {brl(casa_m2)}/m²" if casa_m2 > 0 else "os valores variam conforme padrão e localização"}{f" e terrenos em torno de {brl(terr_m2)}/m²" if terr_m2 > 0 else ""}.</p>
    <h3>Como anunciar ou permutar um imóvel em {html.escape(nome)}?</h3>
    <p>Você pode cadastrar seu imóvel gratuitamente na GUILD IMOB para receber avaliação presencial, vídeo profissional e cruzamento de permuta em Bauru e Piratininga.</p>
  </section>
  <section class="card">
    <h2>🗺️ Outros Bairros e Condomínios em Bauru e Piratininga</h2>
    <div class="pills">{nb_html}</div>
  </section>
</main>
{footer_links_html()}
</body></html>"""

def main():
    req = urllib.request.Request(f"{API_URL}?action=getImoveis", headers={"User-Agent": "GUILD-IMOB-SEO-V3"})
    with urllib.request.urlopen(req, timeout=45) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    imoveis = data.get("imoveis") or data.get("data") or []
    mkt = data.get("mercadoRegional") or {}
    bairros_map = mkt.get("bairros") or {}

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    urls = [(f"{SITE_URL}/", "1.0", "daily")]
    for fn, pr, freq in STATIC_TOOLS:
        urls.append((f"{SITE_URL}/{fn}", pr, freq))

    # Indexa imóveis por bairro
    by_bairro = {}
    os.makedirs("imovel", exist_ok=True)
    os.makedirs("bairros", exist_ok=True)

    prop_count = 0
    for it in imoveis:
        if not isinstance(it, dict): continue
        status = norm_str(it.get("status") or "disponivel")
        if any(w in status for w in ("vendido", "inativo", "removido", "pendente")): continue
        cod = slugify(it.get("codigo") or it.get("id") or f"imv{prop_count+1}")
        tipo_s = slugify(it.get("tipo") or "imovel")
        b_raw = str(it.get("bairro") or "bauru").split("—")[0].strip()
        b_slug = slugify(b_raw) + "-" + slugify(str(it.get("cidade") or "bauru").split("-")[0])
        slug = f"{cod}-{tipo_s}-{slugify(b_raw)}"[:85]

        p_dir = os.path.join("imovel", slug)
        os.makedirs(p_dir, exist_ok=True)
        with open(os.path.join(p_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(render_property_page(it, slug, b_slug))
        urls.append((f"{SITE_URL}/imovel/{slug}/", "0.85", "weekly"))
        by_bairro.setdefault(norm_str(b_raw), []).append((it, slug))
        prop_count += 1

    # Gera páginas estáticas de TODOS os Bairros e Condomínios com amostras reais
    valid_bairros = []
    for k, b in bairros_map.items():
        if not isinstance(b, dict): continue
        if int(b.get("amostras") or 0) <= 0: continue
        nome = title_pt(b.get("nome") or k)
        cid = str(b.get("cidade") or "Bauru").split("-")[0].strip() or "Bauru"
        b_slug = slugify(nome) + "-" + slugify(cid)
        valid_bairros.append((nome, b_slug, b))

    valid_bairros.sort(key=lambda x: int(x[2].get("amostras") or 0), reverse=True)
    top_links = [(n, s) for n, s, _ in valid_bairros[:12]]

    for idx_b, (nome, b_slug, b_obj) in enumerate(valid_bairros):
        props_here = by_bairro.get(norm_str(nome), [])
        neighbors = [(n, s) for n, s in top_links if s != b_slug][:10]
        with open(os.path.join("bairros", f"{b_slug}.html"), "w", encoding="utf-8") as f:
            f.write(render_bairro_page(b_obj, b_slug, props_here, neighbors))
        urls.append((f"{SITE_URL}/bairros/{b_slug}.html", "0.88", "weekly"))

    # Gera sitemap.xml completo
    xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    seen = set()
    for loc, pr, freq in urls:
        if loc in seen: continue
        seen.add(loc)
        xml.append(f"  <url><loc>{html.escape(loc)}</loc><lastmod>{today}</lastmod><changefreq>{freq}</changefreq><priority>{pr}</priority></url>")
    xml.append("</urlset>")
    with open("sitemap.xml", "w", encoding="utf-8") as f:
        f.write("\n".join(xml) + "\n")

    print(f"SUCCESS V3: {prop_count} imóveis + {len(valid_bairros)} páginas de bairros/condomínios + sitemap.xml ({len(seen)} URLs) gerados!")

if __name__ == "__main__":
    main()
