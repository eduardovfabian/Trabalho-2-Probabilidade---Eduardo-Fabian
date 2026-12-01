from math import ceil, isfinite, sqrt
from scipy.stats import norm

from funcoesAuxiliares import sinalAlternativa, validarAmostra
from funcoesAuxiliares import validarPositivo, validarProbabilidade


def erroTipoDois(mediaNula, mediaReal, desvioPadrao, tamanhoAmostra,
                alternativa="bilateral", alfa=0.05):
    validarAmostra(tamanhoAmostra)
    validarPositivo(desvioPadrao, "O desvio padrão populacional")
    validarProbabilidade(alfa, "Alfa")
    sinalAlternativa(alternativa)
    if not isfinite(mediaNula) or not isfinite(mediaReal):
        raise ValueError("As médias devem ser finitas.")
    if (mediaReal == mediaNula or (alternativa == "esquerda" and mediaReal > mediaNula)
            or (alternativa == "direita" and mediaReal < mediaNula)):
        raise ValueError("A média real deve satisfazer H1.")
    erroPadrao = desvioPadrao / sqrt(tamanhoAmostra)
    deslocamento = (mediaNula - mediaReal) / erroPadrao
    if alternativa == "esquerda":
        limiteInferior = deslocamento + norm.ppf(alfa)
        return float(norm.sf(limiteInferior))
    if alternativa == "direita":
        limiteSuperior = deslocamento + norm.isf(alfa)
        return float(norm.cdf(limiteSuperior))
    valorCritico = norm.isf(alfa / 2)
    limiteInferior = deslocamento - valorCritico
    limiteSuperior = deslocamento + valorCritico
    if limiteInferior > 0:
        return float(norm.sf(limiteInferior) - norm.sf(limiteSuperior))
    return float(norm.cdf(limiteSuperior) - norm.cdf(limiteInferior))


def tamanhoMinimoAmostra(mediaNula, mediaReal, desvioPadrao, alfa, beta,
                        alternativa="bilateral"):
    validarProbabilidade(beta, "Beta")
    betaInicial = erroTipoDois(mediaNula, mediaReal, desvioPadrao, 1, alternativa, alfa)
    if betaInicial <= beta:
        return 1
    areaCauda = alfa / 2 if alternativa == "bilateral" else alfa
    diferenca = abs(mediaReal - mediaNula)
    valorCritico = norm.isf(areaCauda) + norm.isf(beta)
    inicio = 2
    fim = max(2, ceil((valorCritico * desvioPadrao / diferenca) ** 2))
    while erroTipoDois(mediaNula, mediaReal, desvioPadrao, fim, alternativa, alfa) > beta:
        fim *= 2
    while inicio < fim:
        meio = (inicio + fim) // 2
        betaCalculado = erroTipoDois(mediaNula, mediaReal, desvioPadrao, meio, alternativa, alfa)
        if betaCalculado <= beta:
            fim = meio
        else:
            inicio = meio + 1
    return inicio
