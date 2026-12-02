from dao.dao import DAO
from model.clinica import Clinica


class ClinicaDAO(DAO):
    def __init__(self):
        super().__init__("clinicas.pkl")

    # A chave e o nome em minusculas, como no TipoAtendimentoDAO
    def add(self, clinica: Clinica):
        if isinstance(clinica, Clinica) and isinstance(clinica.nome, str):
            super().add(clinica.nome.lower(), clinica)

    def get(self, nome: str):
        if isinstance(nome, str):
            return super().get(nome.lower())

    def remove(self, nome: str):
        if isinstance(nome, str):
            super().remove(nome.lower())
