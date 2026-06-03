import pandas as pd
import re
from io import StringIO
import tkinter as tk
from tkinter import filedialog, messagebox

__version__ = "1.0.1"

def extract_transactions_from_revolut_csv(filepath):
    df = pd.read_csv(filepath, encoding='utf-8')

    # Očekáváme sloupce: Typ, Produkt, Datum zahájení, Datum dokončení, Popis, Částka, Poplatek, Měna, State, Zůstatek
    required_columns = ["Completed Date", "Description", "Amount", "Currency", "Type"]
    for col in required_columns:
        if col not in df.columns:
            raise ValueError(f"Chybějící sloupec v CSV: {col}")

    # Filtrujeme pouze CZK transakce
    df = df[df['Currency'] == 'CZK'].copy()

    if df.empty:
        raise ValueError("Nebyly nalezeny žádné CZK transakce.")

    # Extrahujeme datum (bereme Datum dokončení)
    df['date'] = pd.to_datetime(df['Completed Date'], errors='coerce').dt.strftime('%Y-%m-%d')

    # Připravíme popis
    df['description'] = df['Description']

    # Kategorie z typu transakce
    df['category'] = df['Type']

    # Částka
    df['amount'] = pd.to_numeric(df['Amount'], errors='coerce')

    # Vybereme jen potřebné sloupce
    df = df[['date', 'description', 'category', 'amount']].dropna(subset=['amount', 'date'])

    return df

def convert_to_homebank_format(df):
    output = pd.DataFrame()
    output['date'] = pd.to_datetime(df['date'], errors='coerce').dt.strftime('%Y-%m-%d')
    output['payment'] = 4 # Bank transfer
    output['number'] = ''
    output['payee'] = ''
    output['memo'] = df['description'].str.replace(r'\s+', ' ', regex=True).str.strip().str.capitalize()
    output['amount'] = df['amount']
    output['category'] = df['category'].fillna('')
    output['tags'] = ''
    return output

def main():
    root = tk.Tk()
    root.withdraw()
    
    width = 400
    height = 100
    root.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = 50
    root.geometry(f"{width}x{height}+{x}+{y}")

    root.title("Revolut to HomeBank CSV Converter | v"+__version__)
    root.deiconify()
    root.lift()
    
    label = tk.Label(
        root,
        text="Vyberte CSV výpis z Revolut pro převod do formátu HomeBank.",
        font=("Arial", 12),
        wraplength=350,
        justify="center"
    )
    label.pack(expand=True)

    input_path = filedialog.askopenfilename(
        title="Vyber CSV výpis z Revolut",
        filetypes=[("CSV soubory", "*.csv")]
    )

    if not input_path:
        messagebox.showinfo("Zrušeno", "Nebyl vybrán vstupní soubor.")
        return

    try:
        df_raw = extract_transactions_from_revolut_csv(input_path)
        df_homebank = convert_to_homebank_format(df_raw)
    except Exception as e:
        messagebox.showerror("Chyba", f"Nastala chyba při zpracování: {e}")
        return

    output_path = filedialog.asksaveasfilename(
        title="Ulož výstupní CSV pro HomeBank",
        defaultextension=".csv",
        filetypes=[("CSV soubory", "*.csv")]
    )

    if not output_path:
        messagebox.showinfo("Zrušeno", "Nebyl zvolen výstupní soubor.")
        return
    
    try:
        df_homebank.to_csv(output_path, sep=';', index=False)
        messagebox.showinfo("Hotovo", f"Soubor byl uložen jako:\n{output_path}")
    except Exception as e:
        messagebox.showerror("Chyba", f"Soubor se nepodařilo uložit:\n{e}")

if __name__ == "__main__":
    main()
