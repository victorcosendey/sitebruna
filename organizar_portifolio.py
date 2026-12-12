import json
import re
from pathlib import Path
from PIL import Image

try:
    import pymupdf as fitz
except ImportError:
    import fitz  # type: ignore

PASTA_TRABALHOS = Path("assets/trabalhos")
PASTA_PDFS = Path("assets/pdfs")
ARQUIVO_DATA_JS = Path("data.js")

CATEGORIAS = {
    "diagramacao": "Diagramação",
    "go-midia": "Go Mídia",
    "social-media": "Social Media",
}

EXTENSOES_IMG = {".webp", ".png", ".jpg", ".jpeg"}

# Agrupa PDFs semelhantes/coleções em uma única pilha clicável
GRUPOS_PDFS = {
    "colecao-saude-idoso": {
        "titulo": "Coleção Cartilhas — Saúde do Idoso",
        "keywords": [
            "aguas-saborizadas",
            "incontinencia",
            "organizacao-m",
            "medicamentos",
            "sono-do-idoso",
        ],
    },
    "colecao-cba-mineracao": {
        "titulo": "Manuais de Bolso — CBA Mineração",
        "keywords": [
            "cba-mineracao",
            "mineracao-mirai",
            "mineracao-pocos",
            "seguranca-na-parada",
        ],
    },
    "colecao-fichas-clinicas": {
        "titulo": "Fichas & Diários de Acompanhamento",
        "keywords": [
            "glicemia",
            "diario-da-bexiga",
            "mrpa",
        ],
    },
    "colecao-prevencao-lideranca": {
        "titulo": "Cartilhas — Prevenção & Liderança",
        "keywords": [
            "vicios-alcool",
            "lideranca-cartilha",
        ],
    },
}

# Agrupa peças soltas de um mesmo evento/cliente em 1 única pilha
GRUPOS_EVENTOS = {
    "interfreight": "Interfreight — 30 Anos",
    "ventos-da-alegria": "Ventos da Alegria",
    "cba": "CBA Mineração",
    "auren": "Auren Energia",
    "nava": "Revista NAVA — UFJF",
    "editora-ufjf": "Editora UFJF",
}


def normalizar(texto: str) -> str:
    return re.sub(r"[\s_]+", "-", texto.strip().lower())


def classificar_grupo_pdf(stem: str) -> str | None:
    norm = normalizar(stem)
    for chave, cfg in GRUPOS_PDFS.items():
        if any(kw in norm for kw in cfg["keywords"]):
            return chave
    return None


def extrair_chave_imagem(stem: str) -> tuple[str, str | None]:
    norm = normalizar(stem)
    for palavra_chave, titulo_evento in GRUPOS_EVENTOS.items():
        if palavra_chave in norm:
            return f"evento-{palavra_chave}", titulo_evento
    tokens = [t for t in norm.split("-") if t]
    if len(tokens) >= 2:
        return "-".join(tokens[:2]), None
    return norm, None


def formatar_titulo(slug: str) -> str:
    limpo = re.sub(r"^(eventos?|go-midia|social-media|diagramacao|cartilha)-", "", slug, flags=re.I)
    palavras = re.split(r"[-_]+", limpo)
    ignorar = {"de", "da", "do", "das", "dos", "e", "em", "para", "com", "no", "na"}
    formatadas = []
    for i, p in enumerate(palavras):
        if not p:
            continue
        if p.upper() in {"UFJF", "OOH", "CBA", "TCC", "MRPA", "NAVA", "GO"}:
            formatadas.append(p.upper())
        elif i > 0 and p.lower() in ignorar:
            formatadas.append(p.lower())
        else:
            formatadas.append(p.capitalize())
    return " ".join(formatadas) or "Projeto"


def detectar_orientacao(largura: int, altura: int) -> str:
    prop = largura / max(1, altura)
    if prop >= 1.24:
        return "paisagem"
    if prop <= 0.86:
        return "retrato"
    return "quadrado"


def processar_pdfs() -> list[dict]:
    itens_pdf = []
    if not PASTA_PDFS.exists():
        return itens_pdf

    pasta_capas = PASTA_TRABALHOS / "diagramacao"
    pasta_capas.mkdir(parents=True, exist_ok=True)

    grupos_acumulados: dict[str, list[dict]] = {k: [] for k in GRUPOS_PDFS}
    pdfs_individuais: list[dict] = []

    for pdf_path in sorted(PASTA_PDFS.glob("*.pdf")):
        doc = fitz.open(pdf_path)
        total_paginas = len(doc)
        capa_dest = pasta_capas / f"{pdf_path.stem}-capa.webp"

        orientacao = "retrato"
        if total_paginas > 0:
            pix = doc[0].get_pixmap(dpi=150, alpha=False)
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            img.save(capa_dest, "WEBP", quality=88)
            orientacao = detectar_orientacao(pix.width, pix.height)
        doc.close()

        meta = {
            "titulo": formatar_titulo(pdf_path.stem),
            "pdfSrc": pdf_path.as_posix(),
            "capa": capa_dest.as_posix(),
            "paginas": total_paginas,
            "orientacao": orientacao,
        }

        chave_grupo = classificar_grupo_pdf(pdf_path.stem)
        if chave_grupo:
            grupos_acumulados[chave_grupo].append(meta)
        else:
            pdfs_individuais.append(meta)

    for chave, volumes in grupos_acumulados.items():
        if not volumes:
            continue
        cfg = GRUPOS_PDFS[chave]
        itens_pdf.append(
            {
                "titulo": cfg["titulo"],
                "categoria": "Diagramação",
                "tipo": "pdf_colecao",
                "src": volumes[0]["capa"],
                "pdfSrc": volumes[0]["pdfSrc"],
                "paginas": volumes[0]["paginas"],
                "orientacao": volumes[0]["orientacao"],
                "totalPecas": len(volumes),
                "volumes": [
                    {
                        "titulo": v["titulo"],
                        "pdfSrc": v["pdfSrc"],
                        "paginas": v["paginas"],
                    }
                    for v in volumes
                ],
            }
        )

    for it in pdfs_individuais:
        itens_pdf.append(
            {
                "titulo": it["titulo"],
                "categoria": "Diagramação",
                "tipo": "pdf",
                "src": it["capa"],
                "pdfSrc": it["pdfSrc"],
                "paginas": it["paginas"],
                "orientacao": it["orientacao"],
                "totalPecas": 1,
                "volumes": [
                    {
                        "titulo": it["titulo"],
                        "pdfSrc": it["pdfSrc"],
                        "paginas": it["paginas"],
                    }
                ],
            }
        )

    return itens_pdf


def organizar():
    resultado = {slug: [] for slug in CATEGORIAS}
    resultado["diagramacao"].extend(processar_pdfs())

    for slug, nome_cat in CATEGORIAS.items():
        pasta_cat = PASTA_TRABALHOS / slug
        if not pasta_cat.exists():
            continue

        arquivos = sorted(
            [
                p
                for p in pasta_cat.iterdir()
                if p.is_file()
                and p.suffix.lower() in EXTENSOES_IMG
                and not p.name.endswith("-capa.webp")
            ]
        )

        grupos: dict[str, dict] = {}
        for img_path in arquivos:
            chave, titulo_custom = extrair_chave_imagem(img_path.stem)
            if chave not in grupos:
                grupos[chave] = {
                    "titulo": titulo_custom or formatar_titulo(chave),
                    "arquivos": [],
                }
            grupos[chave]["arquivos"].append(img_path)

        for chave, info in grupos.items():
            lista_arqs = sorted(info["arquivos"], key=lambda p: p.name)
            capa = lista_arqs[0]

            with Image.open(capa) as im:
                orientacao = detectar_orientacao(im.width, im.height)

            galeria = [
                {
                    "src": arq.as_posix(),
                    "titulo": f"{info['titulo']} — Peça {i} de {len(lista_arqs)}"
                    if len(lista_arqs) > 1
                    else info["titulo"],
                }
                for i, arq in enumerate(lista_arqs, start=1)
            ]

            resultado[slug].append(
                {
                    "titulo": info["titulo"],
                    "categoria": nome_cat,
                    "tipo": "imagem",
                    "src": capa.as_posix(),
                    "orientacao": orientacao,
                    "totalPecas": len(lista_arqs),
                    "galeria": galeria,
                }
            )

    ARQUIVO_DATA_JS.write_text(
        "// Arquivo gerado automaticamente por organizar_portifolio.py\n"
        f"window.PORTFOLIO_DATA = {json.dumps({'categorias': resultado}, indent=2, ensure_ascii=False)};\n",
        encoding="utf-8",
    )
    print("Catálogo atualizado com sucesso em 'data.js':")
    for slug, itens in resultado.items():
        print(f"  - {CATEGORIAS[slug]}: {len(itens)} bloco(s) agrupado(s)")


if __name__ == "__main__":
    organizar()