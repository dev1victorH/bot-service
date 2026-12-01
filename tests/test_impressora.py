import unittest

import impressora as bot


class AllowListTest(unittest.TestCase):
    def test_parse_allowed_ids(self):
        self.assertEqual(bot.parse_allowed_ids(" 123, 456 ,abc,, -100200 "), {123, 456, -100200})
        self.assertEqual(bot.parse_allowed_ids(""), set())

    def test_is_allowed(self):
        self.assertTrue(bot.is_allowed(123, {123}))
        self.assertFalse(bot.is_allowed(999, {123}))
        self.assertFalse(bot.is_allowed(None, {123}))
        self.assertFalse(bot.is_allowed(123, set()))  # lista vazia bloqueia todo mundo


class OrderParsingTest(unittest.TestCase):
    def test_client_and_obs(self):
        client, body, obs = bot.parse_full_message("cliente Ana quer 2 coxinhas, 1 guaraná (obs sem gelo)")
        self.assertEqual(client, "Ana")
        self.assertEqual(body, "2 coxinhas, 1 guaraná")
        self.assertEqual(obs, "sem gelo")

    def test_items_one_per_line(self):
        self.assertEqual(bot.parse_order_message("2 coxinhas, 1 guaraná"), "- 2 coxinhas\n- 1 guaraná")



class EnsureAllowedTest(unittest.IsolatedAsyncioTestCase):
    def _update(self, user_id):
        from types import SimpleNamespace

        replies = []

        async def reply_text(text):
            replies.append(text)

        msg = SimpleNamespace(reply_text=reply_text, text="pedido")
        return SimpleNamespace(effective_user=SimpleNamespace(id=user_id), message=msg), replies

    async def test_blocks_unknown_and_allows_listed(self):
        bot.ALLOWED_IDS = {111}
        upd, replies = self._update(222)
        self.assertFalse(await bot.ensure_allowed(upd))
        self.assertEqual(replies, [bot.NOT_ALLOWED_MESSAGE])
        upd, replies = self._update(111)
        self.assertTrue(await bot.ensure_allowed(upd))
        self.assertEqual(replies, [])


if __name__ == "__main__":
    unittest.main()
