import tkinter as tk
from tkinter import ttk, messagebox
import difflib
import re
import random

try:
    from intents import intents
except Exception as e:
    intents = []
    load_error = str(e)
else:
    load_error = None


def normalize(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def find_best_intent(user_input: str, threshold: float = 0.58):
    if not intents:
        return None, 0.0
    u = normalize(user_input)
    best_score = 0.0
    best_answer = None
    for intent in intents:
        for q in intent.get("questions", []):
            qn = normalize(q)
            score = difflib.SequenceMatcher(None, u, qn).ratio()
            if score > best_score:
                best_score = score
                best_answer = intent.get("answer")
    if best_score >= threshold:
        return best_answer, best_score
    u_tokens = set(u.split())
    for intent in intents:
        for q in intent.get("questions", []):
            q_tokens = set(normalize(q).split())
            overlap = len(u_tokens & q_tokens)
            denom = max(1, len(q_tokens))
            score = overlap / denom
            if score > best_score:
                best_score = score
                best_answer = intent.get("answer")
    if best_score > 0:
        return best_answer, best_score
    return None, 0.0


def get_response(user_input: str) -> str:
    ans, score = find_best_intent(user_input)
    if ans:
        return ans
    if not intents:
        return "Error: no se cargaron preguntas/respuestas. Verifica intents.py."
    return ("Lo siento, no tengo una respuesta preparada para esa pregunta. "
            "Prueba con palabras clave: 'admisiones', 'becas', 'carreras', 'horario' o usa 'Ver ejemplos'.")


PALETTE = {
    "bg": "#F4F7FA",
    "panel": "#FFFFFF",
    "card": "#FFFFFF",
    "user": "#3B82F6",
    "text": "#0B2545",
    "muted": "#4B6B82",
    "accent": "#16A085",
    "entry_bg": "#EEF6F8",
    "bubble_border": "#E3EDF3"
}


def style_button(btn):
    def on_enter(e):
        try:
            btn['bg'] = '#dff2ee'
        except Exception:
            pass

    def on_leave(e):
        try:
            btn['bg'] = PALETTE['card']
        except Exception:
            pass

    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)


class ScrollableFrame(ttk.Frame):
    def __init__(self, container, *args, **kwargs):
        super().__init__(container, *args, **kwargs)
        canvas = tk.Canvas(self, bg=PALETTE['bg'], highlightthickness=0)
        self.canvas = canvas
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        self.scrollable_frame = ttk.Frame(canvas, style="Card.TFrame")

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def scroll_to_bottom(self, smooth: bool = True):
        if not smooth:
            self.canvas.yview_moveto(1.0)
            return

        def step(count=6):
            if count <= 0:
                return
            cur = self.canvas.yview()[0]
            target = min(1.0, cur + 0.12)
            self.canvas.yview_moveto(target)
            self.after(20, lambda: step(count - 1))

        step()


class ChatbotBeauty:
    def __init__(self, root):
        self.root = root
        root.title("Chatbot ITLA — Interactivo")
        root.configure(bg=PALETTE['bg'])
        root.geometry("980x620")
        root.minsize(820, 540)

        self.font_title = ("Segoe UI", 14, "bold")
        self.font_normal = ("Segoe UI", 11)
        self.font_small = ("Segoe UI", 9)
        self.font_mono = ("Consolas", 10)

        self.container = ttk.Frame(root)
        self.container.pack(fill="both", expand=True, padx=12, pady=12)

        self.left_panel = tk.Frame(self.container, bg=PALETTE['panel'], width=300, highlightbackground="#E6EEF6",
                                   highlightthickness=1)
        self.left_panel.pack(side="left", fill="y", padx=(0, 12), pady=0)
        self.left_panel.pack_propagate(False)

        self.right_panel = tk.Frame(self.container, bg=PALETTE['bg'])
        self.right_panel.pack(side="left", fill="both", expand=True)

        self.build_left()
        self.build_right()

        if load_error:
            messagebox.showwarning("intents.py — error", f"No se pudo importar 'intents.py':\n\n{load_error}")

    def build_left(self):
        tk.Label(self.left_panel, text="Tópicos", bg=PALETTE['panel'],
                 fg=PALETTE['text'], font=self.font_title).pack(anchor="nw", padx=14, pady=(12, 6))

        self.lb_topics = tk.Listbox(self.left_panel, bg=PALETTE['panel'], fg=PALETTE['text'],
                                    highlightthickness=0, bd=0, activestyle='none', font=self.font_normal,
                                    selectbackground=PALETTE['accent'], selectforeground="#FFFFFF")
        self.lb_topics.pack(fill="both", expand=True, padx=12, pady=(0, 8))

        self.populate_topics()

        btn_frame = tk.Frame(self.left_panel, bg=PALETTE['panel'])
        btn_frame.pack(fill="x", padx=10, pady=6)

        btn_examples = tk.Button(btn_frame, text="Ver ejemplos", bg=PALETTE['card'], fg=PALETTE['text'],
                                 relief="flat", padx=8, pady=6, command=self.open_examples_slide)
        btn_examples.pack(side="left", fill="x", expand=True, padx=(0, 6))
        style_button(btn_examples)

        btn_clear = tk.Button(btn_frame, text="Limpiar", bg=PALETTE['card'], fg=PALETTE['text'],
                              relief="flat", padx=8, pady=6, command=self.clear_chat)
        btn_clear.pack(side="left", fill="x", expand=True, padx=(6, 0))
        style_button(btn_clear)

        help_lbl = tk.Label(self.left_panel, text="Consejos rápidos",
                            bg=PALETTE['panel'], fg=PALETTE['muted'], font=self.font_small)
        help_lbl.pack(anchor="nw", padx=12, pady=(8, 4))
        tips = ("• Escribe preguntas en español.\n"
                "• Prueba: '¿dónde está el ITLA?'\n"
                "• Usa 'Ver ejemplos' para enviar variantes.")
        tk.Label(self.left_panel, text=tips, justify="left",
                 bg=PALETTE['panel'], fg=PALETTE['muted'], font=self.font_small).pack(anchor="nw", padx=12)

    def populate_topics(self):
        self.lb_topics.delete(0, tk.END)
        if not intents:
            self.lb_topics.insert(tk.END, "(No hay tópicos cargados)")
            return
        for idx, intent in enumerate(intents, start=1):
            title = intent.get("questions", ["(sin preguntas)"])[0]
            self.lb_topics.insert(tk.END, f"{idx}. {title}")

    def build_right(self):
        header = tk.Frame(self.right_panel, bg=PALETTE['bg'])
        header.pack(fill="x", pady=(0, 6))
        tk.Label(header, text="Chatbot ITLA", bg=PALETTE['bg'],
                 fg=PALETTE['accent'], font=self.font_title).pack(side="left", padx=(4, 0))
        tk.Label(header, text="— Pregunta lo que necesites", bg=PALETTE['bg'],
                 fg=PALETTE['muted'], font=self.font_small).pack(side="left", padx=(8, 0))

        chat_container = tk.Frame(self.right_panel, bg=PALETTE['bg'])
        chat_container.pack(fill="both", expand=True)

        self.scroll_frame = ScrollableFrame(chat_container)
        self.scroll_frame.pack(fill="both", expand=True, padx=(0, 6), pady=(0, 6))

        input_frame = tk.Frame(self.right_panel, bg=PALETTE['entry_bg'], height=64)
        input_frame.pack(fill="x", pady=(8, 0))
        input_frame.pack_propagate(False)

        self.entry_var = tk.StringVar()
        self.entry = tk.Entry(input_frame, textvariable=self.entry_var, font=self.font_normal,
                              bg=PALETTE['entry_bg'], fg=PALETTE['text'], insertbackground=PALETTE['text'],
                              relief="flat")
        self.entry.pack(side="left", fill="x", expand=True, padx=(12, 10), pady=12)
        self.entry.bind("<Return>", lambda e: self.on_send())

        send_btn = tk.Button(input_frame, text="Enviar", bg=PALETTE['accent'], fg="#FFFFFF",
                             relief="flat", padx=12, command=self.on_send)
        send_btn.pack(side="left", padx=(0, 10), pady=8)
        style_button(send_btn)

        ex_btn = tk.Button(input_frame, text="Ejemplo", bg=PALETTE['card'], fg=PALETTE['text'],
                           relief="flat", padx=12, command=self.insert_quick_example)
        ex_btn.pack(side="left", padx=(0, 10), pady=8)
        style_button(ex_btn)

        self.post_bot_message("¡Hola! Soy el Chatbot del ITLA 💬\n"
                              "Consulta temas, prueba con ejemplos o escribe tu propia pregunta.")

    def add_bubble(self, text, who="bot"):
        parent = self.scroll_frame.scrollable_frame
        row = tk.Frame(parent, bg=PALETTE['bg'])
        row.pack(fill="x", pady=8, padx=8)

        if who == "user":
            bubble = tk.Label(row, text=text, bg=PALETTE['user'], fg="#FFFFFF",
                              font=self.font_normal, wraplength=520, justify="left",
                              padx=12, pady=8, bd=1, relief="flat")
            bubble.pack(anchor="e", padx=(50, 6))
            bubble.config(borderwidth=0)
        else:
            bubble_frame = tk.Frame(row, bg=PALETTE['card'], highlightbackground=PALETTE['bubble_border'],
                                    highlightthickness=1)
            bubble_frame.pack(anchor="w", padx=(6, 50))
            bubble = tk.Label(bubble_frame, text=text, bg=PALETTE['card'], fg=PALETTE['text'],
                              font=self.font_normal, wraplength=520, justify="left",
                              padx=12, pady=8, bd=0, relief="flat")
            bubble.pack(fill="both", expand=True)

        self.animate_pop(bubble)
        self.scroll_frame.scroll_to_bottom(smooth=True)

    def animate_pop(self, widget, steps=6):
        try:
            orig_padx = int(widget.cget("padx"))
            orig_pady = int(widget.cget("pady"))
        except Exception:
            orig_padx, orig_pady = 12, 8

        def step(i):
            if i <= 0:
                try:
                    widget.configure(padx=orig_padx, pady=orig_pady)
                except Exception:
                    pass
                return
            try:
                widget.configure(padx=int(orig_padx * (1 + 0.03 * i)),
                                 pady=int(orig_pady * (1 + 0.03 * i)))
            except Exception:
                pass
            widget.after(14, lambda: step(i - 1))

        step(steps)

    def post_user_message(self, text):
        if not text.strip():
            return
        self.add_bubble(text, who="user")

    def post_bot_message(self, text, typing_delay=18):
        typing_frame = tk.Frame(self.scroll_frame.scrollable_frame, bg=PALETTE['bg'])
        typing_frame.pack(fill="x", pady=6, padx=8)
        indicator = tk.Label(typing_frame, text="Chatbot está escribiendo", bg=PALETTE['card'],
                             fg=PALETTE['muted'], font=self.font_small, padx=10, pady=6)
        indicator.pack(anchor="w", padx=(6, 50))

        def animate_dots(count=0):
            dots = "." * (count % 4)
            indicator.config(text=f"Chatbot está escribiendo{dots}")
            if indicator.winfo_exists():
                indicator.after(420, lambda: animate_dots(count + 1))

        animate_dots()

        total_ms = 300 + min(len(text) * 10, 1200)
        self.root.after(total_ms, lambda: self._reveal_bot_answer(typing_frame, text, typing_delay))
        self.scroll_frame.scroll_to_bottom(smooth=True)

    def _reveal_bot_answer(self, typing_frame, full_text, typing_delay):
        if typing_frame.winfo_exists():
            typing_frame.destroy()
        parent = self.scroll_frame.scrollable_frame
        row = tk.Frame(parent, bg=PALETTE['bg'])
        row.pack(fill="x", pady=8, padx=8)
        bubble_frame = tk.Frame(row, bg=PALETTE['card'], highlightbackground=PALETTE['bubble_border'],
                                highlightthickness=1)
        bubble_frame.pack(anchor="w", padx=(6, 50))
        bubble = tk.Label(bubble_frame, text="", bg=PALETTE['card'], fg=PALETTE['text'],
                          font=self.font_normal, wraplength=520, justify="left",
                          padx=12, pady=8, bd=0, relief="flat")
        bubble.pack(fill="both", expand=True)
        self.scroll_frame.scroll_to_bottom(smooth=True)

        def type_char(i=0):
            if i > len(full_text):
                return
            bubble.config(text=full_text[:i])
            self.scroll_frame.scroll_to_bottom(smooth=False)
            bubble.after(typing_delay, lambda: type_char(i + 1))

        type_char(1)
        self.root.after(len(full_text) * typing_delay + 120, lambda: self.animate_pop(bubble))

    def on_send(self):
        text = self.entry_var.get().strip()
        if not text:
            return
        if text.lower() in ("salir", "exit", "quit"):
            self.root.quit()
            return
        self.post_user_message(text)
        self.entry_var.set("")
        resp = get_response(text)
        self.post_bot_message(resp, typing_delay=14)

    def clear_chat(self):
        for child in self.scroll_frame.scrollable_frame.winfo_children():
            child.destroy()
        self.post_bot_message("Chat reiniciado. Dime en qué puedo ayudarte.")

    def insert_quick_example(self):
        if not intents:
            messagebox.showinfo("Sin datos", "No se cargaron preguntas en intents.py.")
            return
        all_qs = [q for intent in intents for q in intent.get("questions", [])]
        if not all_qs:
            messagebox.showinfo("Sin ejemplos", "No hay preguntas definidas en intents.py.")
            return
        sample = random.choice(all_qs)
        self.entry_var.set(sample)

    def open_examples_slide(self):
        sel = self.lb_topics.curselection()
        if not intents:
            messagebox.showinfo("No hay datos", "No se cargaron preguntas/respuestas.")
            return
        idx = sel[0] if sel else random.randrange(len(intents))
        topic = intents[idx]
        qs = topic.get("questions", [])

        win = tk.Toplevel(self.root)
        win.overrideredirect(True)
        win.configure(bg=PALETTE['panel'])
        w, h = 540, 380
        rx = self.root.winfo_rootx()
        ry = self.root.winfo_rooty()
        rw = self.root.winfo_width()
        start_x = rx + rw + 10
        start_y = ry + 80
        win.geometry(f"{w}x{h}+{start_x}+{start_y}")

        title = tk.Label(win, text="Ejemplos de preguntas", bg=PALETTE['panel'],
                         fg=PALETTE['accent'], font=self.font_title)
        title.pack(anchor="nw", padx=14, pady=(12, 6))

        frame = tk.Frame(win, bg=PALETTE['panel'])
        frame.pack(fill="both", expand=True, padx=12, pady=6)
        for q in qs:
            b = tk.Button(frame, text=q, wraplength=480, justify="left", anchor="w",
                          bg=PALETTE['card'], fg=PALETTE['text'], relief="flat", padx=10, pady=8,
                          command=lambda txt=q: self._use_example_and_close(win, txt))
            b.pack(fill="x", pady=6)

        btn_close = tk.Button(win, text="Cerrar", command=lambda: self._slide_close(win),
                              bg=PALETTE['card'], fg=PALETTE['text'], relief="flat", padx=10)
        btn_close.pack(side="bottom", pady=10)

        end_x = rx + max(20, self.root.winfo_width() - w - 40)
        steps = 18
        dx = (start_x - end_x) / steps

        def slide(step=0):
            nonlocal start_x
            if step >= steps:
                win.geometry(f"{w}x{h}+{int(end_x)}+{start_y}")
                return
            start_x -= dx
            win.geometry(f"{w}x{h}+{int(start_x)}+{start_y}")
            win.after(12, lambda: slide(step + 1))

        slide()

    def _slide_close(self, win):
        geom = win.geometry().split('+')
        if len(geom) < 3:
            win.destroy();
            return
        w_h = geom[0]
        cur_x = int(geom[1]);
        cur_y = int(geom[2])
        end_x = cur_x + 600
        steps = 18
        dx = (end_x - cur_x) / steps

        def slide(step=0):
            nonlocal cur_x
            if step >= steps:
                win.destroy()
                return
            cur_x += dx
            win.geometry(f"{w_h}+{int(cur_x)}+{cur_y}")
            win.after(10, lambda: slide(step + 1))

        slide()

    def _use_example_and_close(self, win, txt):
        self.entry_var.set(txt)
        win.destroy()
        self.on_send()


# ----------------- Ejecutar aplicación -----------------

def main():
    root = tk.Tk()
    style = ttk.Style(root)
    try:
        style.theme_use('clam')
    except Exception:
        pass
    app = ChatbotBeauty(root)
    root.mainloop()


if __name__ == "__main__":
    main()
