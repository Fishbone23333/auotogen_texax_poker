# filename: hand_evaluator.py

class HandEvaluator:
    POKER_RANKINGS = [('Straight Flush', 8), ('Four of a Kind', 7), ('Full House', 6),
                      ('Flush', 5), ('Straight', 4), ('Three of a Kind', 3), 
                      ('Two Pair', 2), ('Pair', 1), ('High Card', 0)]

    def __init__(self):
        pass

    @staticmethod
    def get_hand_ranking(cards: list[str]) -> tuple[str, int]:
        # 根据cards计算牌型及其优先级rank，可拓展更多牌型判断逻辑。
        return "高张", max([Card(card).rank for card in cards])

    @classmethod
    def compare_hands(cls, hand1: list[Card], hand2: list[Card]):
        """比较两者的hand强弱"""
        rank1, _ = cls.get_hand_ranking([str(card) for card in sorted(hand1)])
        rank2, _ = cls.get_hand_ranking([str(card) for card in sorted(hand2)])
        return "结果为平局" if rank1 == rank2 else f"{rank1}赢得了此轮"