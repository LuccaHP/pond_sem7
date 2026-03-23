from behave import given, when, then
from unittest.mock import MagicMock


class CacheManager:
    """Gerenciador de cache local com fallback para degradação graciosa."""

    def __init__(self, servico):
        self.servico = servico
        self.cache = {}
        self.cache_expirado = set()

    def consultar(self, user_id):
        try:
            dados = self.servico.consultar(user_id)
            self.cache[user_id] = dados
            return {"dados": dados, "origem": "servico", "aviso": None}
        except (ConnectionError, TimeoutError):
            if user_id in self.cache and user_id not in self.cache_expirado:
                return {
                    "dados": self.cache[user_id],
                    "origem": "cache",
                    "aviso": "dados podem estar desatualizados",
                }
            return {
                "dados": {"registros": []},
                "origem": "degradado",
                "aviso": "histórico temporariamente indisponível",
            }


@given("o serviço de histórico está operacional")
def step_historico_operacional(context):
    context.servico_hist = MagicMock()
    context.servico_hist.consultar.return_value = {
        "registros": [
            {"video_id": "V-001", "titulo": "Stranger Things", "minutos": 55},
            {"video_id": "V-002", "titulo": "Dark", "minutos": 48},
        ]
    }


@given("o cache local está vazio")
def step_cache_vazio(context):
    context.cache_manager = CacheManager(context.servico_hist)


@given("o serviço de histórico está offline")
def step_historico_offline(context):
    context.servico_hist = MagicMock()
    context.servico_hist.consultar.side_effect = ConnectionError(
        "serviço de histórico indisponível"
    )


@given('o cache local contém dados do usuário "{user_id}" com {n:d} registros')
def step_cache_com_dados(context, user_id, n):
    context.cache_manager = CacheManager(context.servico_hist)
    context.cache_manager.cache[user_id] = {
        "registros": [
            {"video_id": f"V-{i+1:03d}", "titulo": f"Título {i+1}", "minutos": 30 + i * 10}
            for i in range(n)
        ]
    }


@given('o cache local está expirado para o usuário "{user_id}"')
def step_cache_expirado(context, user_id):
    context.cache_manager = CacheManager(context.servico_hist)
    context.cache_manager.cache[user_id] = {"registros": [{"video_id": "V-OLD", "minutos": 10}]}
    context.cache_manager.cache_expirado.add(user_id)


@when('consulto o histórico do usuário "{user_id}"')
def step_consultar_historico_usuario(context, user_id):
    context.resultado_cache = context.cache_manager.consultar(user_id)


@then("recebo o histórico atualizado do serviço")
def step_historico_atualizado(context):
    assert context.resultado_cache["origem"] == "servico"
    assert len(context.resultado_cache["dados"]["registros"]) > 0


@then("o cache local é atualizado com os dados recebidos")
def step_cache_atualizado(context):
    assert len(context.cache_manager.cache) > 0


@then('a origem da resposta é "{origem}"')
def step_origem_resposta(context, origem):
    assert context.resultado_cache["origem"] == origem, (
        f"Esperava origem '{origem}', obteve '{context.resultado_cache['origem']}'"
    )


@then("recebo os dados do cache local com {n:d} registros")
def step_dados_cache(context, n):
    registros = context.resultado_cache["dados"]["registros"]
    assert len(registros) == n, (
        f"Esperava {n} registros no cache, obteve {len(registros)}"
    )


@then('a resposta contém o aviso "{aviso}"')
def step_aviso_resposta(context, aviso):
    assert context.resultado_cache["aviso"] == aviso, (
        f"Esperava aviso '{aviso}', obteve '{context.resultado_cache['aviso']}'"
    )


@then("recebo uma resposta degradada vazia")
def step_resposta_degradada(context):
    assert context.resultado_cache["origem"] == "degradado"
    assert len(context.resultado_cache["dados"]["registros"]) == 0
