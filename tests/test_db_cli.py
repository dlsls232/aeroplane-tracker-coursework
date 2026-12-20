from aeroplane_tracker import db_cli


class FakeManager:
    def get_countries_and_aeroplanes_count(self):
        return [{"country": "Germany", "aeroplanes_count": 2}]

    def get_all_aeroplanes(self):
        return [{"icao24": "abc123"}]

    def get_avg_speed(self):
        return 200.0

    def get_aeroplanes_with_higher_speed(self):
        return [{"icao24": "def456", "velocity": 250.0}]

    def get_aeroplanes_with_keyword(self, keyword):
        assert keyword == "ACA"
        return [{"callsign": "ACA123"}]


def test_menu_runs_all_actions_and_exits(monkeypatch, capsys):
    answers = iter(["1", "2", "3", "4", "5", "6", "ACA", "0"])
    monkeypatch.setattr("builtins.input", lambda prompt="": next(answers))
    monkeypatch.setattr(db_cli, "DBManager", FakeManager)
    monkeypatch.setattr(
        db_cli,
        "collect_data",
        lambda: [{"country": "Germany", "saved": 1, "status": "ok"}],
    )

    db_cli.user_interaction()

    output = capsys.readouterr().out
    assert "Обработано стран: 1 из 1" in output
    assert "Средняя скорость: 200.00 м/с" in output
    assert "Работа завершена." in output


def test_print_rows_for_empty_result(capsys):
    db_cli.print_rows([])
    assert "не найдены" in capsys.readouterr().out


def test_print_rows_for_records(capsys):
    db_cli.print_rows([{"icao24": "abc123"}])
    output = capsys.readouterr().out
    assert "abc123" in output
    assert "Всего записей: 1" in output
