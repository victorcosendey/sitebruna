import json
import re
from pathlib import Path
from PIL import Image

try:
    import pymupdf
except ImportError:
    import fitz as pymupdf


def encontrar_raiz_projeto() -> Path:
    atual = Path(__file__).resolve().parent
    for pasta in [atual, *atual.parents]:
        if (pasta / "index.html").exists():
            return pasta
    return Path.cwd()


RAIZ = encontrar_raiz_projeto()
PASTA_PDFS = RAIZ / "assets/pdfs"
PASTA_SAIDA_IMGS = RAIZ / "assets/trabalhos/nava-showcase"
ARQUIVO_SAIDA_JS = RAIZ / "nava-showcase.js"

# Palavras-chave para localizar PDFs da Revista NAVA na pasta
FILTRO_NAVA = ("nava", "revista")


def pontuar_pagina(page: pymupdf.Page, idx: int, total_paginas: int) -> tuple[int, str]:
    """Classifica e pontua a página quanto ao apelo visual de diagramação."""
    if idx == 0:
        return 100, "Capa"

    texto = page.get_text("text") or ""
    texto_lower = texto.lower()
    qtd_imagens = len(page.get_images(full=True))
    qtd_desenhos = len(page.get_drawings())
    palavras = len(texto.split())

    # Detecta Sumário / Expediente
    if "sumário" in texto_lower or "indice" in texto_lower or "índice" in texto_lower:
        return 92, "Sumário Editorial"

    # Aberturas de artigo / seção (poucas palavras + elementos gráficos ou imagem)
    if 15 <= palavras <= 140 and (qtd_imagens >= 1 or qtd_desenhos >= 12):
        return 88, "Abertura de Seção"

    # Páginas ricas em fotografia, colagem ou infográficos
    if qtd_imagens >= 2 and 40 <= palavras <= 380:
        return 84, "Diagramação Ilustrada"

    if qtd_imagens == 1 and 60 <= palavras <= 350:
        return 76, "Página com Imagem"

    # Páginas com forte composição vetorial / tabelas / boxes
    if qtd_desenhos >= 25 and 60 <= palavras <= 340:
        return 70, "Composição Gráfica"

    # Evita páginas puramente corridas de texto ou contracapas vazias
    return 10, "Texto Corrido"


def formatar_titulo_revista(stem: str) -> str:
    limpo = re.sub(r"[-_]+", " ", stem).strip()
    return limpo.title()


def extrair_paginas_nava(max_paginas_por_pdf: int = 12):
    PASTA_SAIDA_IMGS.mkdir(parents=True, exist_ok=True)

    # Limpa recortes antigos
    for antigo in PASTA_SAIDA_IMGS.glob("*.webp"):
        antigo.unlink()

    if not PASTA_PDFS.exists():
        print(f"Pasta '{PASTA_PDFS}' não encontrada.")
        return

    pdfs_encontrados = sorted(
        [
            p
            for p in PASTA_PDFS.glob("*.pdf")
            if any(k in p.stem.lower() for k in FILTRO_NAVA)
        ]
    )

    # Fallback: se não houver nenhum com "nava" no nome, pega todos os PDFs da pasta
    if not pdfs_encontrados:
        pdfs_encontrados = sorted(PASTA_PDFS.glob("*.pdf"))

    edicoes = []

    for pdf_path in pdfs_encontrados:
        doc = pymupdf.open(pdf_path)
        total_pags = len(doc)
        titulo_edicao = formatar_titulo_revista(pdf_path.stem)
        slug_edicao = re.sub(r"[^a-z0-9]+", "-", pdf_path.stem.lower()).strip("-")

        candidatas = []
        for idx in range(total_pags):
            page = doc[idx]
            score, categoria_pag = pontuar_pagina(page, idx, total_pags)
            candidatas.append((score, idx, categoria_pag))

        # Garante a capa (idx 0) + as melhores páginas ordenadas por pontuação,
        # depois reordena pela sequência natural de leitura da revista
        capa = [c for c in candidatas if c[1] == 0]
        restantes = sorted(
            [c for c in candidatas if c[1] > 0 and c[0] >= 65],
            key=lambda x: (-x[0], x[1]),
        )
        selecionadas = capa + restantes[: max_paginas_por_pdf - 1]
        selecionadas.sort(key=lambda x: x[1])

        pdf_relativo = pdf_path.relative_to(RAIZ).as_posix()
        paginas_exportadas = []

        for _, idx, categoria_pag in selecionadas:
            page = doc[idx]
            pix = page.get_pixmap(matrix=pymupdf.Matrix(1.6, 1.6), alpha=False)
            nome_img = f"{slug_edicao}-p{idx + 1:03d}.webp"
            caminho_img = PASTA_SAIDA_IMGS / nome_img

            img_pil = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
            img_pil.save(caminho_img, "WEBP", quality=86)

            img_relativa = caminho_img.relative_to(RAIZ).as_posix()
            paginas_exportadas.append(
                {
                    "pagina": idx + 1,
                    "rotulo": f"Pág. {idx + 1:02d} • {categoria_pag}",
                    "img": img_relativa,
                    "pdfUrl": f"{pdf_relativo}#page={idx + 1}",
                }
            )

        if paginas_exportadas:
            edicoes.append(
                {
                    "id": slug_edicao,
                    "titulo": titulo_edicao,
                    "totalPaginas": total_pags,
                    "capa": paginas_exportadas[0]["img"],
                    "pdfCompleto": pdf_relativo,
                    "paginas": paginas_exportadas,
                }
            )
            print(f"Extraídas {len(paginas_exportadas)} páginas de '{pdf_path.name}' ({total_pags} págs. totais)")

    conteudo_js = (
        "// Gerado automaticamente por extrair_nava.py\n"
        f"window.NAVA_SHOWCASE = {json.dumps(edicoes, indent=2, ensure_ascii=False)};\n"
    )
    ARQUIVO_SAIDA_JS.write_text(conteudo_js, encoding="utf-8")
    print(f"\nManifesto salvo em '{ARQUIVO_SAIDA_JS}' com {len(edicoes)} edição(ões).")


if __name__ == "__main__":
    extrair_paginas_nava(max_paginas_por_pdf=12)