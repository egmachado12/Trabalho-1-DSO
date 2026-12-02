from dao.dao import DAO
from model.pessoa import Pessoa


class PessoaDAO(DAO):
    def __init__(self):
        super().__init__("pessoas.pkl")

    # Guarda pacientes e profissionais juntos: os dois sao Pessoa
    def add(self, pessoa: Pessoa):
        if isinstance(pessoa, Pessoa) and isinstance(pessoa.cpf, str):
            super().add(pessoa.cpf, pessoa)

    def get(self, cpf: str):
        if isinstance(cpf, str):
            return super().get(cpf)

    def remove(self, cpf: str):
        if isinstance(cpf, str):
            super().remove(cpf)
