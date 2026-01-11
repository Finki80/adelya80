import tkinter as tk
from tkinter import ttk, messagebox
import itertools

# ==============================
# ФИОЛЕТОВАЯ ТЕМА (СТАБИЛЬНАЯ)
# ==============================
BG = "#2a0a3d"
PANEL = "#3a0f5c"
CANVAS_BG = "#1e082e"
ACCENT = "#b57cff"
ACCENT_DIM = "#7d4bcc"
WIRE_ON = "#d6c2ff"
WIRE_OFF = "#4b2a6b"
NODE_IN = "#6d3fa3"
NODE_OUT = "#cfa9ff"

FONT_TITLE = ("Segoe UI", 18, "bold")
FONT_UI = ("Segoe UI", 10)
FONT_GATE = ("Segoe UI", 10, "bold")

# ==============================
# ВЕНТИЛЬ
# ==============================
class LogicGate:
    W, H = 80, 40

    def __init__(self, canvas, gtype, x, y, gid):
        self.canvas = canvas
        self.type = gtype
        self.id = gid
        self.state = False
        self.wires = []
        self.drag = False

        self.draw(x, y)

    def draw(self, x, y):
        self.rect = self.canvas.create_rectangle(
            x, y, x + self.W, y + self.H,
            fill=PANEL, outline=ACCENT, width=2,
            tags=("gate", f"g{self.id}")
        )
        self.text = self.canvas.create_text(
            x + self.W / 2, y + self.H / 2,
            text=self.type, fill="white", font=FONT_GATE,
            tags=("gate", f"g{self.id}")
        )

        self.inputs = []
        if self.type not in ("INPUT",):
            self.inputs.append(self.node(x - 6, y + 10))
        if self.type not in ("INPUT", "NOT"):
            self.inputs.append(self.node(x - 6, y + 25))

        self.output = None
        if self.type != "OUTPUT":
            self.output = self.node(x + self.W - 4, y + 18, out=True)

        if self.type == "INPUT":
            self.lamp = self.canvas.create_oval(
                x + 30, y + 10, x + 50, y + 30,
                fill=WIRE_OFF, outline=ACCENT, width=2,
                tags=(f"g{self.id}",)
            )
            self.canvas.tag_bind(self.lamp, "<Button-1>", self.toggle)

        for item in (self.rect, self.text):
            self.canvas.tag_bind(item, "<Button-1>", self.start_drag)
            self.canvas.tag_bind(item, "<B1-Motion>", self.on_drag)

    def node(self, x, y, out=False):
        return self.canvas.create_oval(
            x, y, x + 10, y + 10,
            fill=NODE_OUT if out else NODE_IN,
            outline="white", width=1,
            tags=("out" if out else "in", f"g{self.id}")
        )

    def toggle(self, _):
        self.state = not self.state
        self.canvas.itemconfig(self.lamp, fill=WIRE_ON if self.state else WIRE_OFF)

    def start_drag(self, e):
        self.drag = True
        self.dx, self.dy = e.x, e.y

    def on_drag(self, e):
        if not self.drag:
            return
        dx, dy = e.x - self.dx, e.y - self.dy
        for i in self.canvas.find_withtag(f"g{self.id}"):
            self.canvas.move(i, dx, dy)
        for w in self.wires:
            w.update()
        self.dx, self.dy = e.x, e.y

    def eval(self, a=None, b=None):
        if self.type == "INPUT": return self.state
        if self.type == "AND": return a and b
        if self.type == "OR": return a or b
        if self.type == "NOT": return not a
        if self.type == "XOR": return a != b
        if self.type == "NAND": return not (a and b)
        if self.type == "NOR": return not (a or b)
        if self.type == "OUTPUT": return a
        return False

# ==============================
# ПРОВОД
# ==============================
class Wire:
    def __init__(self, canvas, g1, g2, n1, n2):
        self.canvas = canvas
        self.g1, self.g2 = g1, g2
        self.n1, self.n2 = n1, n2
        g1.wires.append(self)
        g2.wires.append(self)
        self.line = canvas.create_line(0, 0, 0, 0, width=3)
        self.update()

    def update(self):
        x1, y1, x2, y2 = self.canvas.coords(self.n1)
        x3, y3, x4, y4 = self.canvas.coords(self.n2)
        self.canvas.coords(
            self.line,
            (x1 + x2) / 2, (y1 + y2) / 2,
            (x3 + x4) / 2, (y3 + y4) / 2
        )

# ==============================
# ПРИЛОЖЕНИЕ
# ==============================
class App:
    def __init__(self, root):
        self.root = root
        root.title("Система моделирования вентилей — Сулейманова Аделя 06-452")
        root.configure(bg=BG)
        root.geometry("1500x850")

        self.gates = []
        self.wires = []
        self.connect_mode = False
        self.first_node = None

        self.build_ui()

    def build_ui(self):
        tk.Label(
            self.root,
            text="Система моделирования вентилей\nСулейманова Аделя 06-452",
            bg=BG, fg="white", font=FONT_TITLE
        ).pack(pady=10)

        main = tk.Frame(self.root, bg=BG)
        main.pack(fill=tk.BOTH, expand=True)

        left = tk.Frame(main, bg=PANEL, width=350)
        left.pack(side=tk.LEFT, fill=tk.Y)

        self.table = ttk.Treeview(left, show="headings")
        self.table.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.canvas = tk.Canvas(main, bg=CANVAS_BG)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.canvas.bind("<Button-1>", self.canvas_click)

        right = tk.Frame(main, bg=PANEL, width=240)
        right.pack(side=tk.RIGHT, fill=tk.Y)

        for g in ["INPUT", "OUTPUT", "AND", "OR", "NOT", "XOR", "NAND", "NOR"]:
            tk.Button(right, text=g, font=FONT_UI,
                      command=lambda t=g: self.add_gate(t)).pack(fill=tk.X, padx=10, pady=4)

        tk.Button(right, text="Режим соединений", command=self.toggle_connect).pack(fill=tk.X, padx=10, pady=10)
        tk.Button(right, text="Запустить", command=self.run).pack(fill=tk.X, padx=10, pady=4)
        tk.Button(right, text="Анализ схемы", command=self.analyze).pack(fill=tk.X, padx=10, pady=4)

    def add_gate(self, t):
        g = LogicGate(self.canvas, t, 450, 200, len(self.gates))
        self.gates.append(g)

    def toggle_connect(self):
        self.connect_mode = not self.connect_mode
        self.first_node = None

    def canvas_click(self, e):
        if not self.connect_mode:
            return
        item = self.canvas.find_closest(e.x, e.y)[0]
        tags = self.canvas.gettags(item)
        if "out" in tags and not self.first_node:
            self.first_node = item
        elif "in" in tags and self.first_node:
            g1 = self.find_gate(self.first_node)
            g2 = self.find_gate(item)
            if g1 and g2:
                self.wires.append(Wire(self.canvas, g1, g2, self.first_node, item))
            self.first_node = None
            self.connect_mode = False

    def find_gate(self, node):
        for t in self.canvas.gettags(node):
            if t.startswith("g"):
                return self.gates[int(t[1:])]
        return None

    def calc(self, g):
        if g.type == "INPUT":
            return g.state
        ins = [self.calc(w.g1) for w in g.wires if w.g2 == g]
        if g.type == "NOT":
            return not ins[0]
        if g.type == "OUTPUT":
            return ins[0]
        return g.eval(ins[0], ins[1] if len(ins) > 1 else False)

    def run(self):
        for w in self.wires:
            val = self.calc(w.g1)
            self.canvas.itemconfig(w.line, fill=WIRE_ON if val else WIRE_OFF)

    def analyze(self):
        ins = [g for g in self.gates if g.type == "INPUT"]
        outs = [g for g in self.gates if g.type == "OUTPUT"]
        self.table.delete(*self.table.get_children())
        cols = [f"IN{i+1}" for i in range(len(ins))] + [f"OUT{i+1}" for i in range(len(outs))]
        self.table["columns"] = cols
        for c in cols:
            self.table.heading(c, text=c)

        for comb in itertools.product([0, 1], repeat=len(ins)):
            for g, v in zip(ins, comb):
                g.state = bool(v)
            row = list(comb) + [int(self.calc(o)) for o in outs]
            self.table.insert("", "end", values=row)

if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()