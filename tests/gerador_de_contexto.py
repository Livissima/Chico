from pathlib import Path

FORMATOS = ('.py', '.css', '.js', '.j2', '.html', '.html.j2')
PASTAS_IGNORADAS = {'__pycache__', '.git', '.venv', 'venv', 'env', '.idea', '.vscode', 'node_modules'}


def eh_arquivo_valido(caminho: Path) -> bool:
    """Verifica se o arquivo possui uma das extensões desejadas."""
    nome = caminho.name.lower()
    return any(nome.endswith(ext) for ext in FORMATOS)


def deve_ignorar(caminho: Path) -> bool:
    """Verifica se alguma parte do caminho está na lista de pastas ignoradas."""
    return any(parte in PASTAS_IGNORADAS for parte in caminho.parts)


def gerar_arvore(diretorio_raiz: Path, prefixo: str = '') -> list[str]:
    """Constrói recursivamente a representação visual em árvore do package."""
    linhas = []
    itens = [
        item for item in diretorio_raiz.iterdir()
        if not deve_ignorar(item) and (item.is_dir() or eh_arquivo_valido(item))
    ]
    itens.sort(key=lambda x: (not x.is_dir(), x.name.lower()))

    total = len(itens)
    for indice, item in enumerate(itens):
        ultimo = (indice == total - 1)
        conector = '└── ' if ultimo else '├── '
        sufixo_dir = '/' if item.is_dir() else ''

        linhas.append(f"{prefixo}{conector}{item.name}{sufixo_dir}")

        if item.is_dir():
            extensao_prefixo = '    ' if ultimo else '│   '
            linhas.extend(gerar_arvore(item, prefixo + extensao_prefixo))

    return linhas


def coletar_arquivos(diretorio_raiz: Path) -> list[Path]:
    """Retorna todos os arquivos válidos ordenados pelo caminho relativo."""
    arquivos = [
        arquivo for arquivo in diretorio_raiz.rglob('*')
        if arquivo.is_file() and not deve_ignorar(arquivo) and eh_arquivo_valido(arquivo)
    ]
    return sorted(arquivos, key=lambda x: x.as_posix().lower())


def estimar_tokens(texto: str) -> tuple[int, str]:
    """
    Calcula a quantidade de tokens. Usa `tiktoken` se estiver instalado
    ou aplica a média empírica de ~3.5 caracteres por token para código.
    """
    try:
        import tiktoken
        codificador = tiktoken.get_encoding("cl100k_base")
        return len(codificador.encode(texto)), "exata via tiktoken"
    except ImportError:
        estimativa = int(len(texto) / 3.5)
        return estimativa, "estimada (~3.5 chars/token)"


def copiar_para_clipboard(texto: str) -> bool:
    """Copia o texto para a área de transferência sem depender obrigatoriamente de libs externas."""
    try:
        import pyperclip
        pyperclip.copy(texto)
        return True
    except ImportError:
        pass

    try:
        import tkinter as tk
        root = tk.Tk()
        root.withdraw()
        root.clipboard_clear()
        root.clipboard_append(texto)
        root.update()
        root.destroy()
        return True
    except Exception:
        return False


def gerar_contexto_llm(caminho_package: Path) -> tuple[str, int, int]:
    """
    Gera a string multilinhas completa e retorna:
    (texto_gerado, total_arquivos_detalhados, total_arquivos_vazios_omitidos)
    """
    nome_package = caminho_package.name
    caminho_absoluto = str(caminho_package.resolve())

    arvore = [f"{nome_package}/"] + gerar_arvore(caminho_package)
    bloco_cabecalho = [
        f"PACKAGE: {nome_package}",
        f"PATH: {caminho_absoluto}",
        "",
        "ESTRUTURA DO PACKAGE:",
        *arvore,
        "",
        "=" * 80,
        "CONTEÚDO DOS ARQUIVOS:",
        "=" * 80,
        ""
    ]

    bloco_arquivos = []
    arquivos = coletar_arquivos(caminho_package)
    arquivos_vazios = 0

    for arquivo in arquivos:
        try:
            conteudo = arquivo.read_text(encoding='utf-8')
        except UnicodeDecodeError:
            conteudo = arquivo.read_text(encoding='latin-1')

        # Pula arquivos totalmente vazios ou contendo apenas espaços/quebras de linha
        if not conteudo.strip():
            arquivos_vazios += 1
            continue

        if not conteudo.endswith('\n'):
            conteudo += '\n'

        caminho_relativo = f"/{nome_package}/{arquivo.relative_to(caminho_package).as_posix()}"
        bloco_arquivos.append(f'<file path="{caminho_relativo}">\n{conteudo}</file>\n')

    arquivos_detalhados = len(arquivos) - arquivos_vazios
    return "\n".join(bloco_cabecalho) + "\n".join(bloco_arquivos), arquivos_detalhados, arquivos_vazios


def main():
    entrada = input("Informe o Path do package Python: ").strip().strip('"').strip("'")
    caminho_package = Path(entrada)

    if not caminho_package.exists() or not caminho_package.is_dir():
        print(f"Erro: O caminho '{entrada}' não existe ou não é um diretório válido.")
        return

    resultado_string, total_detalhados, total_vazios = gerar_contexto_llm(caminho_package)

    # 1. Salva o arquivo .txt
    nome_saida = f"{caminho_package.name}_contexto_llm.txt"
    arquivo_saida = Path.cwd() / nome_saida
    arquivo_saida.write_text(resultado_string, encoding='utf-8')

    # 2. Calcula tokens
    qtd_tokens, metodo_tokens = estimar_tokens(resultado_string)

    # 3. Copia para a área de transferência
    # copiado = copiar_para_clipboard(resultado_string)

    # Resumo no terminal
    print("\n" + "-" * 50)
    print(f"Arquivo salvo em : {arquivo_saida.resolve()}")
    print(f"Arquivos lidos   : {total_detalhados} detalhados | {total_vazios} vazios omitidos")
    print(f"Total caracteres : {len(resultado_string):,}".replace(",", "."))
    print(f"Tokens ({metodo_tokens}): ~{qtd_tokens:,}".replace(",", "."))
    # print(f"Clipboard        : {'Copiado! Pronto para Ctrl+V' if copiado else 'Falha ao acessar área de transferência'}")
    print("-" * 50)

if __name__ == "__main__":
    main()
