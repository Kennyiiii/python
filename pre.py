import tkinter as tk
import tkinter.messagebox as msg
import turtle as t
import random
from abc import ABC, abstractmethod
from datetime import datetime


# ----- Business Logic Classes -----

class BankAccount(ABC):
    """Abstract base class for all bank accounts"""
    def __init__(self, account_id, name, initial_balance=0.0):
        self.account_id = account_id
        self.name = name
        self.balance = initial_balance
        self.income = []
        self.all_details = []
        self.outcome = []
        self.outcome_details = []

    @abstractmethod
    def deposit(self, amount):
        """Abstract method to deposit money"""
        pass
    
    @abstractmethod
    def withdraw(self, amount):
        """Abstract method to withdraw money"""
        pass
    
    def get_total_income(self):
        return sum(self.income)
    
    def get_total_outcome(self):
        return sum(self.outcome)
    
    def get_balance(self):
        return self.balance


class StandardAccount(BankAccount):
    """Standard bank account implementation"""
    def __init__(self, account_id, name, initial_balance=0.0):
        super().__init__(account_id, name, initial_balance)
        self.outcome_details = []
        self.income_details = []

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Amount must be positive")
        self.balance += amount
        now = datetime.now()
        self.income.append(amount)
        self.all_details.append(f"{now.strftime('%Y-%m-%d')} {now.strftime('%H:%M')} Deposit: +{amount:.2f} ฿")
        return True
    
    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Amount must be positive")
        if amount > self.balance:
            raise ValueError("Insufficient funds")
        self.balance -= amount
        now = datetime.now()
        self.outcome.append(amount)
        self.all_details.append(f"{now.strftime('%Y-%m-%d')} {now.strftime('%H:%M')} Withdraw: -{amount:.2f} ฿")
        return True
    
    def exchange(self, amount):
        if amount <= 0:
            raise ValueError("Amount must be positive")
        if amount > self.balance:
            raise ValueError("Insufficient funds")
        self.balance -= amount
        return True


class Currency(ABC):
    """Abstract base class for currencies"""
    def __init__(self, symbol, rate):
        self.amount = 0.0
        self.symbol = symbol
        self.rate = rate
    
    @abstractmethod
    def exchange_from_thb(self, thb_amount):
        """Convert from THB to this currency"""
        pass
    
    @abstractmethod
    def exchange_to_thb(self, amount):
        """Convert from this currency to THB"""
        pass


class StandardCurrency(Currency):
    """Standard implementation of a currency"""
    def exchange_from_thb(self, thb_amount):
        return thb_amount / self.rate
    
    def exchange_to_thb(self, amount):
        return amount * self.rate
    
    def __str__(self):
        return f"{self.amount:.2f} {self.symbol}"


class TransactionManager:
    """Handles all transaction-related operations"""
    
    @staticmethod
    def format_transaction(transaction_type, amount, currency_symbol="฿"):
        """Format transaction for display"""
        now = datetime.now()
        sign = "+" if transaction_type == "Deposit" else "-"
        return f"{now.strftime('%Y-%m-%d')} {now.strftime('%H:%M')} {transaction_type}: {sign}{amount:.2f} {currency_symbol}"
    
    @staticmethod
    def validate_amount(amount):
        """Validate transaction amount"""
        if amount <= 0:
            raise ValueError("Amount must be positive")
        return True


class CurrencyExchangeCalculator:
    """Handles currency exchange calculations"""
    
    @staticmethod
    def calculate_exchange(from_amount, from_rate, to_rate=1):
        """Calculate currency exchange"""
        return (from_amount * from_rate) / to_rate
    
    @staticmethod  
    def get_total_currency_value_in_thb(currencies):
        """Calculate total value of all currencies in THB"""
        total = 0
        for currency in currencies.values():
            total += currency.exchange_to_thb(currency.amount)
        return total


# ----- Chart Utility Classes -----

class ChartRenderer(ABC):
    """Abstract base class for chart rendering"""
    def __init__(self):
        self.setup_turtle()
    
    def setup_turtle(self):
        t.clearscreen()
        t.speed(0)
        t.width(2)
        t.hideturtle()
    
    @abstractmethod
    def render(self, data, labels):
        """Abstract method to render chart"""
        pass
    
    def cleanup(self):
        t.hideturtle()


class BarChartRenderer(ChartRenderer):
    """Bar chart implementation"""
    def render(self, data, labels):
        if sum(data) == 0:
            msg.showinfo("Graph", "No data to display")
            return False
        
        max_value = max(data) if max(data) > 0 else 1
        scale_factor = 200 / max_value
        
        longest_label = max(labels, key=len)
        label_length = len(longest_label) * 8
        base_gap = 30
        gap = max(base_gap, (label_length // 4) + 10)
        
        for i, (value, label) in enumerate(zip(data, labels)):
            self._draw_bar(gap, value * scale_factor, label, value, i)
        
        highest_value = max(data)
        t.forward(gap)
        t.stamp()
        t.goto(0, 0)
        t.left(90)
        t.forward(highest_value * scale_factor + gap)
        t.stamp()
        
        return True
    
    def _draw_bar(self, gap, height, label, value, index):
        colors = ["green", "red", "blue", "orange", "purple"]
        color = colors[index % len(colors)]
        
        t.forward(gap)
        t.right(90)
        t.penup()
        t.forward(15)
        t.left(90)
        t.pendown()
        t.write(f"{label}: {value:.2f}")
        t.penup()
        t.left(90)
        t.forward(15)
        t.pendown()
        t.right(90)
        t.begin_fill()
        t.fillcolor(color)
        for _ in range(2):
            t.forward(40)
            t.left(90)
            t.forward(float(height))
            t.left(90)
        t.end_fill()
        t.forward(40 + gap // 2)


class PieChartRenderer(ChartRenderer):
    """Pie chart implementation"""
    def render(self, data):
        if sum(data) == 0:
            msg.showinfo("Graph", "No data to display")
            return False
        
        all_data = [data[0], data[1]]
        total = all_data[0] + all_data[1]

        t.lt(90)
        t.begin_fill()
        t.forward(100)
        t.lt(90)
        t.circle(100, (all_data[0]/total)*360)
        t.lt(90)
        t.forward(100)
        t.lt(180)
        t.fillcolor("green")
        t.end_fill()
        t.begin_fill()
        t.forward(100)
        t.lt(90)
        t.circle(100, (all_data[1]/total)*360)
        t.lt(90)
        t.forward(100)
        t.lt(180)
        t.fillcolor("red")
        t.end_fill()

        t.width(0)
        t.penup()
        t.goto(0,-170)
        t.rt(90)
        t.pendown()
        t.begin_fill()
        t.fillcolor("green")
        t.circle(10)
        t.end_fill()
        t.write(f"\tIncome: {data[0]:.2f} ฿")
        t.penup()
        t.goto(0,-200)
        t.pendown()
        t.begin_fill()
        t.fillcolor("red")
        t.circle(10)
        t.end_fill()
        t.write(f"\tOutcome: {data[1]:.2f} ฿")
        t.hideturtle()
        t.done()
        return True
    

class ChartDataProcessor:
    """Processes data for chart rendering"""
    
    @staticmethod
    def filter_positive_values(data, labels):
        """Filter out negative values from data"""
        filtered_data = []
        filtered_labels = []
        for i, value in enumerate(data):
            if value >= 0:
                filtered_data.append(value)
                filtered_labels.append(labels[i])
        return filtered_data, filtered_labels
    
    @staticmethod
    def prepare_asset_data(account_balance, currencies):
        """Prepare data for asset distribution chart"""
        values = []
        labels = []
        
        if account_balance > 0:
            values.append(account_balance)
            labels.append("THB Balance")
        
        for currency_code, currency in currencies.items():
            if currency.amount > 0:
                thb_value = currency.exchange_to_thb(currency.amount)
                values.append(thb_value)
                labels.append(f"{currency_code} ({currency.amount:.2f})")
        
        return values, labels


# ----- UI Classes -----

class WelcomeScreen:
    """Welcome screen to set up account information"""
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(" KMITL BANK ")
        self.root.geometry("450x400")
        self.root.resizable(False, False)
        
        self.account_id = None
        self.account_name = None
        self.initial_balance = 0.0
        self.should_start = False
        
        self._setup_ui()
        self.root.mainloop()
    
    def _setup_ui(self):
        """Set up welcome screen UI"""
        # Header
        header_frame = tk.Frame(self.root,  bg="#003366",height=80)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)
        
        title = tk.Label(header_frame, text=" KMITL BANK ", 
                        font=("Arial", 24, "bold"), 
                        bg="#003366", fg="white")
        title.pack(pady=20)
        
        # Welcome message
        welcome_frame = tk.Frame(self.root)
        welcome_frame.pack(pady=20)
        
        tk.Label(welcome_frame, text="Welcome! Please set up your account", 
                font=("Arial", 12)).pack()
        
        # Form frame
        form_frame = tk.Frame(self.root)
        form_frame.pack(pady=20, padx=40, fill="both", expand=True)
        
        # Account ID
        id_frame = tk.Frame(form_frame)
        id_frame.pack(fill="x", pady=10)
        
        tk.Label(id_frame, text="Account ID:", font=("Arial", 10, "bold"), 
                width=15, anchor="w").pack(side="left")
        
        self.id_entry = tk.Entry(id_frame, font=("Arial", 10), width=20)
        self.id_entry.pack(side="left", padx=5)
        
        
        # Name
        name_frame = tk.Frame(form_frame)
        name_frame.pack(fill="x", pady=10)
        
        tk.Label(name_frame, text="Account Name:", font=("Arial", 10, "bold"), 
                width=15, anchor="w").pack(side="left")
        
        self.name_entry = tk.Entry(name_frame, font=("Arial", 10), width=30)
        self.name_entry.pack(side="left", padx=5)
        
        # Initial Balance
        balance_frame = tk.Frame(form_frame)
        balance_frame.pack(fill="x", pady=10)
        
        tk.Label(balance_frame, text="Initial Balance:", font=("Arial", 10, "bold"), 
                width=15, anchor="w").pack(side="left")
        
        self.balance_entry = tk.Entry(balance_frame, font=("Arial", 10), width=20)
        self.balance_entry.insert(0, "0.00")
        self.balance_entry.pack(side="left", padx=5)
        
        tk.Label(balance_frame, text="฿ (Optional)", 
                font=("Arial", 9)).pack(side="left")
        
        # Buttons
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=30)
        
        tk.Button(button_frame, text="Start Banking", 
                 width=15, height=2,
                 command=self._start_banking).pack(side="left", padx=10)
        
        tk.Button(button_frame, text="Exit", 
                 width=15, height=2,
                 command=self._exit).pack(side="left", padx=10)
        
    
    def _start_banking(self):
        """Validate and start banking application"""
        # Validate Account ID
        account_id = self.id_entry.get().strip()
        if not account_id:
            msg.showerror("Error", "Please enter or generate an Account ID")
            return
        
        # Validate Name
        name = self.name_entry.get().strip()
        if not name:
            msg.showerror("Error", "Please enter your name")
            return
        
        # Validate Initial Balance
        try:
            balance = float(self.balance_entry.get().strip())
            if balance < 0:
                raise ValueError("Balance cannot be negative")
            balance = round(balance, 2)
        except ValueError:
            msg.showerror("Error", "Please enter a valid initial balance")
            return
        
        # Save data
        self.account_id = account_id
        self.account_name = name
        self.initial_balance = balance
        self.should_start = True
        
        # Close welcome screen
        self.root.destroy()
    
    def _exit(self):
        """Exit application"""
        if msg.askyesno("Exit", "Are you sure you want to exit?"):
            self.should_start = False
            self.root.destroy()
    
    def get_account_info(self):
        """Return account information"""
        return {
            'should_start': self.should_start,
            'account_id': self.account_id,
            'name': self.account_name,
            'initial_balance': self.initial_balance
        }


class BankingOperations:
    """Handles core banking operations logic"""
    
    def __init__(self, account, currencies):
        self.account = account
        self.currencies = currencies
        self.transaction_manager = TransactionManager()
        self.exchange_calculator = CurrencyExchangeCalculator()
    
    def process_deposit(self, amount):
        """Process a deposit transaction"""
        self.transaction_manager.validate_amount(amount)
        return self.account.deposit(amount)
    
    def process_withdrawal(self, amount):
        """Process a withdrawal transaction"""
        self.transaction_manager.validate_amount(amount)
        return self.account.withdraw(amount)
    
    def process_currency_exchange(self, currency_code, amount):
        """Process currency exchange"""
        self.transaction_manager.validate_amount(amount)
        currency = self.currencies[currency_code]
        thb_amount = currency.exchange_to_thb(amount)
        
        if thb_amount > self.account.balance:
            raise ValueError("Insufficient funds")
        
        self.account.exchange(thb_amount)
        currency.amount += amount
        return True
    
    def process_bill_payment(self, amount, currency_code):
        """Process bill payment"""
        self.transaction_manager.validate_amount(amount)
        
        now = datetime.now()
        if currency_code == "THB":
            if amount > self.account.balance:
                raise ValueError(f"Insufficient THB funds. Available: {self.account.balance:.2f} ฿")
            
            self.account.balance -= amount
            thb_amount = amount
            payment_detail = f"{now.strftime('%Y-%m-%d')} {now.strftime('%H:%M')} Bill Payment: -{amount:.2f} ฿"
        else:
            currency = self.currencies[currency_code]
            if amount > currency.amount:
                raise ValueError(f"Insufficient {currency_code} funds. Available: {currency.amount:.2f} {currency.symbol}")
            
            currency.amount -= amount
            thb_amount = currency.exchange_to_thb(amount)
            payment_detail = f"{now.strftime('%Y-%m-%d')} {now.strftime('%H:%M')} Bill Payment: -{amount:.2f} {currency.symbol}"
        
        self.account.outcome.append(thb_amount)
        self.account.all_details.append(payment_detail)
        return True


# ----- Main Application Class -----

class BankApp:
    def __init__(self, account_id, name, initial_balance):
        self.root = tk.Tk()
        self.root.title("KMITL BANK")
        self.root.geometry("500x500")

        # Create standard account with user's information
        self.account = StandardAccount(account_id, name, initial_balance)
        
        # Initialize currencies using polymorphism
        self.currencies = {
            "USD": StandardCurrency("$", 32),
            "EUR": StandardCurrency("€", 35),
            "JPY": StandardCurrency("¥", 0.30),
            "GBP": StandardCurrency("£", 40)
        }
        
        # Initialize business logic handler
        self.banking_ops = BankingOperations(self.account, self.currencies)
        
        # Initialize UI helpers
        self.chart_processor = ChartDataProcessor()
        
        self._setup_ui()
        self.root.mainloop()
    
    def _setup_ui(self):
        """Set up the main UI"""
        # Account info
        self.acc_id = tk.Label(self.root, text=f"Account ID: {self.account.account_id}")
        self.acc_id.pack(anchor="w")
        
        self.name = tk.Label(self.root, text=f"Name: {self.account.name}")
        self.name.pack(anchor="w")
        
        tk.Label(self.root, text="").pack()
        
        self.account_balance = tk.Label(self.root, text=f"Account Balance: {self.account.balance:.2f} ฿")
        self.account_balance.pack()
        
        # Buttons
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=30, expand=True)
        
        button_frame.grid_columnconfigure(0, weight=1)
        button_frame.grid_columnconfigure(1, weight=1)
        
        buttons = [
            ("Deposit", self.deposit, 0, 0),
            ("Withdraw", self.withdraw, 3, 0),
            ("Exchange", self.exchange, 1, 0),
            ("Graph", self.option_graph, 1, 1),
            ("Show Currency", self.show_all_currency, 2, 0),
            ("Transaction", self.show_transactions, 2, 1),
            ("Pay bill", self.pay_bill, 0, 1),
            ("Account Info", self.show_account_info, 3, 1),
        ]
        
        for text, command, row, col in buttons:
            btn = tk.Button(button_frame, text=text, width=25, height=3, command=command)
            btn.grid(row=row, column=col, padx=5, pady=10, sticky="ew")
    
    def show_account_info(self):
        """Show detailed account information"""
        window = tk.Toplevel(self.root)
        window.title("Account Information")
        window.geometry("350x250")
        
        tk.Label(window, text="Account Details", font=("Arial", 14, "bold")).pack(pady=10)
        
        info_frame = tk.Frame(window)
        info_frame.pack(pady=20, padx=20, fill="both")
        
        details = [
            ("Account ID:", self.account.account_id),
            ("Account Holder:", self.account.name),
            ("Account Type:", "Standard Account"),
            ("Current Balance:", f"{self.account.balance:.2f} ฿"),
            ("Total Income:", f"{self.account.get_total_income():.2f} ฿"),
            ("Total Outcome:", f"{self.account.get_total_outcome():.2f} ฿"),
            ("Net Worth:", f"{self.account.get_total_income() - self.account.get_total_outcome():.2f} ฿"),
        ]
        
        for label, value in details:
            row_frame = tk.Frame(info_frame)
            row_frame.pack(fill="x", pady=5)
            
            tk.Label(row_frame, text=label, font=("Arial", 10, "bold"), anchor="w", width=15).pack(side="left")
            tk.Label(row_frame, text=value, font=("Arial", 10), anchor="w").pack(side="left")
        
        tk.Button(window, text="Close", command=window.destroy).pack(pady=20)
    
    def deposit(self):
        window = tk.Toplevel(self.root)
        window.title("Deposit Money")
        window.geometry("310x173")
        
        tk.Label(window, text="Enter amount of money:").pack(pady=10)
        amount_entry = tk.Entry(window)
        amount_entry.pack(pady=10)
        
        button_frame = tk.Frame(window)
        button_frame.pack(pady=20)
        
        def handle_deposit():
            try:
                amount = float(amount_entry.get())
                self.banking_ops.process_deposit(amount)
                self.update_balance_display()
                window.destroy()
                msg.showinfo("Deposit", f"Deposit successful\nCurrent balance: {self.account.balance:.2f}")
            except ValueError as e:
                msg.showerror("Error", str(e))
        
        tk.Button(button_frame, text="Enter", command=handle_deposit).grid(row=0, column=0, padx=10)
        tk.Button(button_frame, text="Cancel", command=window.destroy).grid(row=0, column=1, padx=10)
    
    def withdraw(self):
        window = tk.Toplevel(self.root)
        window.title("Withdraw Money")
        window.geometry("310x173")
        
        tk.Label(window, text="Enter amount of money:").pack(pady=10)
        amount_entry = tk.Entry(window)
        amount_entry.pack(pady=10)
        
        button_frame = tk.Frame(window)
        button_frame.pack(pady=20)
        
        def handle_withdraw():
            try:
                amount = float(amount_entry.get())
                self.banking_ops.process_withdrawal(amount)
                self.update_balance_display()
                window.destroy()
                msg.showinfo("Withdraw", f"Withdrawal successful\nCurrent balance: {self.account.balance:.2f}")
            except ValueError as e:
                msg.showerror("Error", str(e))
        
        tk.Button(button_frame, text="Enter", command=handle_withdraw).grid(row=0, column=0, padx=10)
        tk.Button(button_frame, text="Cancel", command=window.destroy).grid(row=0, column=1, padx=10)
    
    def exchange(self):
        window = tk.Toplevel(self.root)
        window.title("Currency Exchange")
        window.geometry("400x300")
        
        tk.Label(window, text="Currency Exchange Options").pack(pady=10)
        
        for currency_code, currency in self.currencies.items():
            rate_text = f"{currency_code} ≈ {currency.rate} THB"
            tk.Button(window, text=rate_text, 
                     command=lambda c=currency_code: self.exchange_currency(c)).pack(pady=5)
        
        tk.Button(window, text="Close", command=window.destroy).pack(pady=20)
    
    def exchange_currency(self, currency_code):
        window = tk.Toplevel(self.root)
        window.title(f"Exchange {currency_code}")
        window.geometry("300x200")
        
        tk.Label(window, text=f"Enter amount in {currency_code}:").pack(pady=10)
        entry_var = tk.StringVar()
        amount_entry = tk.Entry(window, textvariable=entry_var)
        amount_entry.pack(pady=10)
        
        result_var = tk.StringVar()
        result_label = tk.Label(window, textvariable=result_var)
        result_label.pack(pady=10)
        
        def on_change(*args):
            try:
                value = entry_var.get()
                if value and value.replace('.', '', 1).isdigit():
                    amount = float(value)
                    currency = self.currencies[currency_code]
                    result_var.set(f"≈ {currency.exchange_to_thb(amount):.2f} THB")
                else:
                    result_var.set("Please enter a valid number")
            except:
                result_var.set("Error")
        
        entry_var.trace_add("write", on_change)
        
        def confirm_exchange():
            try:
                amount = float(amount_entry.get())
                self.banking_ops.process_currency_exchange(currency_code, amount)
                self.update_balance_display()
                window.destroy()
                msg.showinfo("Exchange", f"Exchanged {amount:.2f} {currency_code}")
            except ValueError as e:
                msg.showerror("Error", str(e))
        
        button_frame = tk.Frame(window)
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="Enter", command=confirm_exchange).grid(row=0, column=0, padx=10)
        tk.Button(button_frame, text="Cancel", command=window.destroy).grid(row=0, column=1, padx=10)
    
    def option_graph(self):
        window = tk.Toplevel(self.root)
        window.title("Graph Options")
        window.geometry("300x250")
        
        tk.Label(window, text="Choose graph type:").pack(pady=15)
        
        tk.Button(window, text="Income & Outcome Pie Chart", command=self.show_pie_chart).pack(pady=5)
        tk.Button(window, text="Net Worth Bar Graph", command=self.show_net_worth_graph).pack(pady=5)
        tk.Button(window, text="Close", command=window.destroy).pack(pady=10)
    
    
    def show_pie_chart(self):
        pie_chart = PieChartRenderer()
        data = [sum(self.account.income), sum(self.account.outcome)]
        labels = ["Income", "Outcome"]
        
        if pie_chart.render(data, labels):
            pie_chart.cleanup()
    
    def show_net_worth_graph(self):
        """Show Net Worth analysis with bar chart"""
        bar_chart = BarChartRenderer()
        
        total_income = sum(self.account.income)
        total_outcome = sum(self.account.outcome)
        net_worth = total_income - total_outcome
        current_balance = self.account.balance
        
        # Calculate total currency value in THB using utility class
        total_currency_thb = self.banking_ops.exchange_calculator.get_total_currency_value_in_thb(self.currencies)
        
        data = [total_income, total_outcome, net_worth, current_balance, total_currency_thb]
        labels = ["Total Income", "Total Outcome", "Net Worth", "Current Balance", "Currency Value"]
        
        # Filter out negative values for display using utility class
        filtered_data, filtered_labels = self.chart_processor.filter_positive_values(data, labels)
        
        if len(filtered_data) > 0:
            if bar_chart.render(filtered_data, filtered_labels):
                bar_chart.cleanup()
        else:
            msg.showinfo("Graph", "No positive data to display")
    
    def show_assets_pie_chart(self):
        """Show assets distribution as pie chart"""
        # Prepare data using utility class
        currency_values, currency_labels = self.chart_processor.prepare_asset_data(
            self.account.balance, self.currencies)
        
        if len(currency_values) >= 2:
            # Use the custom pie chart for assets
            if self._render_assets_pie_chart(currency_values, currency_labels):
                pass  # Chart rendered successfully
        elif len(currency_values) == 1:
            msg.showinfo("Assets", f"Only one asset type: {currency_labels[0]} = {currency_values[0]:.2f} THB")
        else:
            msg.showinfo("Assets", "No assets to display")
    
    def _render_assets_pie_chart(self, data, labels):
        """Custom pie chart renderer for assets"""
        import turtle as t
        
        if sum(data) == 0:
            msg.showinfo("Graph", "No data to display")
            return False
        
        t.clearscreen()
        t.speed(0)
        t.width(2)
        t.hideturtle()
        
        total = sum(data)
        colors = ["green", "blue", "orange", "purple", "red", "yellow"]
        
        # Draw pie chart
        current_angle = 90
        for i, (value, label) in enumerate(zip(data, labels)):
            angle = (value / total) * 360
            color = colors[i % len(colors)]
            
            t.goto(0, 0)
            t.setheading(current_angle)
            t.fillcolor(color)
            t.begin_fill()
            
            t.forward(100)
            t.left(90)
            t.circle(100, angle)
            t.left(90)
            t.forward(100)
            t.left(180)
            
            t.end_fill()
            current_angle += angle
        
        # Draw legend
        t.width(0)
        t.penup()
        legend_y = -170
        
        for i, (value, label) in enumerate(zip(data, labels)):
            color = colors[i % len(colors)]
            t.goto(0, legend_y - (i * 30))
            
            # Draw color circle
            t.fillcolor(color)
            t.begin_fill()
            t.circle(10)
            t.end_fill()
            
            # Draw label
            t.goto(20, legend_y - (i * 30) - 5)
            t.write(f"{label}: {value:.2f} THB", font=("Arial", 10, "normal"))
        
        t.hideturtle()
        t.done()
        return True
    
    def show_all_currency(self):
        window = tk.Toplevel(self.root)
        window.title("All Currency")
        window.geometry("300x280")
        
        tk.Label(window, text="Currency Owned").pack(pady=10)
        
        for currency_code, currency in self.currencies.items():
            tk.Label(window, text=f"{currency_code}: {currency.amount:.2f} {currency.symbol}").pack()
        
        button_frame = tk.Frame(window)
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="Assets Distribution Pie Chart", command=self.show_assets_pie_chart).grid(row=0, column=0, padx=10)

        tk.Button(button_frame, text="Close", 
                 command=window.destroy).grid(row=1, column=0, columnspan=2, padx=10, pady=10)
    
    def show_transactions(self):
        window = tk.Toplevel(self.root)
        window.title("Transaction History")
        window.geometry("400x350")
        
        tk.Label(window, text="Transaction History", font=("Arial", 14, "bold")).pack(pady=10)
        
        frame = tk.Frame(window)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        text_widget = tk.Text(frame, wrap="word", height=10)
        scrollbar = tk.Scrollbar(frame, orient="vertical", command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)
        
        text_widget.insert("end", "=== TRANSACTION ===\n")
        for i, detail in enumerate(self.account.all_details, 1):
            text_widget.insert("end", f"{i}. {detail}\n")

        text_widget.config(state="disabled")
        
        text_widget.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Export button
        export_button = tk.Button(window, text="Export to .txt", 
                                command=self.export_transactions,
                                bg="#4CAF50", fg="white", font=("Arial", 10, "bold"))
        export_button.pack(pady=5)
        
        tk.Button(window, text="Close", command=window.destroy).pack(pady=5)
    
    def update_balance_display(self):
        self.account_balance.config(text=f"Account Balance: {self.account.balance:.2f} ฿")
    
    def export_transactions(self):
        """Export transaction history to .txt file"""
        try:
            import os
            
            if not self.account.all_details:
                msg.showinfo("Export", "No transactions to export.")
                return
            
            # Create filename automatically
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"Transaction_History_{self.account.account_id}_{timestamp}.txt"
            
            # Create the file in the same directory as the script
            desktop_path = os.path.expanduser("~/Desktop")
            full_path = os.path.join(desktop_path, filename)
            
            with open(full_path, 'w', encoding='utf-8') as file:
                # Write header
                file.write("=" * 60 + "\n")
                file.write("KMITL BANK - TRANSACTION HISTORY REPORT\n")
                file.write("=" * 60 + "\n\n")
                
                # Write account info
                file.write(f"Account ID: {self.account.account_id}\n")
                file.write(f"Account Holder: {self.account.name}\n")
                file.write(f"Export Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                file.write(f"Current Balance: {self.account.balance:.2f} ฿\n\n")
                
                # Write summary
                file.write("-" * 40 + "\n")
                file.write("ACCOUNT SUMMARY\n")
                file.write("-" * 40 + "\n")
                file.write(f"Total Income: {self.account.get_total_income():.2f} ฿\n")
                file.write(f"Total Outcome: {self.account.get_total_outcome():.2f} ฿\n")
                file.write(f"Net Worth: {self.account.get_total_income() - self.account.get_total_outcome():.2f} ฿\n")
                file.write(f"Total Transactions: {len(self.account.all_details)}\n\n")
                
                # Write currency holdings
                file.write("-" * 40 + "\n")
                file.write("CURRENCY HOLDINGS\n")
                file.write("-" * 40 + "\n")
                file.write(f"THB: {self.account.balance:.2f} ฿\n")
                
                total_currency_value = 0
                for currency_code, currency in self.currencies.items():
                    if currency.amount > 0:
                        thb_value = currency.exchange_to_thb(currency.amount)
                        file.write(f"{currency_code}: {currency.amount:.2f} {currency.symbol} (≈ {thb_value:.2f} THB)\n")
                        total_currency_value += thb_value
                
                file.write(f"\nTotal Currency Value in THB: {total_currency_value:.2f} ฿\n")
                file.write(f"Total Assets Value: {self.account.balance + total_currency_value:.2f} ฿\n\n")
                
                # Write transaction details
                file.write("-" * 40 + "\n")
                file.write("TRANSACTION DETAILS\n")
                file.write("-" * 40 + "\n")
                
                for i, detail in enumerate(self.account.all_details, 1):
                    file.write(f"{i:3d}. {detail}\n")
                
                file.write("\n" + "=" * 60 + "\n")
                file.write("End of Report\n")
                file.write("=" * 60 + "\n")
            
            msg.showinfo("Export Successful", 
                       f"Transaction history exported successfully!\n\n"
                       f"📁 File saved to Desktop:\n{filename}\n\n"
                       f"📊 Total transactions: {len(self.account.all_details)}\n"
                       f"💾 File size: {os.path.getsize(full_path)} bytes")
            
        except Exception as e:
            msg.showerror("Export Error", f"Failed to export transactions:\n{str(e)}")

    def pay_bill(self):
        """Pay bill feature using owned currencies"""
        window = tk.Toplevel(self.root)
        window.title("Pay Bill")
        window.geometry("400x500")

        tk.Label(window, text="Pay Bill", font=("Arial", 16, "bold")).pack(pady=10)

        currency_frame = tk.Frame(window)
        currency_frame.pack(pady=10)
        
        tk.Label(currency_frame, text="Select Currency:", font=("Arial", 12, "bold")).pack()
        
        selected_currency = tk.StringVar(value="THB")
        
        currencies = ["THB"] + list(self.currencies.keys())
        for currency in currencies:
            if currency == "THB":
                available_amount = self.account.balance
                rate_text = f"{currency} (Available: {available_amount:.2f} ฿)"
            else:
                available_amount = self.currencies[currency].amount
                rate_text = f"{currency} (Available: {available_amount:.2f} {self.currencies[currency].symbol})"
            
            tk.Radiobutton(currency_frame, text=rate_text, 
                        variable=selected_currency, value=currency).pack(anchor="w")
        
        amount_frame = tk.Frame(window)
        amount_frame.pack(pady=10)
        
        tk.Label(amount_frame, text="Enter Amount to Pay:").pack()
        
        entry_var = tk.StringVar()
        amount_entry = tk.Entry(amount_frame, textvariable=entry_var, width=20)
        amount_entry.pack(pady=5)

        
        available_var = tk.StringVar()
        available_label = tk.Label(amount_frame, textvariable=available_var)
        available_label.pack(pady=5)
        
        conversion_var = tk.StringVar()
        conversion_label = tk.Label(amount_frame, textvariable=conversion_var)
        conversion_label.pack(pady=5)
        
        def on_currency_change(*args):
            currency = selected_currency.get()
            
            if currency == "THB":
                available_amount = self.account.balance
                available_var.set(f"Available: {available_amount:.2f} ฿")
                conversion_var.set("")
            else:
                available_amount = self.currencies[currency].amount
                symbol = self.currencies[currency].symbol
                available_var.set(f"Available: {available_amount:.2f} {symbol}")
                
        selected_currency.trace_add("write", on_currency_change)
        on_currency_change()
        
        button_frame = tk.Frame(window)
        button_frame.pack(pady=20)
        
        def confirm_payment():
            try:
                amount = float(amount_entry.get())
                currency = selected_currency.get()
                
                # Use banking operations class for payment processing
                self.banking_ops.process_bill_payment(amount, currency)
                
                if currency == "THB":
                    payment_text = f"{amount:.2f} THB"
                else:
                    currency_obj = self.currencies[currency]
                    thb_amount = currency_obj.exchange_to_thb(amount)
                    payment_text = f"{amount:.2f} {currency} (≈ {thb_amount:.2f} THB)"

                self.update_balance_display()
                window.destroy()
                msg.showinfo("Payment Successful", 
                        f"Bill payment successful!\n\n"
                        f"Paid: {payment_text}\n"
                        f"Payment processed using your {currency} balance.")
                
            except ValueError as e:
                msg.showerror("Error", str(e))
            except Exception as e:
                msg.showerror("Error", f"Payment failed: {str(e)}")
        
        tk.Button(button_frame, text="Pay Bill", 
                command=confirm_payment,
                width=12, height=2).pack(side="left", padx=10)
        
        tk.Button(button_frame, text="Cancel", 
                command=window.destroy,
                width=12, height=2).pack(side="left", padx=10)


# ----- Main Execution -----

if __name__ == "__main__":
    # Show welcome screen first
    welcome = WelcomeScreen()
    account_info = welcome.get_account_info()
    
    if account_info['should_start']:
        BankApp(
            account_info['account_id'],
            account_info['name'],
            account_info['initial_balance']
        )