from behave import given, when, then
from unittest.mock import MagicMock
import time


FALLBACK_TOP_10 = [
    {"titulo": f"Título Popular {i+1}", "genero": "Geral", "score": round(9.5 - i * 0.1, 1)}
    for i in range(10)
]


class CircuitBreaker:
    """Implementação simplificada de Circuit Breaker para testes BDD."""

    def __init__(self, servico, limite_falhas=3, timeout_reset=30):
        self.servico = servico
        self.limite_falhas = limite_falhas
        self.timeout_reset = timeout_reset
        self.estado = "CLOSED"
        self.falhas = 0
        self.ultimo_falha_ts = None
        self.historico_estados = []

    def _mudar_estado(self, novo):
        self.historico_estados.append(novo)
        self.estado = novo

    def executar(self):
        if self.estado == "OPEN":
            if self.ultimo_falha_ts and (time.time() - self.ultimo_falha_ts) >= self.timeout_reset:
                self._mudar_estado("HALF_OPEN")
                return self._tentar_requisicao()
            return {"fallback": True, "titulos": FALLBACK_TOP_10}

        if self.estado == "HALF_OPEN":
            return self._tentar_requisicao()

        return self._tentar_requisicao()

    def _tentar_requisicao(self):
        try:
            resultado = self.servico.recomendar()
            self.falhas = 0
            self._mudar_estado("CLOSED")
            return resultado
        except TimeoutError:
            self.falhas += 1
            self.ultimo_falha_ts = time.time()
            if self.falhas >= self.limite_falhas:
                self._mudar_estado("OPEN")
            raise

    def passou_por_estado(self, estado):
        return estado in self.historico_estados


@given("o serviço de recomendação está operacional")
def step_servico_operacional(context):
    context.servico = MagicMock()
    context.servico.recomendar.return_value = {
        "tipo": "personalizado",
        "titulos": [{"titulo": "Stranger Things", "genero": "Sci-Fi", "score": 9.5}],
    }


@given('o circuit breaker está no estado "{estado}"')
def step_cb_estado_inicial(context, estado):
    servico = getattr(context, "servico", MagicMock())
    context.cb = CircuitBreaker(servico, limite_falhas=3, timeout_reset=30)
    context.cb.estado = estado
    if estado == "OPEN":
        context.cb.ultimo_falha_ts = time.time() - 31


@when("realizo {n:d} requisições de recomendação")
def step_realizar_requisicoes(context, n):
    context.resultados = []
    context.falhas_count = 0
    for _ in range(n):
        try:
            resultado = context.cb.executar()
            context.resultados.append(resultado)
        except TimeoutError:
            context.falhas_count += 1


@then("todas as {n:d} requisições são bem-sucedidas")
def step_todas_sucesso(context, n):
    assert len(context.resultados) == n, (
        f"Esperava {n} resultados, obteve {len(context.resultados)}"
    )


@then('o circuit breaker permanece no estado "{estado}"')
def step_cb_permanece_estado(context, estado):
    assert context.cb.estado == estado, (
        f"Esperava estado '{estado}', obteve '{context.cb.estado}'"
    )


@then("o contador de falhas é {n:d}")
def step_contador_falhas(context, n):
    assert context.cb.falhas == n, (
        f"Esperava {n} falhas, obteve {context.cb.falhas}"
    )


@given('o circuit breaker está no estado "OPEN" há {segundos:d} segundos')
def step_cb_open_ha_tempo(context, segundos):
    servico = getattr(context, "servico", MagicMock())
    context.cb = CircuitBreaker(servico, limite_falhas=3, timeout_reset=segundos)
    context.cb.estado = "OPEN"
    context.cb.falhas = 3
    context.cb.ultimo_falha_ts = time.time() - (segundos + 1)


@given("o serviço de recomendação voltou a funcionar")
def step_servico_voltou(context):
    context.servico = MagicMock()
    context.servico.recomendar.return_value = {
        "tipo": "personalizado",
        "titulos": [{"titulo": "Stranger Things", "genero": "Sci-Fi", "score": 9.5}],
    }
    context.cb.servico = context.servico


@when("o tempo de reset de {segundos:d} segundos expira")
def step_tempo_reset_expira(context, segundos):
    context.resultado_teste = context.cb.executar()


@then('o circuit breaker muda para o estado "{estado}"')
def step_cb_muda_estado(context, estado):
    assert context.cb.estado == estado or context.cb.passou_por_estado(estado), (
        f"Esperava estado '{estado}', obteve '{context.cb.estado}' "
        f"(histórico: {context.cb.historico_estados})"
    )


@then("uma requisição de teste é enviada ao serviço")
def step_requisicao_teste(context):
    context.servico.recomendar.assert_called()


@then("o serviço responde com sucesso")
def step_servico_responde_sucesso(context):
    assert context.resultado_teste is not None
    assert "titulos" in context.resultado_teste


@then('o circuit breaker retorna ao estado "{estado}"')
def step_cb_retorna_estado(context, estado):
    assert context.cb.estado == estado


@given("o serviço de recomendação está instável")
def step_servico_instavel(context):
    context.servico = MagicMock()
    context.servico.recomendar.side_effect = [
        TimeoutError("Gateway timeout"),
        TimeoutError("Gateway timeout"),
        TimeoutError("Gateway timeout"),
        {"tipo": "personalizado", "titulos": []},
    ]


@when("ocorrem {n:d} timeouts consecutivos no serviço")
def step_timeouts_consecutivos(context, n):
    context.cb = CircuitBreaker(context.servico, limite_falhas=n, timeout_reset=30)
    for _ in range(n):
        try:
            context.cb.executar()
        except TimeoutError:
            pass


@then("requisições seguintes retornam a lista de fallback com top 10")
def step_fallback_retornado(context):
    resultado = context.cb.executar()
    assert resultado["fallback"] is True
    context.resultado_fallback = resultado


@then("o fallback contém {n:d} títulos genéricos")
def step_fallback_tamanho(context, n):
    assert len(context.resultado_fallback["titulos"]) == n, (
        f"Esperava {n} títulos no fallback, obteve {len(context.resultado_fallback['titulos'])}"
    )
