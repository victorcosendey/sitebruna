import json
import re
from collections import deque
from pathlib import Path
from PIL import Image, ImageFilter

PASTA_ENTRADA = Path("assets/props brutos")
PASTA_SAIDA = Path("assets/props")
CAMINHO_MOLDURA = Path("assets/moldura-biscuit.png")
ARQUIVO_PROPS_JS = Path("props.js")
ARQUIVO_GITIGNORE = Path(".gitignore")

PADDING = 10
EXTENSOES_VALIDAS = {".png", ".webp", ".jpg", ".jpeg"}


def normalizar_slug(texto: str) -> str:
    return re.sub(r"[\s_]+", "-", texto.strip().lower()).strip("-") or "prop"


def garantir_gitignore():
    regra = "assets/props brutos/"
    if ARQUIVO_GITIGNORE.exists():
        conteudo = ARQUIVO_GITIGNORE.read_text(encoding="utf-8")
        if regra not in conteudo.splitlines():
            ARQUIVO_GITIGNORE.write_text(conteudo.rstrip() + f"\n{regra}\n", encoding="utf-8")
    else:
        ARQUIVO_GITIGNORE.write_text(f"{regra}\n", encoding="utf-8")


def remover_fundo_por_sementes(img: Image.Image, sementes: list[tuple[int, int]]) -> Image.Image:
    """Remove regiões de fundo branco/neutro conectadas às sementes informadas,
    preservando detalhes brancos internos das peças (telas, estrelas, flores)."""
    rgba = img.convert("RGBA")
    rgb = rgba.convert("RGB")
    w, h = rgb.size
    raw_rgb = rgb.tobytes()
    raw_alpha = bytearray(rgba.getchannel("A").tobytes())

    visitado = bytearray(w * h)
    fila = deque()

    def eh_fundo_neutro(r: int, g: int, b: int) -> bool:
        max_c = max(r, g, b)
        min_c = min(r, g, b)
        return min_c >= 200 and (max_c - min_c) <= 20

    for sx, sy in sementes:
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            p = idx * 3
            if not visitado[idx] and (raw_alpha[idx] < 20 or eh_fundo_neutro(raw_rgb[p], raw_rgb[p + 1], raw_rgb[p + 2])):
                visitado[idx] = 1
                fila.append((sx, sy))

    while fila:
        cx, cy = fila.popleft()
        cp = (cy * w + cx) * 3
        cr, cg, cb = raw_rgb[cp], raw_rgb[cp + 1], raw_rgb[cp + 2]

        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                nidx = ny * w + nx
                if not visitado[nidx]:
                    np = nidx * 3
                    nr, ng, nb = raw_rgb[np], raw_rgb[np + 1], raw_rgb[np + 2]
                    if raw_alpha[nidx] < 20 or (
                        eh_fundo_neutro(nr, ng, nb)
                        and abs(nr - cr) <= 16
                        and abs(ng - cg) <= 16
                        and abs(nb - cb) <= 16
                    ):
                        visitado[nidx] = 1
                        fila.append((nx, ny))

    for i, v in enumerate(visitado):
        if v:
            raw_alpha[i] = 0

    alpha = Image.frombytes("L", (w, h), bytes(raw_alpha))
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    rgba.putalpha(alpha)
    return rgba


def preparar_folha(img: Image.Image) -> Image.Image:
    rgba = img.convert("RGBA")
    if rgba.getchannel("A").getextrema()[0] < 245:
        return rgba

    w, h = rgba.size
    bordas = [(x, 0) for x in range(w)] + [(x, h - 1) for x in range(w)]
    bordas += [(0, y) for y in range(h)] + [(w - 1, y) for y in range(h)]
    return remover_fundo_por_sementes(rgba, bordas)


def vazamento_moldura():
    """Garante que assets/moldura-biscuit.png tenha o fundo externo e o miolo vazados."""
    if not CAMINHO_MOLDURA.exists():
        return

    with Image.open(CAMINHO_MOLDURA) as im:
        rgba = im.convert("RGBA")
        w, h = rgba.size
        sementes = [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, h // 2)]
        moldura_limpa = remover_fundo_por_sementes(rgba, sementes)
        moldura_limpa.save(CAMINHO_MOLDURA, "PNG")
        print(f"Moldura vazada e salva em '{CAMINHO_MOLDURA.as_posix()}'.")


def detectar_pecas(img: Image.Image) -> list[tuple[int, int, int, int]]:
    w, h = img.size
    alpha = img.getchannel("A")

    dilatado = alpha.filter(ImageFilter.MaxFilter(9))
    escala = 4
    ws = max(1, w // escala)
    hs = max(1, h // escala)
    reduzida = dilatado.resize((ws, hs), Image.Resampling.BILINEAR)
    dados = list(reduzida.getdata())

    visitado = bytearray(ws * hs)
    caixas = []

    for y in range(hs):
        for x in range(ws):
            idx = y * ws + x
            if visitado[idx] or dados[idx] <= 25:
                continue

            fila = deque([(x, y)])
            visitado[idx] = 1
            min_x = max_x = x
            min_y = max_y = y

            while fila:
                cx, cy = fila.popleft()
                if cx < min_x:
                    min_x = cx
                if cx > max_x:
                    max_x = cx
                if cy < min_y:
                    min_y = cy
                if cy > max_y:
                    max_y = cy

                for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                    if 0 <= nx < ws and 0 <= ny < hs:
                        nidx = ny * ws + nx
                        if not visitado[nidx] and dados[nidx] > 25:
                            visitado[nidx] = 1
                            fila.append((nx, ny))

            if (max_x - min_x + 1) * (max_y - min_y + 1) < 30:
                continue

            x0 = max(0, min_x * escala - 8)
            y0 = max(0, min_y * escala - 8)
            x1 = min(w, (max_x + 1) * escala + 8)
            y1 = min(h, (max_y + 1) * escala + 8)

            exato = alpha.crop((x0, y0, x1, y1)).getbbox()
            if exato:
                fx0 = max(0, x0 + exato[0] - PADDING)
                fy0 = max(0, y0 + exato[1] - PADDING)
                fx1 = min(w, x0 + exato[2] + PADDING)
                fy1 = min(h, y0 + exato[3] + PADDING)
                caixas.append((fx0, fy0, fx1, fy1))

    faixa_altura = max(1, h // 4)
    caixas.sort(key=lambda b: (b[1] // faixa_altura, b[0]))
    return caixas


def classificar_peca(nome: str, largura: int, altura: int) -> str:
    n = nome.lower()
    if "ferramenta" in n:
        return "ferramentas"
    if "sumario" in n:
        return "sumario"
    if any(k in n for k in ("clipe", "clip")):
        return "clips"
    if any(k in n for k in ("fita", "tape", "washi")):
        return "tapes"
    if any(k in n for k in ("rasg", "divider", "faixa", "borda")):
        return "dividers"

    proporcao = largura / max(1, altura)
    if proporcao > 4.2:
        return "dividers"
    if proporcao < 0.52:
        return "clips"
    if proporcao > 1.65:
        return "tapes"
    return "charms"


def processar_props():
    garantir_gitignore()
    PASTA_SAIDA.mkdir(parents=True, exist_ok=True)
    vazamento_moldura()

    if PASTA_ENTRADA.exists():
        arquivos_brutos = sorted(
            [
                p
                for p in PASTA_ENTRADA.iterdir()
                if p.is_file() and p.suffix.lower() in EXTENSOES_VALIDAS and not p.name.startswith(".")
            ]
        )

        for arquivo in arquivos_brutos:
            slug_folha = normalizar_slug(arquivo.stem)

            for antigo in PASTA_SAIDA.glob(f"*{slug_folha}-*.png"):
                antigo.unlink()

            with Image.open(arquivo) as img_bruta:
                img = preparar_folha(img_bruta)
                caixas = detectar_pecas(img)
                print(f"Recortando '{arquivo.name}' -> {len(caixas)} peça(s) encontrada(s)")

                for i, box in enumerate(caixas, start=1):
                    recorte = img.crop(box)
                    tipo = classificar_peca(slug_folha, recorte.width, recorte.height)
                    nome_saida = f"{tipo}-{slug_folha}-{i:02d}.png"
                    recorte.save(PASTA_SAIDA / nome_saida, "PNG")

    manifesto = {
        "sumario": [],
        "ferramentas": [],
        "charms": [],
        "clips": [],
        "tapes": [],
        "dividers": [],
    }

    recortes_finais = sorted(
        [
            p
            for p in PASTA_SAIDA.iterdir()
            if p.is_file() and p.suffix.lower() in EXTENSOES_VALIDAS and not p.name.startswith(".")
        ]
    )

    for img_path in recortes_finais:
        with Image.open(img_path) as im:
            tipo = classificar_peca(img_path.stem, im.width, im.height)
            manifesto[tipo].append(img_path.as_posix())

    # Prioriza sempre estrelas-detalhes no início de charms
    manifesto["charms"].sort(key=lambda caminho: (0 if "estrelas-detalhes" in caminho else 1, caminho))

    conteudo_js = (
        "// Arquivo gerado automaticamente por recortar_props.py\n"
        f"window.PROPS_MANIFEST = {json.dumps(manifesto, indent=2, ensure_ascii=False)};\n"
    )
    ARQUIVO_PROPS_JS.write_text(conteudo_js, encoding="utf-8")

    print("\n" + "=" * 60)
    print("props.js atualizado com sucesso:")
    for categoria, lista in manifesto.items():
        print(f"  - {categoria}: {len(lista)} peça(s)")
    print("=" * 60)


if __name__ == "__main__":
    processar_props()