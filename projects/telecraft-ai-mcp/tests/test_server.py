from telecraft_mcp.server import FEATURES, _project_dir, _starter_files


def test_feature_catalog_is_known():
    assert {"welcome", "inline_buttons", "admin_commands"} <= FEATURES


def test_generated_project_contains_required_files():
    files = _starter_files("sample_bot", {"welcome", "inline_buttons", "admin_commands"})
    assert {"bot.py", "requirements.txt", ".env.example", "README.md"} <= set(files)
    compile(files["bot.py"], "bot.py", "exec")


def test_force_subscribe_is_optional():
    enabled = _starter_files("with_gate", {"force_subscribe"})["bot.py"]
    disabled = _starter_files("without_gate", set())["bot.py"]
    assert "get_chat_member" in enabled
    assert "get_chat_member" not in disabled


def test_project_name_rejects_path_traversal():
    import pytest
    with pytest.raises(ValueError):
        _project_dir("../escape")
