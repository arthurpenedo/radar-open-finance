from test_radar import banco_com_dados

from radar_open_finance import cli


def test_pagina_sem_banco_manda_coletar_antes(tmp_path, capsys):
    assert cli.main(["pagina", "--db", str(tmp_path / "nao-existe.duckdb")]) == 2
    assert "coletar" in capsys.readouterr().err


def test_pagina_com_saida_pasta_pede_arquivo(tmp_path, capsys):
    assert cli.main(["pagina", "--db", banco_com_dados(tmp_path), "--saida", str(tmp_path)]) == 2
    assert "pasta" in capsys.readouterr().err


def test_pagina_com_saida_dentro_de_arquivo_recusa(tmp_path, capsys):
    arquivo = tmp_path / "x.html"
    arquivo.write_text("x", encoding="utf-8")
    assert cli.main(["pagina", "--db", banco_com_dados(tmp_path), "--saida", str(arquivo / "index.html")]) == 2
    assert "arquivo" in capsys.readouterr().err


def test_pagina_grava_o_html_e_cria_a_pasta(tmp_path, capsys):
    destino = tmp_path / "novo" / "index.html"
    assert cli.main(["pagina", "--db", banco_com_dados(tmp_path), "--saida", str(destino)]) == 0
    assert "Banco Alfa" in destino.read_text(encoding="utf-8")


def test_limite_zero_e_recusado(tmp_path, capsys):
    assert cli.main(["baratos", "--db", banco_com_dados(tmp_path), "--limite", "0"]) == 2
    assert "--limite" in capsys.readouterr().err


def test_coletar_imprime_resumo_por_produto_e_falhas(monkeypatch, tmp_path, capsys):
    resultado = {"por_produto": {"emprestimos": {"endpoints": 2, "linhas": 5, "falhas": 1}},
                 "falhas": ["https://exemplo/falhou"]}
    monkeypatch.setattr(cli, "coletar", lambda db, produtos=None: resultado)
    assert cli.main(["coletar", "--db", str(tmp_path / "r.duckdb")]) == 0
    captura = capsys.readouterr()
    assert "emprestimos: 2 endpoints, 5 linhas, 1 falhas" in captura.out
    assert "falha: https://exemplo/falhou" in captura.err
