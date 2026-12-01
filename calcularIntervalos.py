from math import isfinite, sqrt
from scipy.stats import binomtest, chi2, hypergeom, norm

from funcoesAuxiliares import calcularProporcao, distribuicaoMedia
from funcoesAuxiliares import validarAmostra, validarPositivo, validarProbabilidade


def resultadoIntervalo(estimativaPontual, limiteInferior, limiteSuperior, nomeDistribuicao):
    margemInferior = estimativaPontual - limiteInferior
    margemSuperior = limiteSuperior - estimativaPontual
    return {
        "estimativaPontual": float(estimativaPontual),
        "margemErro": float(max(margemInferior, margemSuperior)),
        "margemInferior": float(margemInferior),
        "margemSuperior": float(margemSuperior),
        "limiteInferior": float(limiteInferior),
        "limiteSuperior": float(limiteSuperior),
        "distribuicao": nomeDistribuicao
    }


def fatorCorrecao(tamanhoAmostra, tamanhoPopulacao):
    if tamanhoPopulacao is None:
        return 1
    if not isinstance(tamanhoPopulacao, int) or tamanhoPopulacao < tamanhoAmostra:
        raise ValueError("A população deve ser um inteiro maior ou igual à amostra.")
    if tamanhoPopulacao == tamanhoAmostra:
        return 0
    if tamanhoPopulacao < 20 * tamanhoAmostra:
        return sqrt((tamanhoPopulacao - tamanhoAmostra) / (tamanhoPopulacao - 1))
    return 1


def intervaloMedia(mediaAmostral, tamanhoAmostra, variancia,
                  varianciaConhecida, nivelConfianca=0.95, tamanhoPopulacao=None):
    if not isfinite(mediaAmostral):
        raise ValueError("A média amostral deve ser finita.")
    minimo = 1 if varianciaConhecida else 2
    validarAmostra(tamanhoAmostra, minimo)
    validarPositivo(variancia, "A variância")
    validarProbabilidade(nivelConfianca, "O nível de confiança")
    distribuicao, nomeDistribuicao = distribuicaoMedia(tamanhoAmostra, varianciaConhecida)
    erroPadrao = sqrt(variancia / tamanhoAmostra) * fatorCorrecao(tamanhoAmostra, tamanhoPopulacao)
    margemErro = distribuicao.isf((1 - nivelConfianca) / 2) * erroPadrao
    return resultadoIntervalo(mediaAmostral, mediaAmostral - margemErro,
                              mediaAmostral + margemErro, nomeDistribuicao)


def intervaloProporcaoFinita(sucessos, tamanhoAmostra, tamanhoPopulacao, alfa):
    minimo = sucessos
    maximo = sucessos + tamanhoPopulacao - tamanhoAmostra

    inicio = minimo
    fim = maximo
    while inicio < fim:
        meio = (inicio + fim) // 2
        chance = hypergeom.sf(sucessos - 1, tamanhoPopulacao, meio, tamanhoAmostra)
        if chance >= alfa / 2:
            fim = meio
        else:
            inicio = meio + 1
    limiteInferior = inicio / tamanhoPopulacao

    inicio = minimo
    fim = maximo
    while inicio < fim:
        meio = (inicio + fim + 1) // 2
        chance = hypergeom.cdf(sucessos, tamanhoPopulacao, meio, tamanhoAmostra)
        if chance >= alfa / 2:
            inicio = meio
        else:
            fim = meio - 1
    limiteSuperior = inicio / tamanhoPopulacao
    return limiteInferior, limiteSuperior


def intervaloProporcao(sucessos, tamanhoAmostra, nivelConfianca=0.95,
                      tamanhoPopulacao=None):
    proporcao = calcularProporcao(sucessos, tamanhoAmostra)
    validarProbabilidade(nivelConfianca, "O nível de confiança")
    correcao = fatorCorrecao(tamanhoAmostra, tamanhoPopulacao)
    if correcao == 0:
        return resultadoIntervalo(proporcao, proporcao, proporcao, "Censo")
    if sucessos <= 5 or tamanhoAmostra - sucessos <= 5:
        if correcao != 1:
            limiteInferior, limiteSuperior = intervaloProporcaoFinita(
                sucessos, tamanhoAmostra, tamanhoPopulacao, 1 - nivelConfianca
            )
            return resultadoIntervalo(proporcao, limiteInferior, limiteSuperior, "Hipergeométrica")
        intervalo = binomtest(sucessos, tamanhoAmostra).proportion_ci(nivelConfianca)
        return resultadoIntervalo(proporcao, intervalo.low, intervalo.high, "Binomial exata")
    erroPadrao = sqrt(proporcao * (1 - proporcao) / tamanhoAmostra) * correcao
    margemErro = norm.isf((1 - nivelConfianca) / 2) * erroPadrao
    return resultadoIntervalo(proporcao, max(0, proporcao - margemErro),
                              min(1, proporcao + margemErro), "Z")


def intervaloVariancia(varianciaAmostral, tamanhoAmostra, nivelConfianca=0.95):
    validarAmostra(tamanhoAmostra, 2)
    validarPositivo(varianciaAmostral, "A variância amostral")
    validarProbabilidade(nivelConfianca, "O nível de confiança")
    grausLiberdade = tamanhoAmostra - 1
    alfa = 1 - nivelConfianca
    numerador = grausLiberdade * varianciaAmostral
    limiteInferior = numerador / chi2.isf(alfa / 2, grausLiberdade)
    limiteSuperior = numerador / chi2.ppf(alfa / 2, grausLiberdade)
    return resultadoIntervalo(varianciaAmostral, limiteInferior, limiteSuperior, "Qui-quadrado")
