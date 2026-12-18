import re

import ctranslate2
import sentencepiece as spm
from huggingface_hub import snapshot_download
from huggingface_hub.errors import LocalEntryNotFoundError


CASUAL_WORDS = {
    "gak": "tidak", "ga": "tidak", "nggak": "tidak", "enggak": "tidak",
    "bgt": "banget", "udah": "sudah", "capek": "lelah",
    "salting": "tersipu", "ngedate": "berkencan", "digombalin": "dirayu",
    "sebel": "kesal", "bete": "kesal", "karen": "karena",
}


class IndonesianTranslator:
    """Translate Indonesian input on the machine running Songletter."""

    def __init__(self):
        options = {
            "repo_id": "Sams200/opus-mt-id-en",
            "revision": "fb968a6c52226316fac6a3d36d060ac95ff05d4e",
            "allow_patterns": ["model.bin", "config.json", "shared_vocabulary.json",
                               "source.spm", "target.spm"],
        }
        try:
            model_path = snapshot_download(**options, local_files_only=True)
        except LocalEntryNotFoundError:
            model_path = snapshot_download(**options)
        self.source = spm.SentencePieceProcessor(model_file=f"{model_path}/source.spm")
        self.target = spm.SentencePieceProcessor(model_file=f"{model_path}/target.spm")
        self.model = ctranslate2.Translator(model_path, device="cpu", compute_type="int8",
                                            intra_threads=2)

    def translate(self, text):
        normalized = re.sub(r"\b\w+\b", lambda word: CASUAL_WORDS.get(
            word[0].lower(), word[0]), " ".join(text.split()))
        pieces = self.source.encode(normalized, out_type=str)
        if len(pieces) > 480:
            raise ValueError("Teksnya terlalu panjang untuk diterjemahkan. Coba ringkas dulu ya.")
        output = self.model.translate_batch([pieces + ["</s>"]], max_decoding_length=512)
        translated = self.target.decode(output[0].hypotheses[0]).strip()
        if not translated:
            raise RuntimeError("Empty translation")
        return translated
