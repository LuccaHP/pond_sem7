from behave import given, when, then
from unittest.mock import MagicMock
import time


class AllCDNsUnavailableError(Exception):
    pass


class RetryHandler:
    """Lógica de retry entre múltiplos CDNs com timeout global."""

    def __init__(self, cdns, timeout_global=5.0):
        self.cdns = cdns
        self.timeout_global = timeout_global
        self.retries = 0
        self.cdn_utilizado = None

    def entregar(self, video_id):
        inicio = time.time()
        for i, cdn in enumerate(self.cdns):
            elapsed = time.time() - inicio
            if elapsed >= self.timeout_global:
                break
            try:
                resultado = cdn.entregar(video_id)
                self.cdn_utilizado = cdn.nome
                self.latencia_total_ms = (time.time() - inicio) * 1000
                return resultado
            except (TimeoutError, ConnectionError):
                if i < len(self.cdns) - 1:
                    self.retries += 1

        self.latencia_total_ms = (time.time() - inicio) * 1000
        raise AllCDNsUnavailableError("Todos os CDNs falharam")


@given('os CDNs "{cdn_list}" estão configurados')
def step_cdns_configurados(context, cdn_list):
    nomes = [c.strip() for c in cdn_list.split(",")]
    context.cdns = []
    context.cdn_nomes = nomes
    for nome in nomes:
        cdn = MagicMock()
        cdn.nome = nome
        context.cdns.append(cdn)


@given('o CDN "{cdn_nome}" está operacional com latência de {latencia:d}ms')
def step_cdn_operacional(context, cdn_nome, latencia):
    for cdn in context.cdns:
        if cdn.nome == cdn_nome:
            cdn.entregar.return_value = {
                "status": "ok",
                "cdn": cdn_nome,
                "latencia_ms": latencia,
            }


@given('o CDN "{cdn_nome}" está offline')
def step_cdn_offline(context, cdn_nome):
    for cdn in context.cdns:
        if cdn.nome == cdn_nome:
            cdn.entregar.side_effect = ConnectionError(f"{cdn_nome} indisponível")


@given("todos os CDNs estão offline")
def step_todos_cdns_offline(context):
    for cdn in context.cdns:
        cdn.entregar.side_effect = ConnectionError(f"{cdn.nome} indisponível")


@when('solicito o stream do vídeo "{video_id}"')
def step_solicitar_stream(context, video_id):
    handler = RetryHandler(context.cdns, timeout_global=5.0)
    try:
        context.resultado = handler.entregar(video_id)
    except AllCDNsUnavailableError as e:
        context.erro = e
    context.retry_handler = handler


@then('o conteúdo é entregue pelo CDN "{cdn_nome}"')
def step_cdn_entregou(context, cdn_nome):
    assert context.retry_handler.cdn_utilizado == cdn_nome, (
        f"Esperava CDN '{cdn_nome}', obteve '{context.retry_handler.cdn_utilizado}'"
    )


@then("a latência total é menor que {max_ms:d}ms")
def step_latencia_total(context, max_ms):
    assert context.retry_handler.latencia_total_ms < max_ms, (
        f"Latência {context.retry_handler.latencia_total_ms}ms excedeu {max_ms}ms"
    )


@then("nenhum retry foi necessário")
def step_sem_retry(context):
    assert context.retry_handler.retries == 0


@then("houve {n:d} retry")
def step_n_retry(context, n):
    assert context.retry_handler.retries == n, (
        f"Esperava {n} retry(s), obteve {context.retry_handler.retries}"
    )


@then("houve {n:d} retries")
def step_n_retries(context, n):
    assert context.retry_handler.retries == n, (
        f"Esperava {n} retries, obteve {context.retry_handler.retries}"
    )
