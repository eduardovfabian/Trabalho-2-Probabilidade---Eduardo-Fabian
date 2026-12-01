from math import isfinite
from scipy.stats import norm, t


def validarAmostra(tamanhoAmostra, minimo=1):
    if not isinstance(tamanhoAmostra, int) or tamanhoAmostra < minimo:
        raise ValueError(f"O tamanho da amostra deve ser um inteiro de pelo menos {minimo}.")


def validarPositivo(valor, nome):
    if not isfinite(valor) or valor <= 0:
        raise ValueError(f"{nome} deve ser maior que zero e finito.")


def validarProbabilidade(valor, nome):
    if not 0 < valor < 1:
        raise ValueError(f"{nome} deve estar entre 0 e 1, sem incluir os extremos.")


def distribuicaoMedia(tamanhoAmostra, varianciaConhecida):
    if varianciaConhecida or tamanhoAmostra > 30:
        return norm, "Z"
    return t(tamanhoAmostra - 1), "t de Student"


def calcularProporcao(sucessos, tamanhoAmostra):
    validarAmostra(tamanhoAmostra)
    if not isinstance(sucessos, int) or not 0 <= sucessos <= tamanhoAmostra:
        raise ValueError("O número de sucessos deve ser um inteiro entre zero e o tamanho da amostra.")
    return sucessos / tamanhoAmostra


def sinalAlternativa(alternativa):
    if alternativa == "esquerda":
        return "<"
    if alternativa == "direita":
        return ">"
    if alternativa == "bilateral":
        return "!="
    raise ValueError("A alternativa deve ser 'esquerda', 'direita' ou 'bilateral'.")
