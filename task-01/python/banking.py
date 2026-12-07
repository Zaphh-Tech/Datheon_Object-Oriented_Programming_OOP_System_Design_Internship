from abc import ABC, abstractmethod
from decimal import Decimal
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Dict

# ==========================================
# 1. DATA CLASSES (Value Objects)
# ==========================================
@dataclass(frozen=True)
class Transaction:
    """Immutable record of a financial event."""
    amount: Decimal
    transaction_type: str
    timestamp: datetime = field(default_factory=datetime.now)

# ==========================================
# 2. ABSTRACTION & ENCAPSULATION
# ==========================================
class Account(ABC):
    """Abstract base class demonstrating Abstraction and strict Encapsulation."""
    def __init__(self, account_number: str, balance: Decimal = Decimal('0.00')):
        self._account_number = account_number
        # Enforce exactly 2 decimal places upon creation
        self.__balance = balance.quantize(Decimal('0.01')) 
        self._history: List[Transaction] = []

    @property
    def balance(self) -> Decimal:
        return self.__balance

    @property
    def history(self) -> List[Transaction]:
        return self._history.copy()

    def _record(self, amount: Decimal, tx_type: str):
        self._history.append(Transaction(amount, tx_type))

    def deposit(self, amount: Decimal):
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")
        self.__balance += amount
        self.__balance = self.__balance.quantize(Decimal('0.01')) # Force 2 decimal places
        self._record(amount, "DEPOSIT")

    def _withdraw(self, amount: Decimal):
        if amount > self.__balance:
            raise ValueError("Insufficient funds")
        self.__balance -= amount
        self.__balance = self.__balance.quantize(Decimal('0.01'))
        self._record(amount, "WITHDRAWAL")

    @abstractmethod
    def apply_interest(self):
        pass

# ==========================================
# 3. INHERITANCE (Concrete Implementations)
# ==========================================
class SavingsAccount(Account):
    def __init__(self, account_number: str, balance: Decimal, interest_rate: Decimal):
        super().__init__(account_number, balance)
        self.interest_rate = interest_rate

    def apply_interest(self):
        interest = (self.balance * self.interest_rate).quantize(Decimal('0.01'))
        self.deposit(interest)
        return interest

class CheckingAccount(Account):
    def __init__(self, account_number: str, balance: Decimal, overdraft_limit: Decimal):
        super().__init__(account_number, balance)
        self.overdraft_limit = overdraft_limit

    def apply_interest(self):
        return Decimal('0.00')

# ==========================================
# 4. THE BUILDER PATTERN
# ==========================================
class AccountBuilder:
    def __init__(self, account_type: str, account_number: str):
        self._type = account_type
        self._acc_num = account_number
        self._balance = Decimal('0.00')
        self._interest_rate = Decimal('0.00')
        self._overdraft_limit = Decimal('0.00')

    def set_initial_balance(self, amount: Decimal):
        self._balance = amount
        return self

    def set_interest_rate(self, rate: Decimal):
        self._interest_rate = rate
        return self

    def set_overdraft_limit(self, limit: Decimal):
        self._overdraft_limit = limit
        return self

    def build(self) -> Account:
        if self._type == "savings":
            return SavingsAccount(self._acc_num, self._balance, self._interest_rate)
        elif self._type == "checking":
            return CheckingAccount(self._acc_num, self._balance, self._overdraft_limit)
        else:
            raise ValueError("Unknown account type")

# ==========================================
# 5. FACTORY PATTERN
# ==========================================
class AccountFactory:
    @staticmethod
    def create_savings(acc_num: str, initial_balance: Decimal, rate: Decimal) -> Account:
        return (AccountBuilder("savings", acc_num)
                .set_initial_balance(initial_balance)
                .set_interest_rate(rate)
                .build())

    @staticmethod
    def create_checking(acc_num: str, initial_balance: Decimal, overdraft: Decimal) -> Account:
        return (AccountBuilder("checking", acc_num)
                .set_initial_balance(initial_balance)
                .set_overdraft_limit(overdraft)
                .build())

# ==========================================
# 6. POLYMORPHIC DISPATCH (The Engine)
# ==========================================
class LedgerEngine:
    def __init__(self):
        self._accounts: Dict[str, Account] = {}

    def add_account(self, account: Account):
        self._accounts[account._account_number] = account

    def process_end_of_month(self):
        for acc_num, account in self._accounts.items():
            interest = account.apply_interest()
            print(f"[{acc_num}] Interest Applied: ${interest:,.2f} | New Balance: ${account.balance:,.2f}")

# ==========================================
# 7. EXECUTION
# ==========================================
if __name__ == "__main__":
    print("--- Initializing Enterprise Ledger Engine ---")
    ledger = LedgerEngine()

    acc1 = AccountFactory.create_savings("SAV-001", Decimal("1000.00"), Decimal("0.05"))
    acc2 = AccountFactory.create_checking("CHK-001", Decimal("500.00"), Decimal("200.00"))

    ledger.add_account(acc1)
    ledger.add_account(acc2)

    print("\n--- Processing Transaction ---")
    acc1.deposit(Decimal("500.00"))
    
    print("\n--- End of Month (Polymorphic Dispatch) ---")
    ledger.process_end_of_month()

    print("\n--- Transaction History (Dataclasses) ---")
    for tx in acc1.history:
        print(f"{tx.timestamp.strftime('%H:%M:%S')} | {tx.transaction_type}: ${tx.amount}")
