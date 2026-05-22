import re

class Engine:
    def __init__(self):
        # Database menu (contoh)
        self.menu_data = {
            "kopi": {"price": 15000, "emoji": "☕", "desc": "Kopi hitam klasik"},
            "latte": {"price": 20000, "emoji": "🥛", "desc": "Espresso dengan susu steamed"},
            "teh": {"price": 10000, "emoji": "🍵", "desc": "Teh melati hangat"},
            "espresso": {"price": 18000, "emoji": "⚡", "desc": "Shot kopi murni pekat"}
        }

        # Regex Patterns
        menu_keys = "|".join(self.menu_data.keys())
        self.re_menu = rf"\b({menu_keys})\b"
        self.re_split = r",|\b(dan|lalu)\b"

        # Regex jumlah
        self.re_qty = r"(\d+)"

        # Regex intent
        self.re_cancel_all = r"\b(batalkan semua|hapus semua|reset keranjang|kosongkan)\b"
        self.re_reduce = r"\b(batalkan|kurangi|tidak jadi|hapus|cancel)\b"

    def _parse_single_segment(self, text):
        """
        Memproses satu potongan kalimat (misal: '2 teh')
        """
        text = text.lower().strip()

        # Cari item
        item_match = re.search(self.re_menu, text)
        if not item_match:
            return None

        item_key = item_match.group(1)

        # Cari jumlah (default = 1)
        qty_match = re.search(self.re_qty, text)
        qty = int(qty_match.group(1)) if qty_match else 1

        return {
            "item": item_key,
            "qty": qty,
            "price": self.menu_data[item_key]["price"],
            "emoji": self.menu_data[item_key]["emoji"]
        }

    def parse_orders(self, full_text):
        """
        Memecah kalimat menjadi beberapa pesanan
        Contoh: "pesan teh 2, espresso 1"
        """
        segments = re.split(self.re_split, full_text)

        found_orders = []
        for segment in segments:
            segment = segment.strip()
            if segment:
                order = self._parse_single_segment(segment)
                if order:
                    found_orders.append(order)

        return found_orders

    def detect_intent(self, text):
        """
        Menentukan maksud user
        """
        text = text.lower()

        if re.search(r"\b(reset|ulang|batal semua)\b", text):
            return "RESET"

        if re.search(self.re_cancel_all, text):
            return "CANCEL_ALL"

        if re.search(self.re_reduce, text):
            return "REDUCE_ITEM"

        if re.search(r"\b(menu|daftar|apa saja|jual apa)\b", text):
            return "ASK_MENU"

        if re.search(r"\b(selesai|bayar|checkout|cukup)\b", text):
            return "CHECKOUT"

        if re.search(r"\b(ya|yes|oke|betul|setuju|lanjut)\b", text):
            return "YES"

        if re.search(r"\b(tidak|nggak|batal|no|salah)\b", text):
            return "NO"

        return "UNKNOWN"

    def print_menu(self):
        """
        Menampilkan menu
        """
        for key, val in self.menu_data.items():
            print(f"{val['emoji']} {key} - Rp{val['price']} ({val['desc']})")