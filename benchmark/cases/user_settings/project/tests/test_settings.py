from settings import SettingsStore


def test_a_new_user_gets_the_default_language():
    assert SettingsStore().load("ben")["language"] == "en"


def test_a_change_keeps_the_other_settings():
    store = SettingsStore()
    store.save("anna", {"editor": {"theme": "dark"}})
    settings = store.load("anna")
    assert settings["editor"]["theme"] == "dark"
    assert "font_size" in settings["editor"]
