from services.negotiation_engine import NegotiationEngine

engine = NegotiationEngine(hp=100, mp=85, lp=75)

round_number = 1

while round_number <= 3:
    offer = float(input(f"Round {round_number} - Enter buyer offer: "))
    result = engine.calculate_counter(offer, round_number)
    print(result)
    
    if result["status"] != "counter":
        break
    
    round_number += 1