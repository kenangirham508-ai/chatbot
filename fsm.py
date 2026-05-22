from enum import Enum, auto
from engine import Engine as NLPEngine


# State chatbot
class State(Enum):
    IDLE = auto()
    ORDERING = auto()
    CONFIRMATION = auto()
    PAYMENT = auto()


class CoffeeFSM:
    def __init__(self):
        self.state = State.IDLE
        self.nlp = NLPEngine()
        self.cart = []
        self.response = ""

    def get_response(self):
        return self.response

    def calculate_total(self):
        return sum(item["price"] * item["qty"] for item in self.cart)

    def get_menu_text(self):
        teks_menu = "📋 Daftar Menu Coffee\n"
        for key, data in self.nlp.menu_data.items():
            teks_menu += f"{data['emoji']} {key.capitalize()} - Rp{data['price']} ({data['desc']})\n"
        teks_menu += "\nSilakan ketik pesanan Anda (contoh: 'Pesan 2 teh, 1 espresso')"
        return teks_menu

    def reduce_cart(self, item_to_reduce, qty_to_remove):
        found = False
        message = ""

        for item in self.cart:
            if item["item"] == item_to_reduce:
                found = True
                if item["qty"] <= qty_to_remove:
                    self.cart.remove(item)
                    message = f"{item_to_reduce} telah dihapus dari keranjang."
                else:
                    item["qty"] -= qty_to_remove
                    message = f"{item_to_reduce} dikurangi {qty_to_remove}, sisa {item['qty']}"
                break

        if not found:
            message = f"{item_to_reduce} tidak ditemukan di keranjang."

        return message

    def step(self, user_input):
        user_input = user_input.strip()
        intent = self.nlp.detect_intent(user_input)

        # RESET SYSTEM
        if intent == "RESET":
            self.__init__()
            self.response = "Sistem di-reset. Halo! Mau pesan apa?"
            return

        # ======================
        # STATE: IDLE
        # ======================
        if self.state == State.IDLE:
            self.state = State.ORDERING
            self.response = "Halo! Mau pesan apa hari ini? Ketik 'menu' untuk melihat pilihan."
            return

        # ======================
        # STATE: ORDERING
        # ======================
        elif self.state == State.ORDERING:

            if intent == "ASK_MENU":
                self.response = self.get_menu_text()
                return

            elif intent == "CANCEL_ALL":
                self.cart = []
                self.response = "Keranjang telah dikosongkan."
                return

            elif intent == "REDUCE_ITEM":
                items = self.nlp.parse_orders(user_input)
                if items:
                    results = []
                    for item in items:
                        msg = self.reduce_cart(item["item"], item["qty"])
                        results.append(msg)
                    self.response = "\n".join(results)
                else:
                    self.response = "Item tidak ditemukan untuk dikurangi."
                return

            elif intent == "CHECKOUT":
                if not self.cart:
                    self.response = "Keranjang masih kosong."
                else:
                    total = self.calculate_total()
                    self.state = State.CONFIRMATION
                    self.response = f"Total: Rp{total}. Lanjut bayar? (Ya/Tidak)"
                return

            else:
                new_orders = self.nlp.parse_orders(user_input)
                if new_orders:
                    for order in new_orders:
                        existing = next((i for i in self.cart if i["item"] == order["item"]), None)
                        if existing:
                            existing["qty"] += order["qty"]
                        else:
                            menu_info = self.nlp.menu_data[order["item"]]
                            order_updated = {
                                "item": order["item"],
                                "qty": order["qty"],
                                "price": menu_info["price"],
                                "emoji": menu_info["emoji"]
                            }
                            self.cart.append(order_updated)

                    self.response = "Pesanan ditambahkan ke keranjang."
                else:
                    self.response = "Pesanan tidak dikenali. Contoh: 'pesan 1 kopi'"
                return

        # ======================
        # STATE: CONFIRMATION
        # ======================
        elif self.state == State.CONFIRMATION:

            if intent == "YES":
                self.state = State.PAYMENT
                self.response = "Silakan lakukan pembayaran."
            elif intent == "NO":
                self.state = State.ORDERING
                self.response = "Baik, silakan lanjutkan pesanan."
            else:
                self.response = "Jawab 'Ya' atau 'Tidak'."
            return

        # ======================
        # STATE: PAYMENT
        # ======================
        elif self.state == State.PAYMENT:
            total = self.calculate_total()
            self.response = f"Terima kasih! Pembayaran Rp{total} diterima. Pesanan diproses."
            self.state = State.IDLE
            self.cart = []
            return