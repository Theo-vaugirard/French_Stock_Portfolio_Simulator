import json
import os
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import yfinance as yf

class PortfolioSimulator:
    def __init__(self, root):
        self.root = root
        self.root.title("Simulateur de Portefeuille Boursier")
        self.root.geometry("900x700")
        
        # Fichier de données
        self.data_file = "data/portfolio.json"
        self.portfolio = []
        self.transactions = []
        
        # Charger les données existantes
        self.load_data()
        
        # Créer l'interface
        self.create_widgets()
        
        # Mettre à jour les prix
        self.update_prices()
        
    def load_data(self):
        """Charger les données depuis le fichier JSON"""
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.portfolio = data.get('portfolio', [])
                    self.transactions = data.get('transactions', [])
        except Exception as e:
            print(f"Erreur lors du chargement des données: {e}")
            self.portfolio = []
            self.transactions = []
    
    def save_data(self):
        """Sauvegarder les données dans le fichier JSON"""
        try:
            # Créer le dossier data s'il n'existe pas
            os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
            
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump({
                    'portfolio': self.portfolio,
                    'transactions': self.transactions
                }, f, indent=4, ensure_ascii=False)
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la sauvegarde: {e}")
    
    def create_widgets(self):
        """Créer tous les widgets de l'interface"""
        # Frame pour l'ajout d'actifs
        add_frame = ttk.LabelFrame(self.root, text="Ajouter un actif", padding=10)
        add_frame.pack(fill="x", padx=10, pady=5)
        
        # Champs de saisie
        ttk.Label(add_frame, text="Nom:").grid(row=0, column=0, padx=5)
        self.name_entry = ttk.Entry(add_frame, width=20)
        self.name_entry.grid(row=0, column=1, padx=5)
        
        ttk.Label(add_frame, text="Symbole:").grid(row=0, column=2, padx=5)
        self.symbol_entry = ttk.Entry(add_frame, width=15)
        self.symbol_entry.grid(row=0, column=3, padx=5)
        
        ttk.Label(add_frame, text="Quantité:").grid(row=0, column=4, padx=5)
        self.quantity_entry = ttk.Entry(add_frame, width=10)
        self.quantity_entry.grid(row=0, column=5, padx=5)
        
        ttk.Label(add_frame, text="Prix d'achat (€):").grid(row=0, column=6, padx=5)
        self.price_entry = ttk.Entry(add_frame, width=10)
        self.price_entry.grid(row=0, column=7, padx=5)
        
        ttk.Button(add_frame, text="Ajouter", command=self.add_asset).grid(row=0, column=8, padx=10)
        
        # Frame pour la liste des actifs
        list_frame = ttk.LabelFrame(self.root, text="Portefeuille actuel", padding=10)
        list_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Treeview pour afficher les actifs
        columns = ('symbole', 'nom', 'quantite', 'prix_achat', 'prix_actuel', 'valeur', 'gain', 'gain_pct')
        self.tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=10)
        
        # Définir les colonnes
        self.tree.heading('symbole', text='Symbole')
        self.tree.heading('nom', text='Nom')
        self.tree.heading('quantite', text='Quantité')
        self.tree.heading('prix_achat', text="Prix d'achat (€)")
        self.tree.heading('prix_actuel', text="Prix actuel (€)")
        self.tree.heading('valeur', text="Valeur (€)")
        self.tree.heading('gain', text="Gain/Perte (€)")
        self.tree.heading('gain_pct', text="Gain/Perte (%)")
        
        self.tree.column('symbole', width=100)
        self.tree.column('nom', width=150)
        self.tree.column('quantite', width=80)
        self.tree.column('prix_achat', width=100)
        self.tree.column('prix_actuel', width=100)
        self.tree.column('valeur', width=100)
        self.tree.column('gain', width=100)
        self.tree.column('gain_pct', width=100)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Boutons d'action
        button_frame = ttk.Frame(list_frame)
        button_frame.pack(pady=5)
        
        ttk.Button(button_frame, text="Supprimer sélection", command=self.delete_asset).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Mettre à jour les prix", command=self.update_prices).pack(side="left", padx=5)
        
        # Frame pour les informations globales
        info_frame = ttk.LabelFrame(self.root, text="Informations globales", padding=10)
        info_frame.pack(fill="x", padx=10, pady=5)
        
        self.global_info = tk.Text(info_frame, height=5, width=80, state='disabled')
        self.global_info.pack()
        
        # Frame pour l'historique
        history_frame = ttk.LabelFrame(self.root, text="Historique des transactions", padding=10)
        history_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        self.history_text = scrolledtext.ScrolledText(history_frame, height=8, width=80)
        self.history_text.pack(fill="both", expand=True)
        
        # Mettre à jour l'affichage
        self.refresh_display()
    
    def get_current_price(self, symbol):
        """Obtenir le prix actuel d'un actif via Yahoo Finance"""
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period="1d")
            if not data.empty:
                return data['Close'].iloc[-1]
            return None
        except Exception as e:
            print(f"Erreur lors de la récupération du prix pour {symbol}: {e}")
            return None
    
    def add_asset(self):
        """Ajouter un actif au portefeuille"""
        try:
            nom = self.name_entry.get().strip()
            symbole = self.symbol_entry.get().strip().upper()
            quantite = float(self.quantity_entry.get())
            prix_achat = float(self.price_entry.get())
            
            if not nom or not symbole:
                messagebox.showwarning("Erreur", "Veuillez remplir tous les champs")
                return
            
            # Vérifier si l'actif existe déjà
            for asset in self.portfolio:
                if asset['symbole'] == symbole:
                    messagebox.showwarning("Erreur", "Cet actif existe déjà dans le portefeuille")
                    return
            
            # Ajouter l'actif
            asset = {
                'nom': nom,
                'symbole': symbole,
                'quantite': quantite,
                'prix_achat': prix_achat,
                'date_achat': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            self.portfolio.append(asset)
            
            # Enregistrer la transaction
            transaction = {
                'type': 'ACHAT',
                'symbole': symbole,
                'nom': nom,
                'quantite': quantite,
                'prix': prix_achat,
                'date': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            self.transactions.append(transaction)
            
            # Sauvegarder et rafraîchir
            self.save_data()
            self.refresh_display()
            
            # Vider les champs
            self.name_entry.delete(0, tk.END)
            self.symbol_entry.delete(0, tk.END)
            self.quantity_entry.delete(0, tk.END)
            self.price_entry.delete(0, tk.END)
            
            messagebox.showinfo("Succès", f"{nom} ajouté au portefeuille")
            
        except ValueError:
            messagebox.showwarning("Erreur", "Veuillez entrer des valeurs numériques valides")
    
    def delete_asset(self):
        """Supprimer l'actif sélectionné"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Erreur", "Veuillez sélectionner un actif à supprimer")
            return
        
        item = self.tree.item(selection[0])
        symbole = item['values'][0]
        
        # Trouver l'actif dans le portefeuille
        asset_to_delete = None
        for asset in self.portfolio:
            if asset['symbole'] == symbole:
                asset_to_delete = asset
                break
        
        if asset_to_delete:
            # Enregistrer la transaction de vente
            transaction = {
                'type': 'VENTE',
                'symbole': asset_to_delete['symbole'],
                'nom': asset_to_delete['nom'],
                'quantite': asset_to_delete['quantite'],
                'prix': asset_to_delete.get('prix_actuel', asset_to_delete['prix_achat']),
                'date': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            self.transactions.append(transaction)
            
            # Supprimer l'actif
            self.portfolio = [a for a in self.portfolio if a['symbole'] != symbole]
            
            # Sauvegarder et rafraîchir
            self.save_data()
            self.refresh_display()
            
            messagebox.showinfo("Succès", f"{asset_to_delete['nom']} supprimé du portefeuille")
    
    def update_prices(self):
        """Mettre à jour les prix actuels de tous les actifs"""
        for asset in self.portfolio:
            prix_actuel = self.get_current_price(asset['symbole'])
            if prix_actuel:
                asset['prix_actuel'] = prix_actuel
            else:
                asset['prix_actuel'] = asset['prix_achat']
        
        self.refresh_display()
        messagebox.showinfo("Info", "Les prix ont été mis à jour")
    
    def refresh_display(self):
        """Rafraîchir l'affichage du portefeuille"""
        # Vider l'affichage actuel
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        total_investi = 0
        total_valeur = 0
        
        # Afficher chaque actif
        for asset in self.portfolio:
            quantite = asset['quantite']
            prix_achat = asset['prix_achat']
            prix_actuel = asset.get('prix_actuel', prix_achat)
            
            valeur_investie = quantite * prix_achat
            valeur_actuelle = quantite * prix_actuel
            gain = valeur_actuelle - valeur_investie
            gain_pct = (gain / valeur_investie * 100) if valeur_investie > 0 else 0
            
            total_investi += valeur_investie
            total_valeur += valeur_actuelle
            
            # Couleur pour le gain/perte
            tags = ()
            if gain > 0:
                tags = ('gain',)
            elif gain < 0:
                tags = ('perte',)
            
            self.tree.insert('', 'end', values=(
                asset['symbole'],
                asset['nom'],
                f"{quantite:.2f}",
                f"{prix_achat:.2f}",
                f"{prix_actuel:.2f}",
                f"{valeur_actuelle:.2f}",
                f"{gain:+.2f}",
                f"{gain_pct:+.2f}"
            ), tags=tags)
        
        # Configurer les couleurs
        self.tree.tag_configure('gain', foreground='green')
        self.tree.tag_configure('perte', foreground='red')
        
        # Mettre à jour les informations globales
        gain_total = total_valeur - total_investi
        gain_total_pct = (gain_total / total_investi * 100) if total_investi > 0 else 0
        
        self.global_info.configure(state='normal')
        self.global_info.delete(1.0, tk.END)
        self.global_info.insert(1.0, 
            f"Total investi: {total_investi:.2f} €\n"
            f"Valeur actuelle: {total_valeur:.2f} €\n"
            f"Gain/Perte total: {gain_total:+.2f} €\n"
            f"Performance: {gain_total_pct:+.2f} %\n"
            f"Nombre d'actifs: {len(self.portfolio)}"
        )
        self.global_info.configure(state='disabled')
        
        # Mettre à jour l'historique
        self.refresh_history()
    
    def refresh_history(self):
        """Rafraîchir l'affichage de l'historique"""
        self.history_text.delete(1.0, tk.END)
        
        if not self.transactions:
            self.history_text.insert(1.0, "Aucune transaction pour le moment")
            return
        
        for transaction in reversed(self.transactions[-20:]):  # Afficher les 20 dernières
            self.history_text.insert(tk.END, 
                f"[{transaction['date']}] {transaction['type']} - "
                f"{transaction['nom']} ({transaction['symbole']}) - "
                f"Quantité: {transaction['quantite']:.2f} - "
                f"Prix: {transaction['prix']:.2f} €\n"
            )

def main():
    root = tk.Tk()
    app = PortfolioSimulator(root)
    root.mainloop()

if __name__ == "__main__":
    main()