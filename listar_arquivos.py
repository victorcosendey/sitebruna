import os
from pathlib import Path
from datetime import datetime

IGNORAR_PASTAS = {'.git', 'node_modules', '__pycache__', '.vscode', '.idea'}
IGNORAR_ARQUIVOS = {'.DS_Store', 'Thumbs.db', 'estrutura_arquivos.txt', 'listar_arquivos.py'}

def mapear_projeto():
    raiz = Path('.').resolve()
    saida = raiz / 'estrutura_arquivos.txt'

    linhas_arvore = []
    caminhos_relativos = []

    linhas_arvore.append(f"PROJETO: {raiz.name}")
    linhas_arvore.append(f"GERADO EM: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    linhas_arvore.append("=" * 60 + "\n")

    for dirpath, dirnames, filenames in os.walk(raiz):
        dirnames[:] = sorted([d for d in dirnames if d not in IGNORAR_PASTAS])
        filenames = sorted([f for f in filenames if f not in IGNORAR_ARQUIVOS])

        rel_dir = Path(dirpath).relative_to(raiz)
        nivel = 0 if str(rel_dir) == '.' else len(rel_dir.parts)
        indent = "  " * nivel
        nome_pasta = "." if str(rel_dir) == '.' else rel_dir.name

        linhas_arvore.append(f"{indent}[PASTA] {nome_pasta}/")

        for arquivo in filenames:
            caminho_completo = Path(dirpath) / arquivo
            rel_arquivo = caminho_completo.relative_to(raiz).as_posix()
            tamanho_kb = caminho_completo.stat().st_size / 1024

            linhas_arvore.append(f"{indent}  - {arquivo} ({tamanho_kb:.1f} KB)")
            caminhos_relativos.append(rel_arquivo)

    linhas_arvore.append("\n" + "=" * 60)
    linhas_arvore.append("CAMINHOS RELATIVOS PRONTOS PARA O CÓDIGO:")
    linhas_arvore.append("=" * 60 + "\n")
    linhas_arvore.extend(caminhos_relativos)

    saida.write_text("\n".join(linhas_arvore), encoding="utf-8")
    print(f"Pronto! Arquivo gerado em: {saida}")
    print(f"Total de arquivos encontrados: {len(caminhos_relativos)}")

if __name__ == "__main__":
    mapear_projeto()