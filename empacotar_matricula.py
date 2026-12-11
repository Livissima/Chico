from __future__ import annotations

import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

RAIZ_PROJETO = Path(__file__).resolve().parent
PASTA_SAIDA = RAIZ_PROJETO / "build_matricula"
PASTA_DIST = PASTA_SAIDA / "app_dist"
PASTA_PYTHON = PASTA_DIST / "python"
SITE_PACKAGES = PASTA_PYTHON / "Lib" / "site-packages"

VERSAO_PY = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
TAG_PY = f"{sys.version_info.major}{sys.version_info.minor}"
URL_EMBED = f"https://www.python.org/ftp/python/{VERSAO_PY}/python-{VERSAO_PY}-embed-amd64.zip"
ZIP_CACHE = PASTA_SAIDA / f"python-{VERSAO_PY}-embed-amd64.zip"


def baixar_python_embarcado() -> None:
    PASTA_SAIDA.mkdir(parents=True, exist_ok=True)
    if not ZIP_CACHE.is_file():
        print(f"Baixando Python {VERSAO_PY} embarcado (64-bit)...")
        urllib.request.urlretrieve(URL_EMBED, ZIP_CACHE)

    print("Extraindo Python embarcado...")
    PASTA_PYTHON.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(ZIP_CACHE, "r") as zf:
        zf.extractall(PASTA_PYTHON)

    # Configura o ._pth para habilitar site-packages e enxergar a pasta `app/` (..)
    arquivo_pth = PASTA_PYTHON / f"python{TAG_PY}._pth"
    arquivo_pth.write_text(
        f"python{TAG_PY}.zip\n.\n..\nLib\\site-packages\nimport site\n",
        encoding="utf-8",
    )


def instalar_dependencias() -> None:
    print("Instalando Streamlit e dependências no Python embarcado...")
    SITE_PACKAGES.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            sys.executable,
            "-m",
            "pip",
            "install",
            "--upgrade",
            "--no-warn-script-location",
            "--target",
            str(SITE_PACKAGES),
            "streamlit",
        ],
        check=True,
    )


def copiar_codigo_matricula() -> None:
    print("Copiando apenas o pacote matrícula...")
    origem_matricula = RAIZ_PROJETO / "app" / "core" / "funcionalidades" / "matrícula"
    destino_matricula = PASTA_DIST / "app" / "core" / "funcionalidades" / "matrícula"

    # Cria __init__.py vazios nos pacotes pais para manter os imports absolutos funcionando
    for sub in (
        PASTA_DIST / "app",
        PASTA_DIST / "app" / "core",
        PASTA_DIST / "app" / "core" / "funcionalidades",
    ):
        sub.mkdir(parents=True, exist_ok=True)
        (sub / "__init__.py").write_text("", encoding="utf-8")

    shutil.copytree(
        origem_matricula,
        destino_matricula,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.tmp", "pdf_playwright_worker.py"),
    )


def criar_lancador() -> None:
    """Cria um iniciador em Python puro (sem acentos no nome do arquivo) para evitar
    problemas de codificação em arquivos .bat no Windows."""
    codigo_iniciar = '''from __future__ import annotations

import os
import socket
import subprocess
import sys
import webbrowser
from pathlib import Path

PORTA = 8501
RAIZ = Path(__file__).resolve().parent
APP = RAIZ / "app" / "core" / "funcionalidades" / "matrícula" / "formulário.py"


def servidor_ativo(porta: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", porta)) == 0


def main() -> None:
    if servidor_ativo(PORTA):
        webbrowser.open(f"http://localhost:{PORTA}")
        return

    os.environ["STREAMLIT_BROWSER_GATHER_USAGE_STATS"] = "false"
    os.environ["STREAMLIT_GLOBAL_DEVELOPMENT_MODE"] = "false"

    print("============================================================")
    print(" Sistema de Matrícula - CEPI Chico Mendes")
    print(" O navegador abrirá automaticamente em alguns segundos.")
    print(" Mantenha esta janela aberta enquanto usar o sistema.")
    print("============================================================")

    subprocess.run(
        [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            str(APP),
            "--server.port",
            str(PORTA),
            "--browser.gatherUsageStats",
            "false",
            "--global.developmentMode",
            "false",
        ],
        cwd=str(RAIZ),
    )


if __name__ == "__main__":
    main()
'''
    (PASTA_DIST / "iniciar.py").write_text(codigo_iniciar, encoding="utf-8")


def criar_script_inno_setup() -> Path:
    iss = PASTA_SAIDA / "instalador_matricula.iss"
    conteudo = r'''; Script gerado automaticamente para o Inno Setup
[Setup]
AppName=Matrícula CEPI Chico Mendes
AppVersion=2027.1
AppPublisher=CEPI Chico Mendes
DefaultDirName={localappdata}\MatriculaChicoMendes
PrivilegesRequired=lowest
DisableProgramGroupPage=yes
OutputDir=.
OutputBaseFilename=Setup_Matricula_Chico_Mendes
Compression=lzma2/fast
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Tasks]
Name: "desktopicon"; Description: "Criar atalho na Área de Trabalho"; GroupDescription: "Atalhos adicionais:"

[Files]
Source: "app_dist\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\Matrícula Chico Mendes"; Filename: "{app}\python\python.exe"; Parameters: """{app}\iniciar.py"""; WorkingDir: "{app}"
Name: "{autodesktop}\Matrícula Chico Mendes"; Filename: "{app}\python\python.exe"; Parameters: """{app}\iniciar.py"""; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\python\python.exe"; Parameters: """{app}\iniciar.py"""; WorkingDir: "{app}"; Description: "Abrir o Sistema de Matrícula agora"; Flags: nowait postinstall skipifsilent
'''
    iss.write_text(conteudo, encoding="utf-8-sig")
    return iss


def compilar_se_inno_disponivel(iss: Path) -> None:
    candidatos = [
        Path(r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe"),
        Path(r"C:\Program Files\Inno Setup 6\ISCC.exe"),
    ]
    iscc = next((p for p in candidatos if p.is_file()), None)
    if iscc:
        print("Compilando o instalador com o Inno Setup...")
        subprocess.run([str(iscc), str(iss)], check=True)
        print(f"\nPronto! Instalador gerado em: {PASTA_SAIDA / 'Setup_Matricula_Chico_Mendes.exe'}")
    else:
        print(
            "\nPasta preparada com sucesso!\n"
            f"Agora abra o arquivo abaixo no Inno Setup Compiler e clique em Build -> Compile:\n  {iss}"
        )


def main() -> None:
    if PASTA_DIST.exists():
        print("Limpando build anterior...")
        shutil.rmtree(PASTA_DIST)

    baixar_python_embarcado()
    instalar_dependencias()
    copiar_codigo_matricula()
    criar_lancador()
    iss = criar_script_inno_setup()
    compilar_se_inno_disponivel(iss)


if __name__ == "__main__":
    main()
