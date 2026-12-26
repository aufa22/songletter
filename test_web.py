"""Run from the repository root with python -m unittest test_web."""
import unittest
from unittest.mock import patch
import requests
from streamlit.testing.v1 import AppTest


class WebTest(unittest.TestCase):
    def test_evaluation(self):
        app = AppTest.from_file("app.py", default_timeout=120).run()
        app.button(key="start").click().run()
        app.text_area[0].set_value("Draf uji navigasi").run()
        app.switch_page("app_pages/evaluation.py").run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.tabs), 3)
        self.assertFalse(app.get("download_button"))
        self.assertFalse(any("Cara membaca" in item.value for item in app.markdown))
        app.selectbox(key="language").select("English").run()
        self.assertEqual(app.tabs[1].label, "By emotion")
        app.selectbox(key="emotion_detail").select("Love").run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.selectbox(key="emotion_detail").options), 8)
        self.assertEqual(len(app.expander), 1)
        self.assertIn("6 active emotions", app.expander[0].label)
        extra_html = " ".join(el.proto.body for el in app.expander[0].get("html"))
        self.assertIn("65.46%", extra_html)
        self.assertNotIn("63.49%", extra_html)
        extra = app.expander[0].selectbox[0]
        self.assertEqual(len(extra.options), 6)
        self.assertNotIn("Surprise", extra.options)
        self.assertNotIn("Disgust", extra.options)
        extra.select("Sadness").run()
        self.assertEqual(app.selectbox(key="emotion_detail").value, "Love")
        self.assertFalse(app.exception)
        app.selectbox(key="emotion_detail").select("Disgust").run()
        self.assertFalse(app.radio)
        self.assertFalse(app.info)
        self.assertFalse(any("Reading the table" in item.value for item in app.markdown))
        self.assertTrue(any("Disgust" in item.proto.body and "TP" in item.proto.body
                            for item in app.tabs[1].get("html")))
        app.switch_page("app_pages/room.py").run()
        self.assertEqual(app.text_area[0].value, "Draf uji navigasi")
        self.assertEqual(app.button[0].label, "Send letter")

    @patch("src.covers.cover_url", side_effect=requests.Timeout)
    def test_letters(self, lookup):
        app = AppTest.from_file("app.py", default_timeout=120).run()

        self.assertFalse(app.text_area)
        welcome = " ".join(el.proto.body for el in app.get("html"))
        self.assertIn(">Masuk<", welcome)
        self.assertIn("Bangunkan kucing", welcome)
        self.assertIn(">Radio<", welcome)
        self.assertIn("Kembali ke kamar", welcome)
        self.assertIn("Buka surat", welcome)
        self.assertNotIn("Pilih lagu", welcome)
        self.assertNotIn("picker.click()", welcome)
        self.assertEqual(app.button(key="start").label, "Tulis surat")
        app.button(key="start").click().run()
        self.assertTrue(app.session_state.writing)

        def send(text):
            app.text_area[0].set_value(text)
            app.button[0].click().run()
            self.assertFalse(app.exception)
            self.assertFalse(app.error)

        for text in ["  ", "🥹💔", "123!!"]:
            send(text)
            self.assertTrue(app.warning)
            self.assertNotIn("results", app.session_state)
        send("Aku salting banget digombalin 🥹")
        self.assertEqual(app.session_state.room_mood, "love")
        self.assertEqual(app.button(key="start").label, "Tulis surat baru")
        _, results = app.session_state.results
        self.assertEqual(len(results), 2)
        urls = []
        for _, ranked, labels, songs, warning in results:
            self.assertEqual(len(ranked), 6)
            self.assertTrue(labels)
            self.assertFalse(warning)
            self.assertEqual(len(songs), 5)
            self.assertFalse(any(s['cover'] for s in songs))
            urls.extend(s['url'] for s in songs)
        self.assertEqual(len(set(urls)), 10)
        self.assertTrue(lookup.called)
        app.selectbox[0].select("English").run()
        self.assertEqual(app.session_state.room_mood, "love")
        self.assertEqual(app.button[0].label, "Send letter")
        self.assertEqual(app.button(key="start").label, "Write new letter")
        self.assertEqual(app.session_state.results[1], results)
        app.button(key="start").click().run()
        self.assertNotIn("results", app.session_state)
        self.assertEqual(app.text_area[0].value, "")
        def check_previous():
            rendered = "".join(el.proto.body for el in app.get("html"))
            self.assertIn("Song recommendations from your previous letter", rendered)
            self.assertNotIn('id="songs"', rendered)
            for url in urls:
                self.assertIn(url, rendered)
        check_previous()
        app.text_area[0].set_value("A draft").run()
        check_previous()
        send("123")
        check_previous()
        self.assertEqual(app.session_state.room_mood, "love")
        lookup.side_effect = None
        lookup.return_value = "https://i.scdn.co/image/test-cover"
        send(" aku mencintai pacarku")
        translation, predictions = app.session_state.results
        self.assertEqual(app.session_state.last_recommendations, predictions)
        self.assertTrue(translation)
        self.assertTrue(all(song.get("cover") == lookup.return_value
                            for _, _, _, tracks, _ in predictions for song in tracks))
        for _, _, labels, *_ in predictions:
            self.assertIn("love", labels)
        app.button(key="start").click().run()
        send("I am very happy " * 50)
        self.assertIsNone(app.session_state.results[0])
        self.assertIn("32", app.info[0].value)
        app.selectbox[1].select(0.55).run()
        self.assertNotIn("results", app.session_state)
        send("I love my friends & family! <3")
        self.assertFalse(app.info)
        self.assertTrue(app.session_state.results[1])
        with patch("src.recommender.load_catalog", side_effect=FileNotFoundError):
            send("Today was good.")
            for result in app.session_state.results[1]:
                self.assertEqual(result[-1], "catalog_error")
