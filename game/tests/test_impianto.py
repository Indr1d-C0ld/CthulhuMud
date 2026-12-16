from evennia.utils.test_resources import EvenniaTest


class TestImpianto(EvenniaTest):
    def test_typeclass(self):
        self.assertEqual(self.char1.typeclass_path, "typeclasses.characters.Character")
        self.assertEqual(self.room1.typeclass_path, "typeclasses.rooms.Room")
