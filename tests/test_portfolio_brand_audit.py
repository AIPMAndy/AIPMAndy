import unittest
from scripts.portfolio_brand_audit import route, classify, exact
class BrandTests(unittest.TestCase):
    def test_entry_scope(self):
        self.assertEqual(route("https://aipmandy.github.io/FreeCover/editor.html?x=1#y"),"https://aipmandy.github.io/FreeCover/editor.html")
        for url in ("https://evil.test/","https://aipmandy.github.io/a.pdf","https://aipmandy.github.io/a/../b/","https://aipmandy.github.io.evil.test/"):
            self.assertIsNone(route(url))
    def test_brand_not_repo_handle(self):
        self.assertFalse(classify("GitHub AIPMAndy",[])["wechat"])
        for s in ("微信： AIPMAndy","WeChat: AIPMAndy","微信号\nAIPMAndy"):
            self.assertTrue(classify(s,[])["wechat"])
    def test_exact_brand_links(self):
        r=classify("微信 AIPMAndy",["https://metaver.vip","https://www.a6no1.cn/","https://metaver.vip/services"])
        self.assertTrue(all(r.values()))
        self.assertFalse(exact("https://metaver.vip.evil.test/","https://metaver.vip/"))
        self.assertFalse(exact("https://www.a6no1.cn/foo","https://www.a6no1.cn/"))
if __name__=="__main__":unittest.main()
