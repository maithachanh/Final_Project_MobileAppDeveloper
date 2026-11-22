"""
Group Expense Tracker & Minimal Debt Settlement Algorithm (Splitwise for Travel).
Computes net balances and generates the minimal number of debt transfers
so group members can easily settle up without confusion.
"""
from typing import Dict, Any, List

class ExpenseSplitterService:
    def calculate_settlement(self, expenses: List[Dict[str, Any]], members: List[str]) -> Dict[str, Any]:
        """
        Calculate individual balances and optimal debt settlement transactions.
        Each expense: {"payer": str, "amount": float, "category": str, "split_with": List[str]}
        """
        if not members:
            # Derive members from expenses
            all_people = set()
            for exp in expenses:
                all_people.add(exp["payer"])
                for p in exp.get("split_with", []):
                    all_people.add(p)
            members = list(all_people)

        # 1. Calculate net balance for each person
        # Net balance = Total Paid - Total Share Owed
        net_balances = {m: 0.0 for m in members}
        total_trip_spent = 0.0

        for exp in expenses:
            amount = float(exp["amount"])
            payer = exp["payer"]
            split_with = exp.get("split_with") or members
            total_trip_spent += amount

            # Payer gets credit
            if payer in net_balances:
                net_balances[payer] += amount

            # Split among recipients
            share = amount / max(1, len(split_with))
            for person in split_with:
                if person in net_balances:
                    net_balances[person] -= share

        # 2. Greedy Debt Settlement Algorithm
        # Separate into debtors (net < 0) and creditors (net > 0)
        debtors = []
        creditors = []

        for person, bal in net_balances.items():
            rounded_bal = round(bal, 0)
            if rounded_bal < -1:
                debtors.append({"person": person, "amount": -rounded_bal})
            elif rounded_bal > 1:
                creditors.append({"person": person, "amount": rounded_bal})

        # Sort descending to minimize transfer count
        debtors.sort(key=lambda x: x["amount"], reverse=True)
        creditors.sort(key=lambda x: x["amount"], reverse=True)

        settlements = []
        d_idx = 0
        c_idx = 0

        while d_idx < len(debtors) and c_idx < len(creditors):
            debtor = debtors[d_idx]
            creditor = creditors[c_idx]

            transfer_amount = min(debtor["amount"], creditor["amount"])
            if transfer_amount > 0:
                settlements.append({
                    "from_person": debtor["person"],
                    "to_person": creditor["person"],
                    "amount": round(transfer_amount),
                    "currency": "VND",
                    "formatted_text": f"👉 {debtor['person']} chuyển cho {creditor['person']}: {int(transfer_amount):,} VND"
                })

            debtor["amount"] -= transfer_amount
            creditor["amount"] -= transfer_amount

            if debtor["amount"] <= 1:
                d_idx += 1
            if creditor["amount"] <= 1:
                c_idx += 1

        return {
            "total_trip_spent": round(total_trip_spent),
            "members_count": len(members),
            "net_balances": {k: round(v) for k, v in net_balances.items()},
            "settlements": settlements,
            "summary_message": (
                f"Đã tối ưu hóa thanh toán: Toàn bộ chi phí nhóm được thanh lý công bằng chỉ qua {len(settlements)} giao dịch chuyển khoản."
            )
        }

expense_splitter = ExpenseSplitterService()
