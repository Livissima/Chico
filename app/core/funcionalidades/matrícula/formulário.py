import streamlit as st

from app.core.funcionalidades.matrícula.composicao import montar_aplicacao

st.set_page_config(page_title='Nova Matrícula', layout='wide')

# O formulário é um iframe com altura da janela e rolagem própria (cabeçalho fixo dentro dele),
# então a página do Streamlit não precisa rolar. Se sobrar espaço embaixo ou aparecer uma barra
# de rolagem na página, ajuste só --folga-formulario (espaço reservado: paddings + gap do Streamlit).
st.html(
    """
    <style>
        :root { --folga-formulario: 2.5rem; }
        /* O cabeçalho do Streamlit tem 60px e é transparente, mas fica POR CIMA do iframe: ele
           interceptava o clique na parte de cima dos botões da barra. `height: 0` não o remove
           (o Streamlit ignora), então ele é escondido de vez. Isso também some com o menu (⋮). */
        header[data-testid="stHeader"] {
            display: none;
        }
        .block-container,
        [data-testid="stMainBlockContainer"] {
            padding-top: 0.5rem;
            padding-bottom: 0.5rem;
        }
        .st-key-form_wrap iframe {
            height: max(480px, calc(100dvh - var(--folga-formulario))) !important;
            width: 100%;
        }
    </style>
    """
)

servico, formulario = montar_aplicacao()

estado = st.session_state.setdefault(
    'estado_matricula', {'envio': None, 'erros': {}, 'resultado': None, 'abrir_dialogo': False}
)


@st.dialog('Ficha de matrícula', width='large')
def mostrar_resultado(resultado) -> None:
    """Resultado do envio. Fica num modal para não ocupar espaço fora do formulário."""
    if not resultado.valido:
        st.error('Corrija os campos destacados no formulário:\n\n' + '\n'.join(f'- {m}' for m in resultado.mensagens))
        return

    st.success('Ficha gerada com sucesso! Baixe o PDF e o JSON!! ')
    coluna_pdf, coluna_json = st.columns(2)
    coluna_pdf.download_button(
        label='📥 Baixar Ficha (PDF)',
        data=resultado.pdf,
        file_name=f'{resultado.nome_base}.pdf',
        mime='application/pdf',
        on_click='ignore',
    )
    coluna_json.download_button(
        label='📥 Baixar Dados (JSON)',
        data=resultado.json,
        file_name=f'{resultado.nome_base}.json',
        mime='application/json',
        on_click='ignore',
    )


with st.container(key='form_wrap'):
    dados = formulario.coletar(erros=estado['erros'], envio=estado['envio'])

if dados and dados.get('_envio') != estado['envio']:
    with st.spinner('Gerando a ficha...'):
        resultado = servico.gerar(dados)
    estado.update(
        envio=dados.get('_envio'),
        erros=resultado.erros_por_campo,
        resultado=resultado,
        abrir_dialogo=True,
    )
    st.rerun()

# `pop` garante que o modal abra uma única vez por envio (fechá-lo não o reabre nos reruns seguintes)
if estado.pop('abrir_dialogo', False) and estado['resultado'] is not None:
    mostrar_resultado(estado['resultado'])