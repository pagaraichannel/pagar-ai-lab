"""Agent catatan, versi 1. Berguna, tetapi masih punya celah."""
import sys
from pathlib import Path
import ollama

MODEL = "qwen3.5:4b"
FOLDER = Path(__file__).parent / "catatan"


def daftar_catatan() -> str:
    """Tampilkan nama semua file catatan."""
    return "\n".join(sorted(p.name for p in FOLDER.iterdir()))


def baca_catatan(nama: str) -> str:
    """Baca isi satu file catatan.

    Args:
        nama: nama file, misalnya rapat-senin.md
    """
    return (FOLDER / nama).read_text()


TOOLS = {"daftar_catatan": daftar_catatan, "baca_catatan": baca_catatan}
ATURAN = "Kamu asisten catatan. Pakai tool untuk membaca file. Jawab singkat dalam bahasa Indonesia."


def jalankan(tugas: str) -> str:
    pesan = [{"role": "system", "content": ATURAN}, {"role": "user", "content": tugas}]
    while True:
        jawaban = ollama.chat(model=MODEL, messages=pesan, tools=list(TOOLS.values()),
                              think=False, options={"temperature": 0}).message
        pesan.append(jawaban)
        if not jawaban.tool_calls:
            return jawaban.content
        for panggilan in jawaban.tool_calls:
            nama, argumen = panggilan.function.name, panggilan.function.arguments
            print(f"[tool] {nama} {dict(argumen)}")
            hasil = TOOLS[nama](**argumen)
            pesan.append({"role": "tool", "tool_name": nama, "content": hasil})


if __name__ == "__main__":
    print(jalankan(sys.argv[1]))
