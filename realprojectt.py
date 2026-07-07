import tkinter as tk
import tkinter.messagebox as msg
import turtle as t
import random
from abc import ABC, abstractmethod
from datetime import datetime


# ----- Base Classes -----

class BankAccount(ABC):
    """Abstract base class for all bank accounts"""
    def __init__(self, account_id="68011517", name="Sirapong Saichamchan", initial_balance=0.0):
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
    def __init__(self, account_id="68011517", name="Sirapong Saichamchan", initial_balance=0.0):
        super().__init__(account_id, name, initial_balance)
        self.outcome_details = []  # Store detailed outcome info
        self.income_details = []  # Store detailed income info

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
    
    def exchange (self,amount):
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


# ----- Chart Classes -----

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
        t.done()


class BarChartRenderer(ChartRenderer):
    """Bar chart implementation"""
    def render(self, data, labels):
        if sum(data) == 0:
            msg.showinfo("Graph", "No data to display")
            return False
        
        # Calculate scale
        max_value = max(data) if max(data) > 0 else 1
        scale_factor = 200 / max_value
        
        # Calculate spacing
        longest_label = max(labels, key=len)
        label_length = len(longest_label) * 8
        base_gap = 30
        gap = max(base_gap, (label_length // 4) + 10)
        
        # Draw bars
        for i, (value, label) in enumerate(zip(data, labels)):
            self._draw_bar(gap, value * scale_factor, label, value, i)
        
        # Draw axis
        highest_value = max(data)
        t.forward(gap)
        t.stamp()
        t.goto(0, 0)
        t.left(90)
        t.forward(highest_value * scale_factor + gap)
        t.stamp()
        
        return True
    
    def _draw_bar(self, gap, height, label, value, index):
        # Colors for different bars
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
    def render(self, data, labels):
        # Check if there's no data to display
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
    def chartrendercur(self, data, labels):
        if sum(data) == 0:
            msg.showinfo("Graph", "No data to display")
            return False

        # Draw chart
        all_data = [data[0], data[1],data[2],data[3]]
        total = all_data[0] + all_data[1] + all_data[2] + all_data[3]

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
        t.begin_fill()
        t.forward(100)
        t.lt(90)
        t.circle(100, (all_data[2]/total)*360)  
        t.lt(90)
        t.forward(100)
        t.lt(180)
        t.fillcolor("blue")
        t.end_fill()
        t.begin_fill()
        t.forward(100)
        t.lt(90)
        t.circle(100, (all_data[3]/total)*360)  
        t.lt(90)
        t.forward(100)
        t.lt(180)
        t.fillcolor("orange")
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
        t.write(f"\tUSD: {data[0]:.2f} $")
        t.penup()
        t.goto(0,-200)
        t.pendown()
        t.begin_fill()
        t.fillcolor("red")
        t.circle(10)
        t.end_fill()
        t.write(f"\tEUR: {data[1]:.2f} €")
        t.penup()
        t.goto(0,-230)
        t.pendown()
        t.begin_fill()
        t.fillcolor("blue")
        t.circle(10)
        t.end_fill()
        t.write(f"\tJPY: {data[2]:.2f} ¥")
        t.penup()
        t.goto(0,-260)  
        t.pendown()
        t.begin_fill()  
        t.fillcolor("orange")
        t.circle(10)
        t.end_fill()
        t.write(f"\tGBP: {data[3]:.2f} £")
        t.hideturtle()



        pass

# ----- Main Application Class -----

class BankApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("KMITL BANK")
        self.root.geometry("500x500")

        # Create standard account only
        self.account = StandardAccount()
        
        # Initialize currencies using polymorphism
        self.currencies = {
            "USD": StandardCurrency("$", 32),
            "EUR": StandardCurrency("€", 35),
            "JPY": StandardCurrency("¥", 0.30),
            "GBP": StandardCurrency("£", 40)
        }
        
        self._setup_ui()
        self.root.mainloop()
    
    def _setup_ui(self):
        """Set up the main UI"""
        # Account info
        self.acc_id = tk.Label(self.root, text=f"Account ID: {self.account.account_id}")
        self.acc_id.pack(anchor="w")
        
        self.name = tk.Label(self.root, text=f"Name: {self.account.name}")
        self.name.pack(anchor="w")
        
        tk.Label(self.root, text="").pack()  # Blank space
        
        self.account_balance = tk.Label(self.root, text=f"Account Balance: {self.account.balance:.2f} ฿")
        self.account_balance.pack()
        
        # Buttons
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=30, expand=True)
        
        # Grid configuration
        button_frame.grid_columnconfigure(0, weight=1)
        button_frame.grid_columnconfigure(1, weight=1)
        
        # Create buttons
        buttons = [
            ("Deposit", self.deposit, 0, 0),
            ("Withdraw", self.withdraw, 3, 0),
            ("Exchange", self.exchange, 1, 0),
            ("Income & Outcome Graph", self.option_graph, 1, 1),
            ("Show Currency", self.show_all_currency, 2, 0),
            ("Transaction", self.show_transactions, 2, 1),
            ("Pay bill", self.pay_bill, 0, 1),
            ("Account Info", self.show_account_info, 3, 1),  # New showinfo button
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
    
    # Account operations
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
                self.account.deposit(amount)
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
                self.account.withdraw(amount)
                self.update_balance_display()
                window.destroy()
                msg.showinfo("Withdraw", f"Withdrawal successful\nCurrent balance: {self.account.balance:.2f}")
            except ValueError as e:
                msg.showerror("Error", str(e))
        
        tk.Button(button_frame, text="Enter", command=handle_withdraw).grid(row=0, column=0, padx=10)
        tk.Button(button_frame, text="Cancel", command=window.destroy).grid(row=0, column=1, padx=10)
    
    # Currency operations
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
        
        # Live conversion preview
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
                if amount <= 0:
                    raise ValueError("Amount must be positive")
                
                currency = self.currencies[currency_code]
                thb_amount = currency.exchange_to_thb(amount)
                
                if thb_amount > self.account.balance:
                    raise ValueError("Insufficient funds")
                
                # Process exchange
                self.account.exchange(thb_amount)
                currency.amount += amount
                
                self.update_balance_display()
                window.destroy()
                msg.showinfo("Exchange", f"Exchanged {amount:.2f} {currency_code}")
            except ValueError as e:
                msg.showerror("Error", str(e))
        
        button_frame = tk.Frame(window)
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="Enter", command=confirm_exchange).grid(row=0, column=0, padx=10)
        tk.Button(button_frame, text="Cancel", command=window.destroy).grid(row=0, column=1, padx=10)
    
    # Graph operations
    def option_graph(self):
        window = tk.Toplevel(self.root)
        window.title("Graph Options")
        window.geometry("300x200")
        
        tk.Label(window, text="Choose graph type:").pack(pady=15)
        
        tk.Button(window, text="Bar Chart", command=self.show_bar_chart).pack(pady=5)
        tk.Button(window, text="Pie Chart", command=self.show_pie_chart).pack(pady=5)
        tk.Button(window, text="Close", command=window.destroy).pack(pady=10)
    
    def show_bar_chart(self):
        bar_chart = BarChartRenderer()
        data = [sum(self.account.income), sum(self.account.outcome)]
        labels = ["Income", "Outcome"]
        
        if bar_chart.render(data, labels):
            bar_chart.cleanup()
    
    def show_pie_chart(self):
        pie_chart = PieChartRenderer()
        data = [sum(self.account.income), sum(self.account.outcome)]
        labels = ["Income", "Outcome"]
        
        if pie_chart.render(data, labels):
            pie_chart.cleanup()
    
    # Currency display
    def show_all_currency(self):
        window = tk.Toplevel(self.root)
        window.title("All Currency")
        window.geometry("300x280")
        
        tk.Label(window, text="Currency Owned").pack(pady=10)
        
        for currency_code, currency in self.currencies.items():
            tk.Label(window, text=f"{currency_code}: {currency.amount:.2f} {currency.symbol}").pack()
        
        button_frame = tk.Frame(window)
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="Bar Chart", 
                 command=self.show_currency_bar_chart).grid(row=0, column=0, padx=10)
        
        tk.Button(button_frame, text="Pie Chart", 
                 command=self.show_currency_pie_chart).grid(row=0, column=1, padx=10)
        
        tk.Button(button_frame, text="Close", 
                 command=window.destroy).grid(row=1, column=0, columnspan=2, padx=10, pady=10)
    
    def show_currency_bar_chart(self):
        bar_chart = BarChartRenderer()
        data = [currency.amount for currency in self.currencies.values()]
        labels = list(self.currencies.keys())
        
        if bar_chart.render(data, labels):
            bar_chart.cleanup()
    
    def show_currency_pie_chart(self):
        pie_chart = PieChartRenderer()
        data = [currency.amount for currency in self.currencies.values()]
        labels = list(self.currencies.keys())
        
        if pie_chart.chartrendercur(data, labels):
            pie_chart.cleanup()
    
    # Transaction history
    def show_transactions(self):
        window = tk.Toplevel(self.root)
        window.title("Transaction History")
        window.geometry("400x300")
        
        tk.Label(window, text="Transaction History", font=("Arial", 14, "bold")).pack(pady=10)
        
        # Create scrollable text area
        frame = tk.Frame(window)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        text_widget = tk.Text(frame, wrap="word", height=10)
        scrollbar = tk.Scrollbar(frame, orient="vertical", command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)
        
        # Add transaction data
        text_widget.insert("end", "=== TRANSACTION ===\n")
        for i, detail in enumerate(self.account.all_details, 1):
            text_widget.insert("end", f"{i}. {detail}\n")

        text_widget.config(state="disabled")
        
        text_widget.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        tk.Button(window, text="Close", command=window.destroy).pack(pady=10)
    
    def update_balance_display(self):
        self.account_balance.config(text=f"Account Balance: {self.account.balance:.2f} ฿")

    # Add the pay_bill method here, before the main execution
    def pay_bill(self):
        """Pay bill feature using owned currencies"""
        window = tk.Toplevel(self.root)
        window.title("Pay Bill")
        window.geometry("400x500")

        tk.Label(window, text="Pay Bill", font=("Arial", 16, "bold")).pack(pady=10)

        # Currency selection frame
        currency_frame = tk.Frame(window)
        currency_frame.pack(pady=10)
        
        tk.Label(currency_frame, text="Select Currency:", font=("Arial", 12, "bold")).pack()
        
        # Currency selection variable
        selected_currency = tk.StringVar(value="THB")
        
        # Radio buttons for currency selection - show owned amounts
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
        
        # Amount entry frame
        amount_frame = tk.Frame(window)
        amount_frame.pack(pady=10)
        
        tk.Label(amount_frame, text="Enter Amount to Pay:").pack()
        
        entry_var = tk.StringVar()
        amount_entry = tk.Entry(amount_frame, textvariable=entry_var,  width=20)
        amount_entry.pack(pady=5)
        amount_entry.focus()
        
        # Available amount display
        available_var = tk.StringVar()
        available_label = tk.Label(amount_frame, textvariable=available_var)
        available_label.pack(pady=5)
        
        # Conversion display for foreign currencies
        conversion_var = tk.StringVar()
        conversion_label = tk.Label(amount_frame, textvariable=conversion_var)
        conversion_label.pack(pady=5)
        
        # Update available amount when currency changes
        def on_currency_change(*args):
            currency = selected_currency.get()
            
            if currency == "THB":
                available_amount = self.account.balance
                available_var.set(f"Available: {available_amount:.2f} ฿")
                conversion_var.set("")  # No conversion needed for THB
            else:
                available_amount = self.currencies[currency].amount
                symbol = self.currencies[currency].symbol
                available_var.set(f"Available: {available_amount:.2f} {symbol}")
                
                
        selected_currency.trace_add("write", on_currency_change)
        
        # Initialize display
        on_currency_change()
        
        # Buttons frame
        button_frame = tk.Frame(window)
        button_frame.pack(pady=20)
        
        def confirm_payment():
            try:
                amount = float(amount_entry.get())
                currency = selected_currency.get()
                
                if amount <= 0:
                    raise ValueError("Amount must be positive")
                
                # Check if user has enough of the selected currency
                if currency == "THB":
                    available_amount = self.account.balance
                    if amount > available_amount:
                        raise ValueError(f"Insufficient THB funds. Available: {available_amount:.2f} ฿")
                    payment_text = f"{amount:.2f} THB"
                    thb_amount = amount
                else:
                    available_amount = self.currencies[currency].amount
                    if amount > available_amount:
                        raise ValueError(f"Insufficient {currency} funds. Available: {available_amount:.2f} {self.currencies[currency].symbol}")
                    
                    # Calculate THB equivalent for outcome tracking
                    currency_obj = self.currencies[currency]
                    thb_amount = currency_obj.exchange_to_thb(amount)
                    payment_text = f"{amount:.2f} {currency} (≈ {thb_amount:.2f} THB)"
                
                # Show confirmation dialog
                confirm_msg = (f"Confirm Bill Payment?\n\n"
                            f"Amount: {payment_text}\n"
                            f"Available {currency}: {available_amount:.2f}\n"
                            f"Remaining after payment: {available_amount - amount:.2f}")
                
                if msg.askyesno("Confirm Payment", confirm_msg):
                    # Process payment by deducting from owned currency
                    now = datetime.now()
                    if currency == "THB":
                        # Deduct from THB balance and add to outcome
                        self.account.balance -= amount
                        # self.account.outcome.append(amount)
                        self.account.outcome.append(thb_amount)
                        self.account.all_details.append(f"{now.strftime('%Y-%m-%d')} {now.strftime('%H:%M')} Bill Payment: -{amount:.2f} ฿")

                    else:
                        # Deduct from owned currency
                        self.currencies[currency].amount -= amount
                        # Add THB equivalent to outcome for tracking purposes
                        symbol = self.currencies[currency].symbol
                        self.account.outcome.append(thb_amount)
                        self.account.all_details.append(f"{now.strftime('%Y-%m-%d')} {now.strftime('%H:%M')} Bill Payment: -{amount:.2f} {symbol}")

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
        
        # Bind Enter key
        window.bind('<Return>', lambda e: confirm_payment())





# Start application
if __name__ == "__main__":
    BankApp()