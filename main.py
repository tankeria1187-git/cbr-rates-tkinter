"""Курсы валют ЦБ РФ — мини-приложение на Tkinter."""

import tkinter as tk
from tkinter import messagebox
import xml.etree.ElementTree as ET

import requests


CBR_URL = "https://www.cbr.ru/scripts/XML_daily.asp"


def get_rates():
    """Загружает курсы с сайта ЦБ РФ. Возвращает словарь {код: (название, курс)}."""
    try:
        response = requests.get(CBR_URL, timeout=10)
        response.raise_for_status()
    except requests.RequestException:
        return None

    try:
        root = ET.fromstring(response.content)
    except ET.ParseError:
        return None

    rates = {}
    for valute in root.findall("Valute"):
        code = valute.findtext("CharCode")
        name = valute.findtext("Name")
        value = valute.findtext("Value")
        nominal = valute.findtext("Nominal")

        if not (code and name and value and nominal):
            continue

        try:
            price = float(value.replace(",", ".")) / int(nominal)
        except ValueError:
            continue

        rates[code] = (name, price)

    return rates


class RatesApp:
    def __init__(self, root):
        self.root = root
        root.title("Курсы ЦБ РФ")
        root.geometry("400x350")

        tk.Label(root, text="Курсы валют ЦБ РФ", font=("Arial", 16)).pack(pady=10)

        tk.Label(root, text="Код валюты (например, USD, EUR, CNY):", font=("Arial", 11)).pack()
        self.code_entry = tk.Entry(root, font=("Arial", 14), width=10, justify="center")
        self.code_entry.pack(pady=6)

        button_frame = tk.Frame(root)
        button_frame.pack(pady=10)
        tk.Button(button_frame, text="Узнать курс", font=("Arial", 12), command=self.show_rate).pack(side="left", padx=4)
        tk.Button(button_frame, text="Список валют", font=("Arial", 12), command=self.show_list).pack(side="left", padx=4)

        self.result = tk.Label(root, text="", font=("Arial", 14), justify="center")
        self.result.pack(pady=10)

        self.rates = {}

    def load_rates(self):
        """Загружает курсы при первом запросе."""
        if self.rates:
            return True

        self.rates = get_rates()
        if self.rates is None:
            messagebox.showerror("Ошибка", "Не удалось загрузить курсы. Проверьте интернет.")
            return False
        return True

    def show_rate(self):
        code = self.code_entry.get().strip().upper()
        if not code:
            messagebox.showwarning("Внимание", "Введите код валюты")
            return

        if not self.load_rates():
            return

        if code in self.rates:
            name, price = self.rates[code]
            self.result.config(text=f"{code}: {price:.2f} ₽\n({name})")
        else:
            self.result.config(text="")
            messagebox.showinfo("Не найдено", f"Валюта «{code}» не найдена")

    def show_list(self):
        """Открывает окно со списком всех валют. Клик по валюте выделяет, «Выбрать» подставляет код."""
        if not self.load_rates():
            return

        window = tk.Toplevel(self.root)
        window.title("Список валют")
        window.geometry("320x420")

        tk.Label(
            window,
            text="Выбери валюту и нажми «Выбрать»",
            font=("Arial", 10),
        ).pack(pady=6)

        listbox = tk.Listbox(window, font=("Courier New", 11))
        listbox.pack(fill="both", expand=True, padx=10, pady=6)

        # Параллельный список: codes[i] соответствует строке listbox[i]
        codes = []
        for code in sorted(self.rates):
            name, _ = self.rates[code]
            listbox.insert(tk.END, f"{code}  —  {name}")
            codes.append(code)

        def apply_selection():
            selection = listbox.curselection()
            if not selection:
                messagebox.showwarning("Внимание", "Сначала выбери валюту", parent=window)
                return
            code = codes[selection[0]]
            self.code_entry.delete(0, tk.END)
            self.code_entry.insert(0, code)
            window.destroy()

        tk.Button(window, text="Выбрать", font=("Arial", 11), command=apply_selection).pack(pady=8)


def main():
    root = tk.Tk()
    RatesApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()