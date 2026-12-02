from dao.dao import DAO
from model.pagamento import Pagamento


class PagamentoDAO(DAO):
    def __init__(self):
        super().__init__("pagamentos.pkl")

    # A forma de pagamento e gravada junto com o pagamento (composicao)
    def add(self, pagamento: Pagamento):
        if isinstance(pagamento, Pagamento) and isinstance(pagamento.codigo, int):
            super().add(pagamento.codigo, pagamento)

    def get(self, codigo: int):
        if isinstance(codigo, int):
            return super().get(codigo)

    def remove(self, codigo: int):
        if isinstance(codigo, int):
            super().remove(codigo)
