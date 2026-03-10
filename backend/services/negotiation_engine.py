class NegotiationEngine:
    def __init__(self, hp, mp, lp):
        self.hp = hp
        self.mp = mp
        self.lp = lp
        self.max_rounds = 3

    def calculate_counter(self, buyer_offer, round_number):
        
        # Accept immediately if buyer_offer >= HP
        if buyer_offer >= self.hp:
            return {"status": "accept", "price": buyer_offer}

        # Reject if below LP
        if buyer_offer < self.lp:
            return {"status": "reject", "price": None}

        # Round-based pricing logic
        if round_number == 1:
            counter = self.hp - (0.2 * (self.hp - self.mp))

        elif round_number == 2:
            counter = self.hp - (0.6 * (self.hp - self.mp))

        elif round_number == 3:
            counter = self.mp - (0.7 * (self.mp - self.lp))

        else:
            return {"status": "reject", "price": None}

        # Ensure counter never goes below LP
        counter = max(counter, self.lp)

        # If buyer_offer >= counter → accept
        if buyer_offer >= counter:
            return {"status": "accept", "price": buyer_offer}

        return {"status": "counter", "price": round(counter, 2)}