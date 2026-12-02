from dao.dao import DAO
from model.tipo_atendimento import TipoAtendimento


class TipoAtendimentoDAO(DAO):
    def __init__(self):
        super().__init__("tipos_atendimento.pkl")

    # A chave e o nome em minusculas: "Consulta" e "CONSULTA" sao o mesmo tipo
    def add(self, tipo: TipoAtendimento):
        if isinstance(tipo, TipoAtendimento) and isinstance(tipo.nome, str):
            super().add(tipo.nome.lower(), tipo)

    def get(self, nome: str):
        if isinstance(nome, str):
            return super().get(nome.lower())

    def remove(self, nome: str):
        if isinstance(nome, str):
            super().remove(nome.lower())
