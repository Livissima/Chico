from __future__ import annotations

from app.core.funcionalidades.matrícula.dominio.campos import Campo, Linha, Bloco
from app.core.funcionalidades.matrícula.dominio.elementos.regrinhas import obrigatório, número
from app.core.funcionalidades.matrícula.dominio.tipos import TipoDado

logradouro = Campo(
    chave="logradouro",
    rotulo="Logradouro (Rua, Avenida etc)",
    regras=obrigatório,
    case='proper'
)
quadra = Campo(
    chave="quadra",
    rotulo="Quadra"
)
lote = Campo(
    chave="lote",
    rotulo="Lote"
)
número_casa = Campo(
    chave="numero",
    rotulo="Número"
)
cep = Campo(
    chave="cep",
    rotulo="CEP",
    tipo_dado=TipoDado.CEP,
    regras=obrigatório
)
complemento = Campo(
    chave="complemento",
    rotulo="Complemento (Casa, Apart, Chac)"
)
bairro = Campo(
    chave="bairro",
    rotulo="Bairro",
    regras=obrigatório,
    case='proper'
)
município = Campo(
    chave="municipio",
    rotulo="Município",
    regras=obrigatório,
    case='proper'
)
telefone_um = Campo(
    chave="celular_mae",
    rotulo="Telefone 1",
    tipo_dado=TipoDado.TELEFONE,
    regras=obrigatório
)
telefone_dois = Campo(
    chave="celular_pai",
    rotulo="Telefone 2",
    tipo_dado=TipoDado.TELEFONE
)
telefone_três = Campo(
    chave="fone_contato",
    rotulo="Telefone 3",
    tipo_dado=TipoDado.TELEFONE
)
cel_fixo = Campo(
    chave="telefone_fixo",
    rotulo="Telefone Fixo",
    tipo_dado=TipoDado.TELEFONE
)
email = Campo(
    chave="email_contato",
    rotulo="Email p/ contato"
)
uc_equatorial = Campo(
    chave="uc_equatorial",
    rotulo="UC (Equatorial)"
)
cad_único = Campo(
    chave="cadunico",
    rotulo="CadÚnico"
)
irmãos = Campo(
    chave="irmaos_ue",
    rotulo="Irmão(s) Nesta Escola"
)


linha_endereço_1 = Linha(proporcoes=(3, 1, 1, 1, 2), campos=(logradouro, quadra, lote, número_casa, cep,))
linha_endereço_2 = Linha(proporcoes=(2, 2, 2), campos=(complemento, bairro, município,))
linha_endereço_3 = Linha(proporcoes=(1, 1, 1, 1), campos=(telefone_um, telefone_dois, telefone_três, cel_fixo,))
linha_endereço_4 = Linha(proporcoes=(2, 2, 1), campos=(email, uc_equatorial, cad_único,))
linha_endereço_5 = Linha(proporcoes=(1,), campos=(irmãos,))

_linhas_end = (linha_endereço_1, linha_endereço_2,  )
_linhas_ctt_etc = (linha_endereço_3, linha_endereço_4, linha_endereço_5, )


linhas_endereço = (
    Bloco('Endereço', _linhas_end),
    Bloco('Contato e etc', _linhas_ctt_etc),
)


