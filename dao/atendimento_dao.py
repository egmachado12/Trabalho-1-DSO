from dao.dao import DAO
from model.atendimento import Atendimento


class AtendimentoDAO(DAO):
    def __init__(self):
        super().__init__("atendimentos.pkl")

    # Os procedimentos sao gravados junto com o atendimento (composicao)
    def add(self, atendimento: Atendimento):
        if isinstance(atendimento, Atendimento) and isinstance(atendimento.codigo, int):
            super().add(atendimento.codigo, atendimento)

    def get(self, codigo: int):
        if isinstance(codigo, int):
            return super().get(codigo)

    def remove(self, codigo: int):
        if isinstance(codigo, int):
            super().remove(codigo)
