import pickle
from abc import ABC, abstractmethod


class DAO(ABC):
    @abstractmethod
    def __init__(self, datasource: str):
        self.__datasource = datasource   # nome do arquivo
        self.__cache = {}                # dados em memória: {chave: objeto}
        try:
            self.__load()
        except FileNotFoundError:        # primeira execução: cria o arquivo
            self.__dump()

    def __dump(self):                    # memória -> arquivo
        with open(self.__datasource, "wb") as arquivo:
            pickle.dump(self.__cache, arquivo)

    def __load(self):                    # arquivo -> memória
        with open(self.__datasource, "rb") as arquivo:
            self.__cache = pickle.load(arquivo)

    def add(self, key, obj):
        self.__cache[key] = obj
        self.__dump()

    def get(self, key):
        try:
            return self.__cache[key]
        except KeyError:
            return None

    def remove(self, key):
        try:
            self.__cache.pop(key)
            self.__dump()
        except KeyError:
            pass

    def get_all(self) -> list:
        return list(self.__cache.values())