from aeroplane_tracker.cli import user_interaction
from aeroplane_tracker.models import Aeroplane
from aeroplane_tracker.storage import JSONSaver

class FakeAPI:
    def get_aeroplanes(self, country):
        assert country == "Canada"
        return [Aeroplane("abc123", "CALL", "Canada", -100, 50, 9000, 220, False)]

def test_cli_load_show_delete_and_exit(tmp_path, monkeypatch, capsys):
    answers = iter(["1", "Canada", "4", "5", "abc123", "0"])
    monkeypatch.setattr("builtins.input", lambda _prompt="": next(answers))
    user_interaction(api=FakeAPI(), saver=JSONSaver(tmp_path / "planes.json"))
    output = capsys.readouterr().out
    assert "Получено и сохранено записей: 1" in output
    assert "ABC123" in output
    assert "Удалено." in output
    assert "Работа завершена." in output

def test_cli_handles_invalid_menu_choice_and_top_input(tmp_path, monkeypatch, capsys):
    answers = iter(["wrong", "2", "abc", "0"])
    monkeypatch.setattr("builtins.input", lambda _prompt="": next(answers))
    user_interaction(api=FakeAPI(), saver=JSONSaver(tmp_path / "planes.json"))
    output = capsys.readouterr().out
    assert "Неизвестный пункт меню" in output
    assert "Некорректный ввод" in output

def test_cli_handles_empty_api_result(tmp_path, monkeypatch, capsys):
    class EmptyAPI:
        def get_aeroplanes(self, country):
            return []
    answers = iter(["1", "Nowhere", "0"])
    monkeypatch.setattr("builtins.input", lambda _prompt="": next(answers))
    user_interaction(api=EmptyAPI(), saver=JSONSaver(tmp_path / "planes.json"))
    assert "не найдены" in capsys.readouterr().out

def test_cli_handles_eof(tmp_path, monkeypatch, capsys):
    def eof(_prompt=""):
        raise EOFError
    monkeypatch.setattr("builtins.input", eof)
    user_interaction(api=FakeAPI(), saver=JSONSaver(tmp_path / "planes.json"))
    assert "Работа завершена пользователем" in capsys.readouterr().out

def test_cli_menu_starts_with_a_real_newline(tmp_path, monkeypatch, capsys):
    answers = iter(["0"])
    monkeypatch.setattr("builtins.input", lambda _prompt="": next(answers))
    user_interaction(api=FakeAPI(), saver=JSONSaver(tmp_path / "planes.json"))
    output = capsys.readouterr().out
    assert output.startswith("\n=== Мониторинг воздушных судов ===")
    assert "\\n===" not in output
