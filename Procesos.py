import math
import tkinter as tk
from tkinter import ttk, messagebox

# ─────────────────────────────────────────
# EDOs
# ─────────────────────────────────────────
ODES = {
    "a) y' = x√y  |  y(1)=4  →  y(10)": {
        "f":  lambda x, y: x * math.sqrt(abs(y)),
        "x0": 1.0, "y0": 4.0, "xf": 10.0,
    },
    "b) y' = x²−3y  |  y(0)=1  →  y(15)": {
        "f":  lambda x, y: x**2 - 3*y,
        "x0": 0.0, "y0": 1.0, "xf": 15.0,
    },
    "c) y' = −y^(3/2)+1  |  y(0)=10  →  y(20)": {
        "f":  lambda x, y: -(abs(y)**1.5) + 1,
        "x0": 0.0, "y0": 10.0, "xf": 20.0,
    },
    "d) y' = y·tan(x)  |  y(0)=1  →  y(5)": {
        "f":  lambda x, y: y * math.tan(x),
        "x0": 0.0, "y0": 1.0, "xf": 5.0,
    },
    "e) y' = x+y²  |  y(1)=0  →  y(1.5)": {
        "f":  lambda x, y: x + y**2,
        "x0": 1.0, "y0": 0.0, "xf": 1.5,
    },
}

# ─────────────────────────────────────────
# MÉTODOS NUMÉRICOS
# ─────────────────────────────────────────
def euler_iters(f, x0, y0, h, n):
    rows = []
    x, y = x0, y0
    for i in range(n):
        fv = f(x, y)
        yn = y + h * fv
        rows.append((i, x, y, fv, None, None, None, None, yn))
        y, x = yn, round(x + h, 10)
    return rows

def euler_mod_iters(f, x0, y0, h, n):
    rows = []
    x, y = x0, y0
    for i in range(n):
        k1 = f(x, y)
        k2 = f(x + h, y + h * k1)
        yn = y + h * (k1 + k2) / 2
        rows.append((i, x, y, k1, k2, None, None, None, yn))
        y, x = yn, round(x + h, 10)
    return rows

def rk4_iters(f, x0, y0, h, n):
    rows = []
    x, y = x0, y0
    for i in range(n):
        k1 = f(x, y)
        k2 = f(x + h/2, y + h*k1/2)
        k3 = f(x + h/2, y + h*k2/2)
        k4 = f(x + h,   y + h*k3)
        yn = y + (h/6)*(k1 + 2*k2 + 2*k3 + k4)
        rows.append((i, x, y, k1, k2, k3, k4, None, yn))
        y, x = yn, round(x + h, 10)
    return rows

def final_value(f, x0, y0, xf, h, method):
    x, y = x0, y0
    n = round((xf - x0) / h)
    for _ in range(n):
        if method == "euler":
            y = y + h * f(x, y)
        elif method == "euler_mod":
            k1 = f(x, y); k2 = f(x+h, y+h*k1)
            y = y + h*(k1+k2)/2
        else:
            k1 = f(x, y)
            k2 = f(x+h/2, y+h*k1/2)
            k3 = f(x+h/2, y+h*k2/2)
            k4 = f(x+h,   y+h*k3)
            y = y + (h/6)*(k1+2*k2+2*k3+k4)
        x = round(x + h, 10)
    return y

# ─────────────────────────────────────────
# GUI
# ─────────────────────────────────────────
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Métodos Numéricos — EDOs")
        self.resizable(True, True)
        self.configure(bg="#f5f5f5")
        self._build()

    def _build(self):
        PAD = dict(padx=10, pady=5)
        BG  = "#f5f5f5"
        CARD = "#ffffff"
        ACCENT = "#2563eb"

        # ── Título ──────────────────────────────
        tk.Label(self, text="Métodos Numéricos para EDOs",
                 font=("Segoe UI", 16, "bold"), bg=BG, fg="#1e293b"
                 ).grid(row=0, column=0, columnspan=2, pady=(16,4), padx=16, sticky="w")
        tk.Label(self, text="Euler  ·  Euler Modificado  ·  Runge-Kutta 4",
                 font=("Segoe UI", 10), bg=BG, fg="#64748b"
                 ).grid(row=1, column=0, columnspan=2, padx=16, sticky="w")

        # ── Panel izquierdo (controles) ──────────
        ctrl = tk.Frame(self, bg=CARD, bd=0, relief="flat",
                        highlightbackground="#e2e8f0", highlightthickness=1)
        ctrl.grid(row=2, column=0, padx=16, pady=12, sticky="nsew")

        def lbl(parent, text, row, col=0, bold=False):
            font = ("Segoe UI", 10, "bold") if bold else ("Segoe UI", 10)
            tk.Label(parent, text=text, font=font, bg=CARD, fg="#374151",
                     anchor="w").grid(row=row, column=col, padx=12, pady=3, sticky="w")

        def entry(parent, row, default, width=14):
            var = tk.StringVar(value=str(default))
            e = tk.Entry(parent, textvariable=var, font=("Segoe UI", 10),
                         width=width, relief="solid", bd=1)
            e.grid(row=row, column=1, padx=12, pady=3, sticky="ew")
            return var

        # EDO selector
        lbl(ctrl, "EDO:", 0, bold=True)
        ode_names = list(ODES.keys())
        self.ode_var = tk.StringVar(value=ode_names[0])
        cb = ttk.Combobox(ctrl, textvariable=self.ode_var, values=ode_names,
                          state="readonly", font=("Segoe UI", 10), width=38)
        cb.grid(row=0, column=1, padx=12, pady=6, sticky="ew")
        cb.bind("<<ComboboxSelected>>", self._on_ode_change)

        # Parámetros editables
        lbl(ctrl, "x₀  (inicio):",  1)
        lbl(ctrl, "y₀  (condición inicial):", 2)
        lbl(ctrl, "xf  (punto a evaluar):", 3)
        lbl(ctrl, "h   (tamaño de paso):", 4)
        lbl(ctrl, "Iteraciones a mostrar:", 5)

        ode0 = ODES[ode_names[0]]
        self.x0_var  = entry(ctrl, 1, ode0["x0"])
        self.y0_var  = entry(ctrl, 2, ode0["y0"])
        self.xf_var  = entry(ctrl, 3, ode0["xf"])
        self.h_var   = entry(ctrl, 4, 0.1)
        self.n_var   = entry(ctrl, 5, 4, width=6)

        # Botón calcular
        btn = tk.Button(ctrl, text="Calcular  ▶",
                        font=("Segoe UI", 11, "bold"),
                        bg=ACCENT, fg="white", activebackground="#1d4ed8",
                        activeforeground="white", relief="flat", cursor="hand2",
                        padx=12, pady=7, command=self._calcular)
        btn.grid(row=6, column=0, columnspan=2, padx=12, pady=14, sticky="ew")

        # ── Panel derecho (resultados) ───────────
        right = tk.Frame(self, bg=BG)
        right.grid(row=2, column=1, padx=(0,16), pady=12, sticky="nsew")
        self.columnconfigure(1, weight=1)
        self.rowconfigure(2, weight=1)

        # Notebook (pestañas por método)
        self.nb = ttk.Notebook(right)
        self.nb.pack(fill="both", expand=True)

        style = ttk.Style()
        style.configure("TNotebook.Tab", font=("Segoe UI", 10))

        self.tabs = {}
        tab_names = {
            "euler":     "Euler",
            "euler_mod": "Euler Modificado",
            "rk4":       "Runge-Kutta 4",
        }
        for key, name in tab_names.items():
            frame = tk.Frame(self.nb, bg=CARD)
            self.nb.add(frame, text=name)
            self.tabs[key] = frame

        # Resultado final
        res_frame = tk.Frame(self, bg=CARD,
                             highlightbackground="#e2e8f0", highlightthickness=1)
        res_frame.grid(row=3, column=0, columnspan=2, padx=16, pady=(0,16), sticky="ew")

        tk.Label(res_frame, text="Valor aproximado en el punto final",
                 font=("Segoe UI", 10, "bold"), bg=CARD, fg="#374151"
                 ).grid(row=0, column=0, columnspan=6, padx=12, pady=(8,4), sticky="w")

        self.final_labels = {}
        for i, (key, name) in enumerate(tab_names.items()):
            tk.Label(res_frame, text=name+":", font=("Segoe UI", 9),
                     bg=CARD, fg="#64748b").grid(row=1, column=i*2, padx=(12,4), pady=(2,10), sticky="e")
            lv = tk.Label(res_frame, text="—", font=("Courier New", 11, "bold"),
                          bg=CARD, fg=ACCENT)
            lv.grid(row=1, column=i*2+1, padx=(0,24), pady=(2,10), sticky="w")
            self.final_labels[key] = lv

    def _on_ode_change(self, _=None):
        ode = ODES[self.ode_var.get()]
        self.x0_var.set(ode["x0"])
        self.y0_var.set(ode["y0"])
        self.xf_var.set(ode["xf"])

    def _calcular(self):
        try:
            ode = ODES[self.ode_var.get()]
            f   = ode["f"]
            x0  = float(self.x0_var.get())
            y0  = float(self.y0_var.get())
            xf  = float(self.xf_var.get())
            h   = float(self.h_var.get())
            n   = int(self.n_var.get())
            if h <= 0:          raise ValueError("h debe ser positivo")
            if n < 1:           raise ValueError("Iteraciones debe ser ≥ 1")
            if xf <= x0:        raise ValueError("xf debe ser mayor que x0")
        except ValueError as e:
            messagebox.showerror("Error en los valores", str(e))
            return

        total_iters = round((xf - x0) / h)
        n_show = min(n, total_iters)

        configs = {
            "euler":     (euler_iters(f, x0, y0, h, n_show),
                          ["i", "x", "yᵢ", "f(x,y)", "yᵢ₊₁"],
                          [0, 1, 2, 3, 8]),
            "euler_mod": (euler_mod_iters(f, x0, y0, h, n_show),
                          ["i", "x", "yᵢ", "k1", "k2", "yᵢ₊₁"],
                          [0, 1, 2, 3, 4, 8]),
            "rk4":       (rk4_iters(f, x0, y0, h, n_show),
                          ["i", "x", "yᵢ", "k1", "k2", "k3", "k4", "yᵢ₊₁"],
                          [0, 1, 2, 3, 4, 5, 6, 8]),
        }

        method_map = {"euler": "euler", "euler_mod": "euler_mod", "rk4": "rk4"}

        for key, (rows, headers, cols) in configs.items():
            frame = self.tabs[key]
            for w in frame.winfo_children():
                w.destroy()

            info = tk.Label(frame,
                text=f"h = {h}  ·  {total_iters:,} iteraciones totales  ·  mostrando {n_show}",
                font=("Segoe UI", 9), bg="#ffffff", fg="#64748b")
            info.pack(anchor="w", padx=10, pady=(8, 4))

            # Treeview
            tree_frame = tk.Frame(frame, bg="#ffffff")
            tree_frame.pack(fill="both", expand=True, padx=10, pady=(0,10))

            vsb = ttk.Scrollbar(tree_frame, orient="vertical")
            hsb = ttk.Scrollbar(tree_frame, orient="horizontal")

            tv = ttk.Treeview(tree_frame, columns=headers, show="headings",
                              yscrollcommand=vsb.set, xscrollcommand=hsb.set,
                              height=min(n_show, 15))

            vsb.config(command=tv.yview)
            hsb.config(command=tv.xview)
            vsb.pack(side="right", fill="y")
            hsb.pack(side="bottom", fill="x")
            tv.pack(fill="both", expand=True)

            col_w = 90
            for h_name in headers:
                tv.heading(h_name, text=h_name)
                tv.column(h_name, width=col_w, anchor="e", minwidth=70)
            tv.column(headers[0], width=45, anchor="center")

            for row in rows:
                vals = []
                for c in cols:
                    v = row[c]
                    if isinstance(v, float):
                        vals.append(f"{v:.8f}")
                    else:
                        vals.append(str(v) if v is not None else "")
                tv.insert("", "end", values=vals)

            # Resultado final
            try:
                fv = final_value(f, x0, y0, xf, h, method_map[key])
                self.final_labels[key].config(text=f"{fv:.10f}")
            except Exception as e:
                self.final_labels[key].config(text=f"Error: {e}")

if __name__ == "__main__":
    app = App()
    app.mainloop()