"""
test_sistema.py — Bateria de testes automatizados e isolados para o Olympus API.
"""
import io
import json
import logging

from olympus_api.core import db, log_store
from olympus_api.services import buscar, cep


def test_banco_de_dados():
    """Testa se o SQLite isolado e as colunas obrigatórias existem."""
    with db.session() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='leads'")
        assert cursor.fetchone() is not None

        cursor.execute("PRAGMA table_info(leads)")
        colunas = [col[1] for col in cursor.fetchall()]
        assert "tem_whatsapp" in colunas
        assert "place_id" in colunas


def test_resolucao_cep_mockada(monkeypatch):
    """Testa resolução de CEP sem depender de rede externa (ViaCEP mockado)."""

    class FakeResp:
        def raise_for_status(self):
            return None

        def json(self):
            return {"localidade": "Salvador", "uf": "BA", "bairro": "Stiep"}

    monkeypatch.setattr(cep.requests, "get", lambda *args, **kwargs: FakeResp())
    res = cep.resolver_localizacao("41760035")
    assert res["cidade"] == "Salvador"
    assert res["estado"] == "BA"
    assert "Salvador" in res["localizacao"]


def test_geocodificacao_mockada(monkeypatch):
    """Testa geocodificação determinística com resposta Nominatim mockada."""
    payload = json.dumps([{"lat": "-12.9714", "lon": "-38.5014"}]).encode("utf-8")

    class FakeUrlResp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *args):
            self.close()

    monkeypatch.setattr(buscar.urllib.request, "urlopen", lambda *args, **kwargs: FakeUrlResp(payload))
    lat, lng = buscar.geocodificar_localizacao("Salvador, BA")
    assert isinstance(lat, float) and isinstance(lng, float)
    assert -13.5 <= lat <= -12.0


def test_log_store():
    """Testa captura de logs em memória."""
    logger = logging.getLogger("test_logger")
    logger.setLevel(logging.INFO)
    msg_teste = "MENSAGEM_DE_TESTE_PYTEST_AUTOMATION"
    logger.info(msg_teste)

    assert any(msg_teste in line for line in list(log_store.log_history))


def test_api_status_busca(client):
    response = client.get("/api/buscar/status")
    assert response.status_code == 200
    data = response.get_json()
    assert {"rodando", "progresso", "total"}.issubset(data.keys())


def test_api_leads_e_filtro_whatsapp(client):
    with db.session() as conn:
        conn.execute(
            "INSERT INTO leads (place_id, nome, categoria, telefone, tem_whatsapp, status) "
            "VALUES ('p1', 'Clinica Alfa', 'Clinica', '11999990001', 1, 'novo')"
        )
        conn.execute(
            "INSERT INTO leads (place_id, nome, categoria, telefone, tem_whatsapp, status) "
            "VALUES ('p2', 'Padaria Beta', 'Padaria', '1133330002', 0, 'novo')"
        )

    res_geral = client.get("/api/leads?limit=10")
    assert res_geral.status_code == 200
    assert res_geral.get_json()["total"] == 2

    res_wpp = client.get("/api/leads?whatsapp=com&limit=10")
    assert res_wpp.status_code == 200
    leads_wpp = res_wpp.get_json()["leads"]
    assert len(leads_wpp) == 1
    assert leads_wpp[0]["place_id"] == "p1"


def test_api_contratos_e_templates_crud(client):
    # Contratos CRUD
    res_c = client.post(
        "/api/contratos",
        json={"cliente_nome": "Acme", "projeto_nome": "Site", "valor_total": 1500, "dados": {"x": 1}},
    )
    assert res_c.status_code == 201
    cid = res_c.get_json()["id"]
    assert client.get(f"/api/contratos/{cid}").status_code == 200
    assert client.delete(f"/api/contratos/{cid}").status_code == 200

    # Templates CRUD
    res_t = client.post("/api/templates", json={"titulo": "T1", "mensagem": "Oi {nome}"})
    assert res_t.status_code == 200
    tid = res_t.get_json()["id"]
    assert client.post(f"/api/templates/{tid}/padrao").status_code == 200
    assert client.delete(f"/api/templates/{tid}").status_code == 200


def test_api_logs_dashboard_nichos_e_cnpj(client):
    assert client.get("/api/logs").status_code == 200
    dash = client.get("/api/dashboard/metrics")
    assert dash.status_code == 200
    assert "total_leads" in dash.get_json()
    assert isinstance(client.get("/api/nichos").get_json(), list)

    res_cnpj = client.post("/api/buscar/cnpj", json={"cnpj": "00000000000191", "cnae": "4711-3/02", "uf": "SP"})
    assert res_cnpj.status_code == 200
    assert res_cnpj.get_json().get("status") == "sucesso"


def test_erro_500_nao_expoe_traceback_em_producao(flask_app, monkeypatch):
    """Em modo produção (debug=False), erros internos não expõem stacktrace."""
    from olympus_api.repositories import dashboard_repo

    def _boom():
        raise RuntimeError("falha simulada")

    monkeypatch.setattr(dashboard_repo, "obter_metricas", _boom)
    flask_app.config["TESTING"] = False
    with flask_app.test_client() as prod_client:
        res = prod_client.get("/api/dashboard/metrics")
    assert res.status_code == 500
    body = res.get_json()
    assert "traceback" not in body
    assert body["erro"] == "Erro interno do servidor"
