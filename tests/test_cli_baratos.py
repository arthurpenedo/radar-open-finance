from test_radar import banco_com_dados

from radar_open_finance import cli


def test_baratos_emprestimos_imprime_taxa_em_percentual(tmp_path, capsys):
    assert cli.main(["baratos", "--db", banco_com_dados(tmp_path)]) == 0
    saida = capsys.readouterr().out
    assert "a.m." in saida and "Banco Alfa" in saida


def test_baratos_contas_imprime_custo_da_cesta(tmp_path, capsys):
    assert cli.main(["baratos", "--db", banco_com_dados(tmp_path), "--produto", "contas"]) == 0
    saida = capsys.readouterr().out
    assert "na cesta" in saida and "Banco Alfa" in saida


def test_baratos_cartoes_imprime_rotativo_e_anuidade(tmp_path, capsys):
    assert cli.main(["baratos", "--db", banco_com_dados(tmp_path), "--produto", "cartoes"]) == 0
    saida = capsys.readouterr().out
    assert "rotativo" in saida and "Banco Beta" in saida and "R$ 10.00" in saida


def test_baratos_sem_banco_manda_coletar_antes(tmp_path, capsys):
    assert cli.main(["baratos", "--db", str(tmp_path / "nao-existe.duckdb")]) == 2
    assert "coletar" in capsys.readouterr().err


def test_coletar_imprime_resumo_e_falhas(monkeypatch, tmp_path, capsys):
    resumo = {"por_produto": {"contas": {"endpoints": 2, "linhas": 5, "falhas": 1}}, "falhas": ["https://x.test: 500"]}
    monkeypatch.setattr(cli, "coletar", lambda db, produtos=None: resumo)
    assert cli.main(["coletar", "--db", str(tmp_path / "d.duckdb"), "--produto", "contas"]) == 0
    captured = capsys.readouterr()
    assert "contas: 2 endpoints, 5 linhas, 1 falhas" in captured.out
    assert "falha: https://x.test: 500" in captured.err
