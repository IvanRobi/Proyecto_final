import customtkinter as ctk
from tkinter import messagebox
from frontend.services.sale_service import SaleService
from frontend.services.customer_service import CustomerService
from frontend.services.product_service import ProductService
from frontend.config import COLORS
from typing import List, Optional, Dict

class SaleView(ctk.CTkFrame):
    
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(0, weight=1)

        self.selected_customer: Optional[Dict] = None
        self.selected_product: Optional[Dict] = None
        self.cart_items: List[Dict] = []

        # --- Columna Izquierda: Nueva Venta ---
        self.checkout_frame = ctk.CTkFrame(self, corner_radius=10)
        self.checkout_frame.grid(row=0, column=0, padx=15, pady=15, sticky="nsew")

        ctk.CTkLabel(
            self.checkout_frame,
            text="Nueva Venta",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(padx=20, pady=(18, 12))

        # 1. Cliente (búsqueda precisa por email)
        customer_search_row = ctk.CTkFrame(self.checkout_frame, fg_color="transparent")
        customer_search_row.pack(padx=20, pady=(4, 2), fill="x")
        customer_search_row.grid_columnconfigure(0, weight=1)

        self.txt_customer_email = ctk.CTkEntry(
            customer_search_row,
            placeholder_text="Email del cliente..."
        )
        self.txt_customer_email.grid(row=0, column=0, padx=(0, 8), sticky="ew")
        self.txt_customer_email.bind("<Return>", lambda event: self.search_customer())

        self.btn_search_customer = ctk.CTkButton(
            customer_search_row,
            text="Buscar",
            width=80,
            command=self.search_customer,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"]
        )
        self.btn_search_customer.grid(row=0, column=1)

        self.lbl_customer_status = ctk.CTkLabel(
            self.checkout_frame,
            text="Sin cliente seleccionado",
            text_color=COLORS["muted_text"],
            font=ctk.CTkFont(size=12),
            anchor="w",
            justify="left",
            wraplength=280
        )
        self.lbl_customer_status.pack(padx=22, pady=(2, 10), fill="x")

        # 2. Producto (búsqueda parcial por nombre)
        product_search_row = ctk.CTkFrame(self.checkout_frame, fg_color="transparent")
        product_search_row.pack(padx=20, pady=(4, 2), fill="x")
        product_search_row.grid_columnconfigure(0, weight=1)

        self.txt_product_search = ctk.CTkEntry(
            product_search_row,
            placeholder_text="Buscar producto (ej: mesa, teclado)..."
        )
        self.txt_product_search.grid(row=0, column=0, padx=(0, 8), sticky="ew")
        self.txt_product_search.bind("<Return>", lambda event: self.search_product())

        self.btn_search_product = ctk.CTkButton(
            product_search_row,
            text="Buscar",
            width=80,
            command=self.search_product,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"]
        )
        self.btn_search_product.grid(row=0, column=1)

        # Lista dinámica cuando hay más de 1 coincidencia parcial
        self.product_results_frame = ctk.CTkFrame(self.checkout_frame, fg_color="transparent")
        self.product_results_frame.pack(padx=20, pady=(4, 2), fill="x")

        # Confirmación visual del producto fijado (ID, nombre, precio unitario y stock)
        self.lbl_product_status = ctk.CTkLabel(
            self.checkout_frame,
            text="Sin producto seleccionado",
            text_color=COLORS["muted_text"],
            font=ctk.CTkFont(size=12),
            anchor="w",
            justify="left",
            wraplength=280
        )
        self.lbl_product_status.pack(padx=22, pady=(2, 8), fill="x")

        # 3. Cantidad y Carrito
        self.txt_qty = ctk.CTkEntry(self.checkout_frame, placeholder_text="Cantidad")
        self.txt_qty.pack(padx=20, pady=6, fill="x")
        self.txt_qty.bind("<Return>", lambda event: self.add_to_cart())

        self.btn_add = ctk.CTkButton(
            self.checkout_frame,
            text="Agregar al Carrito",
            command=self.add_to_cart,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"]
        )
        self.btn_add.pack(padx=20, pady=6, fill="x")

        self.cart_box = ctk.CTkTextbox(self.checkout_frame, height=115)
        self.cart_box.pack(padx=20, pady=6, fill="x")

        self.lbl_total = ctk.CTkLabel(
            self.checkout_frame,
            text="Total: $0.00",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.lbl_total.pack(padx=20, pady=6)

        self.btn_process = ctk.CTkButton(
            self.checkout_frame,
            text="Confirmar Venta",
            command=self.process_sale,
            fg_color=COLORS["success"]
        )
        self.btn_process.pack(padx=20, pady=(4, 16), fill="x")

        # --- Columna Derecha: Registro de Ventas ---
        self.history_frame = ctk.CTkFrame(self, corner_radius=10)
        self.history_frame.grid(row=0, column=1, padx=(0, 15), pady=15, sticky="nsew")

        ctk.CTkLabel(
            self.history_frame,
            text="Registro de Ventas",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(anchor="w", padx=15, pady=15)

        self.scroll = ctk.CTkScrollableFrame(self.history_frame)
        self.scroll.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        self.load_sales_history()

    def _clear_product_results(self):
        
        for widget in self.product_results_frame.winfo_children():
            widget.destroy()

    def search_customer(self):
        
        email = self.txt_customer_email.get().strip()
        customer, err = CustomerService.search_by_email(email)

        if err or not customer:
            self.selected_customer = None
            msg = err or "Cliente no encontrado"
            self.lbl_customer_status.configure(
                text=f"⚠ {msg}",
                text_color=COLORS["status_err"]
            )
            return

        self.selected_customer = customer
        email_txt = customer.get("email") or "Sin email"
        self.lbl_customer_status.configure(
            text=f"✓ Cliente: #{customer['id']} {customer['name']} ({email_txt}) | Fijado",
            text_color=COLORS["status_ok"]
        )

    def _select_product(self, product: Dict):
        
        self.selected_product = product
        self._clear_product_results()
        self.lbl_product_status.configure(
            text=(
                f"✓ Seleccionado: #{product['id']} {product['name']} | "
                f"${float(product['price']):.2f} (Stock: {product['stock']})"
            ),
            text_color=COLORS["status_ok"]
        )

    def search_product(self):
        
        query_text = self.txt_product_search.get().strip()
        self._clear_product_results()
        self.selected_product = None

        products, err = ProductService.search_by_name(query_text)
        if err:
            self.lbl_product_status.configure(
                text=f"⚠ {err}",
                text_color=COLORS["status_err"]
            )
            return

        if not products:
            self.lbl_product_status.configure(
                text=f"⚠ No se encontraron productos con '{query_text}'.",
                text_color=COLORS["status_err"]
            )
            return

        if len(products) == 1:
            self._select_product(products[0])
            return

        # Si hay múltiples coincidencias parciales, permite elegir cuál fijar
        self.lbl_product_status.configure(
            text=f"Se encontraron {len(products)} productos. Elegí uno:",
            text_color=COLORS["info"]
        )
        for prod in products:
            btn = ctk.CTkButton(
                self.product_results_frame,
                text=(
                    f"#{prod['id']} {prod['name']} (${float(prod['price']):.2f}) "
                    f"[Stock: {prod['stock']}]"
                ),
                anchor="w",
                fg_color=COLORS["bg_card"],
                hover_color=COLORS["primary_hover"],
                command=lambda p=prod: self._select_product(p)
            )
            btn.pack(fill="x", pady=2)

    def add_to_cart(self):
       
        if not self.selected_product:
            messagebox.showwarning("Atención", "Primero buscá y seleccioná un producto.")
            return

        qty_str = self.txt_qty.get().strip()
        if not qty_str.isdigit():
            messagebox.showwarning("Atención", "Ingresá una cantidad válida.")
            return

        qty = int(qty_str)
        if qty <= 0:
            messagebox.showwarning("Atención", "La cantidad debe ser mayor a cero.")
            return

        already_in_cart = sum(
            item["quantity"] for item in self.cart_items
            if item["product_id"] == self.selected_product["id"]
        )
        stock_disponible = int(self.selected_product["stock"])

        if already_in_cart + qty > stock_disponible:
            messagebox.showwarning(
                "Stock insuficiente",
                f"Stock disponible de '{self.selected_product['name']}': {stock_disponible} "
                f"(ya tenés {already_in_cart} en el carrito)."
            )
            return

        unit_price = float(self.selected_product["price"])
        subtotal = unit_price * qty

        self.cart_items.append({
            "product_id": self.selected_product["id"],
            "name": self.selected_product["name"],
            "quantity": qty,
            "price": unit_price,
            "subtotal": subtotal
        })

        self.update_cart_display()
        self.txt_qty.delete(0, "end")

    def update_cart_display(self):
        """Actualiza el resumen de ítems del carrito y el total acumulado."""
        self.cart_box.delete("1.0", "end")
        total = 0.0
        for item in self.cart_items:
            self.cart_box.insert(
                "end",
                f"{item['name']} x{item['quantity']} = ${item['subtotal']:.2f}\n"
            )
            total += item["subtotal"]
        self.lbl_total.configure(text=f"Total: ${total:.2f}")

    def process_sale(self):
        """Envía la venta al backend y refresca el historial."""
        if not self.selected_customer:
            messagebox.showwarning("Atención", "Primero buscá y seleccioná un cliente.")
            return

        if not self.cart_items:
            messagebox.showwarning("Atención", "El carrito está vacío.")
            return

        customer_id = self.selected_customer["id"]
        items_payload = [
            {"product_id": i["product_id"], "quantity": i["quantity"]}
            for i in self.cart_items
        ]

        ok, err = SaleService.create_sale(customer_id, items_payload)
        if not ok:
            messagebox.showerror("Error", err or "No se pudo procesar la venta.")
            return

        messagebox.showinfo("Éxito", "Venta procesada con éxito")
        self.cart_items.clear()
        self.selected_product = None
        self._clear_product_results()
        self.txt_product_search.delete(0, "end")
        self.lbl_product_status.configure(
            text="Sin producto seleccionado",
            text_color=COLORS["muted_text"]
        )
        
        self.update_cart_display()
        self.load_sales_history()

    def load_sales_history(self):
        
        for w in self.scroll.winfo_children():
            w.destroy()

        sales, _ = SaleService.get_all()
        if not sales:
            return

        for s in sales:
            card = ctk.CTkFrame(self.scroll, corner_radius=8, fg_color=COLORS["bg_card"])
            card.pack(fill="x", padx=5, pady=5)

            ctk.CTkLabel(
                card,
                text=(
                    f"Venta #{s['id']} | Cliente: {s['customer_name']} | "
                    f"Fecha: {s['date']} | Total: ${s['total']:.2f}"
                ),
                font=ctk.CTkFont(size=13, weight="bold")
            ).pack(anchor="w", padx=10, pady=(8, 4))

            details_text = " | ".join([
                f"{item['product_name']} (x{item['quantity']} a ${item['unit_price']:.2f})"
                for item in s["items"]
            ])
            ctk.CTkLabel(
                card,
                text=f"Detalle: {details_text}",
                text_color=COLORS["muted_text"],
                font=ctk.CTkFont(size=12)
            ).pack(anchor="w", padx=10, pady=(0, 8))

    def refresh(self):

        self.load_sales_history()