# filename: cmd_interface.py

class UserInputHandler:
    def __init__(self):
        pass
    
    def get_player_names(self, num_players):
        """
        获取用户输入的玩家名称。
        :param num_players: 玩家数量
        :return: 玩家列表
        """
        return [input(f"请输入玩家 {i+1} 的名字：") for i in range(num_players)]

    def show_result(self, results):
        """
        打印比牌结果。
        :param results: 比赛结果
        """
        print("比赛结果为：")
        for idx, result in enumerate(results):
            player_name = "玩家" + str(result["player_index"]) if isinstance(result.get('player_index'), int) else result['player']
            hand_ranking = result['hand_ranking']
            winning_card = ', '.join([str(card.rank) for card in sorted(result['winning_card'])])
            print(f"{player_name} 获得 {hand_ranking} 段位，赢得以下牌：{winning_card}")