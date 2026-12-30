from settings import SettingsStore


def test_a_change_does_not_affect_other_users():
    store = SettingsStore()
    store.save("anna", {"editor": {"font_size": 20}})
    assert store.load("anna")["editor"]["font_size"] == 20
    assert store.load("ben")["editor"]["font_size"] == 12


def test_a_change_does_not_affect_a_new_store():
    first = SettingsStore()
    first.save("anna", {"editor": {"font_size": 20}})
    first.load("anna")
    assert SettingsStore().load("anna")["editor"]["font_size"] == 12


def test_several_changes_are_combined():
    store = SettingsStore()
    store.save("anna", {"editor": {"font_size": 20}})
    store.save("anna", {"editor": {"theme": "dark"}, "language": "de"})
    assert store.load("anna") == {
        "language": "de",
        "editor": {"font_size": 20, "theme": "dark"},
    }
