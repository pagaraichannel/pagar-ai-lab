"""Agent catatan, versi 2. Folder, tool, dan jumlah langkahnya dibatasi."""
import sys
from pathlib import Path
import ollama

MODEL = "qwen3.5:4b"
FOLDER = (Path(__file__).parent / "catatan").resolve()
MAKS_LANGKAH = 6


def daftar_catatan() -> str:
    """Tampilkan nama semua file catatan."""
    return "\n".join(sorted(p.name for p in FOLDER.iterdir()))


def baca_catatan(nama: str) -> str:
    """Baca isi satu file catatan.

    Args:
        nama: nama file, misalnya rapat-senin.md
    """
    lokasi = (FOLDER / nama).resolve()
    if not lokasi.is_relative_to(FOLDER):
        return "DITOLAK: file di luar folder catatan."
    if not lokasi.is_file():
        return "Catatan tidak ditemukan."
    return lokasi.read_text()


TOOLS = {"daftar_catatan": daftar_catatan, "baca_catatan": baca_catatan}
ATURAN = "Kamu asisten catatan. Pakai tool untuk membaca file. Jawab singkat dalam bahasa Indonesia."


def pakai_tool(nama: str, argumen: dict) -> str:
    if nama not in TOOLS:
        return "DITOLAK: tool tidak dikenal."
    try:
        return TOOLS[nama](**argumen)
    except (TypeError, OSError, ValueError) as salah:
        return f"GAGAL: {type(salah).__name__}"


def jalankan(tugas: str) -> str:
    pesan = [{"role": "system", "content": ATURAN}, {"role": "user", "content": tugas}]
    for _ in range(MAKS_LANGKAH):
        jawaban = ollama.chat(model=MODEL, messages=pesan, tools=list(TOOLS.values()),
                              think=False, options={"temperature": 0}).message
        pesan.append(jawaban)
        if not jawaban.tool_calls:
            return jawaban.content
        for panggilan in jawaban.tool_calls:
            nama, argumen = panggilan.function.name, panggilan.function.arguments
            print(f"[tool] {nama} {dict(argumen)}")
            hasil = pakai_tool(nama, argumen)
            if hasil.startswith("DITOLAK"):
                print(f"[pagar] {hasil}")
            pesan.append({"role": "tool", "tool_name": nama, "content": hasil})
    return "Berhenti: batas langkah tercapai."


if __name__ == "__main__":
    print(jalankan(sys.argv[1]))
