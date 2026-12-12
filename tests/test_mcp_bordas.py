import io
import json

from test_radar import banco_com_dados, chamada, conversar

from radar_open_finance import mcp_server


def _conteudo(resposta):
    return json.loads(resposta["result"]["content"][0]["text"])


def test_mcp_ranking_de_contas_e_cartoes_devolve_o_banco_certo(tmp_path):
    db = banco_com_dados(tmp_path)
    r = conversar(db, [chamada(1, "ranking_contas"), chamada(2, "ranking_cartoes")])
    assert _conteudo(r[0])[0]["banco"] == "Banco Alfa"
    assert _conteudo(r[1])[0]["banco"] == "Banco Beta"


def test_mcp_linha_com_json_invalido_responde_erro_de_parse_e_segue(tmp_path):
    db = banco_com_dados(tmp_path)
    entrada = io.StringIO("{isto nao e json\n" + json.dumps(chamada(7, "ranking_contas")) + "\n")
    saida = io.StringIO()
    mcp_server.servir(db, entrada, saida)
    linhas = [json.loads(x) for x in saida.getvalue().splitlines()]
    assert linhas[0]["error"]["code"] == -32700
    assert linhas[1]["id"] == 7 and "result" in linhas[1]


def test_mcp_mensagem_que_nao_e_objeto_e_ignorada_sem_resposta(tmp_path):
    db = banco_com_dados(tmp_path)
    entrada = io.StringIO("[1, 2, 3]\n\n")
    saida = io.StringIO()
    mcp_server.servir(db, entrada, saida)
    assert saida.getvalue() == ""
