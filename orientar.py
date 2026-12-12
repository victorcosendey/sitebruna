from pathlib import Path

IGNORAR = {
    ".git",
    "__pycache__",
    ".vscode",
    ".idea",
    ".DS_Store",
    "Thumbs.db",
    "node_modules",
    "mapear.py",
    "estrutura_projeto.txt",
}


def mapear_projeto(raiz: Path = Path(".")):
    arvore = [f"{raiz.resolve().name}/"]
    caminhos = []

    def percorrer(diretorio: Path, prefixo: str = ""):
        itens = [
            item for item in diretorio.iterdir() if item.name not in IGNORAR
        ]
        # Pastas primeiro, depois arquivos, em ordem alfabética
        itens.sort(key=lambda x: (not x.is_dir(), x.name.lower()))

        total = len(itens)
        for idx, item in enumerate(itens):
            ultimo = idx == total - 1
            conector = "└── " if ultimo else "├── "
            rel_path = item.relative_to(raiz).as_posix()

            if item.is_dir():
                arvore.append(f"{prefixo}{conector}{item.name}/")
                caminhos.append(f"[PASTA] {rel_path}/")
                extensao = "    " if ultimo else "│   "
                percorrer(item, prefixo + extensao)
            else:
                arvore.append(f"{prefixo}{conector}{item.name}")
                caminhos.append(rel_path)

    percorrer(raiz)

    saida = (
        ["=== ESTRUTURA DO PROJETO ==="]
        + arvore
        + ["\n=== CAMINHOS RELATIVOS (HTML/CSS) ==="]
        + caminhos
    )
    texto_final = "\n".join(saida)

    print(texto_final)
    Path("estrutura_projeto.txt").write_text(texto_final, encoding="utf-8")
    print("\nSalvo também em 'estrutura_projeto.txt' na raiz da pasta.")


if __name__ == "__main__":
    mapear_projeto()