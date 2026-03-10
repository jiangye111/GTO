from __future__ import annotations

from dataclasses import dataclass
import argparse

RANKS = "AKQJT98765432"


@dataclass(frozen=True)
class Strategy:
    raise_pct: int = 0
    call_pct: int = 0
    fold_pct: int = 0
    note: str = ""

    def normalize(self) -> "Strategy":
        total = self.raise_pct + self.call_pct + self.fold_pct
        if total == 100:
            return self
        if total == 0:
            return Strategy(0, 0, 100, self.note)
        scale = 100 / total
        rp = round(self.raise_pct * scale)
        cp = round(self.call_pct * scale)
        fp = 100 - rp - cp
        return Strategy(rp, cp, fp, self.note)


def normalize_hand(raw_hand: str) -> str:
    hand = raw_hand.strip().upper()
    if len(hand) == 2:
        r1, r2 = hand[0], hand[1]
        if r1 not in RANKS or r2 not in RANKS:
            raise ValueError(f"Invalid hand: {raw_hand}")
        if r1 == r2:
            return f"{r1}{r2}"
        ordered = "".join(sorted([r1, r2], key=lambda r: RANKS.index(r)))
        return ordered + "O"
    if len(hand) == 3:
        r1, r2, suited = hand[0], hand[1], hand[2]
        if r1 not in RANKS or r2 not in RANKS:
            raise ValueError(f"Invalid hand: {raw_hand}")
        if suited not in ("S", "O"):
            raise ValueError(f"Hand must end with s/o: {raw_hand}")
        if r1 == r2:
            return f"{r1}{r2}"
        ordered = "".join(sorted([r1, r2], key=lambda r: RANKS.index(r)))
        return ordered + suited
    raise ValueError(f"Invalid hand format: {raw_hand}")


SPOT_RANGES: dict[str, dict[str, Strategy]] = {
    "BTN open": {
        "AA": Strategy(100, 0, 0, "顶端价值，始终加注。"),
        "KK": Strategy(100, 0, 0, "顶端价值，始终加注。"),
        "QQ": Strategy(100, 0, 0, "顶端价值，始终加注。"),
        "JJ": Strategy(100, 0, 0, "强价值。"),
        "TT": Strategy(100, 0, 0, "强价值。"),
        "99": Strategy(100, 0, 0, "中高口袋对，主要开局。"),
        "88": Strategy(95, 0, 5, "高频开局。"),
        "77": Strategy(90, 0, 10, "高频开局。"),
        "66": Strategy(85, 0, 15, "高频开局。"),
        "55": Strategy(80, 0, 20, "可实现赔率，偏开局。"),
        "44": Strategy(70, 0, 30, "接近边缘。"),
        "33": Strategy(65, 0, 35, "边缘开局。"),
        "22": Strategy(60, 0, 40, "低频保留。"),
        "AKS": Strategy(100, 0, 0, "顶端同花大牌。"),
        "AQS": Strategy(100, 0, 0, "强价值同花 Ax。"),
        "AJS": Strategy(100, 0, 0, "强价值同花 Ax。"),
        "ATS": Strategy(95, 0, 5, "高频开局。"),
        "A5S": Strategy(95, 0, 5, "轮子同花 A，兼具顺子潜力。"),
        "A4S": Strategy(90, 0, 10, "常见平衡开局。"),
        "KQS": Strategy(100, 0, 0, "强同花 broadway。"),
        "KJS": Strategy(95, 0, 5, "高频开局。"),
        "QJS": Strategy(95, 0, 5, "连接与同花潜力优秀。"),
        "JTS": Strategy(90, 0, 10, "典型同花连张开局。"),
        "T9S": Strategy(85, 0, 15, "同花连张。"),
        "98S": Strategy(80, 0, 20, "中等频率开局。"),
        "AKO": Strategy(100, 0, 0, "强价值 offsuit broadway。"),
        "AQO": Strategy(95, 0, 5, "高频开局。"),
        "AJO": Strategy(85, 0, 15, "常见开局。"),
        "KQO": Strategy(80, 0, 20, "边缘但可开局。"),
        "QJO": Strategy(45, 0, 55, "低频混合。"),
    },
    "CO open": {
        "AA": Strategy(100, 0, 0, "始终开局。"),
        "KK": Strategy(100, 0, 0, "始终开局。"),
        "QQ": Strategy(100, 0, 0, "始终开局。"),
        "99": Strategy(95, 0, 5, "高频开局。"),
        "66": Strategy(75, 0, 25, "中频开局。"),
        "22": Strategy(45, 0, 55, "低频开局。"),
        "AKS": Strategy(100, 0, 0, "强价值。"),
        "A5S": Strategy(85, 0, 15, "平衡用 wheel Axs。"),
        "KTS": Strategy(60, 0, 40, "边缘同花 Kx。"),
        "Q9S": Strategy(55, 0, 45, "边缘同花 Qx。"),
        "J9S": Strategy(65, 0, 35, "可玩性较好。"),
        "T8S": Strategy(50, 0, 50, "临界同花连张。"),
        "AKO": Strategy(100, 0, 0, "强价值。"),
        "AJO": Strategy(70, 0, 30, "中频开局。"),
        "KJO": Strategy(45, 0, 55, "边缘开局。"),
        "QJO": Strategy(35, 0, 65, "低频混合。"),
    },
    "BB vs BTN open": {
        "AA": Strategy(75, 25, 0, "以 3bet 为主，保留部分平跟保护平跟范围。"),
        "KK": Strategy(70, 30, 0, "高频 3bet。"),
        "QQ": Strategy(60, 40, 0, "混合策略。"),
        "JJ": Strategy(45, 55, 0, "对 BTN 可混合。"),
        "TT": Strategy(35, 60, 5, "多为平跟，部分 3bet。"),
        "99": Strategy(25, 65, 10, "以防守为主。"),
        "A5S": Strategy(40, 50, 10, "经典轮子 A 作为 bluff 3bet。"),
        "A4S": Strategy(35, 55, 10, "bluff/value 混合。"),
        "KQS": Strategy(20, 70, 10, "高可玩性同花 broadway。"),
        "QJS": Strategy(15, 75, 10, "防守主力。"),
        "JTS": Strategy(10, 80, 10, "以平跟实现权益。"),
        "T9S": Strategy(10, 75, 15, "同花连张防守。"),
        "98S": Strategy(8, 72, 20, "接近边缘。"),
        "AKO": Strategy(65, 30, 5, "强价值，主要 3bet。"),
        "AQO": Strategy(40, 45, 15, "混合 3bet 与 call。"),
        "AJO": Strategy(20, 55, 25, "以平跟为主。"),
        "KQo": Strategy(15, 45, 40, "临界防守。"),
    },
    "SB vs CO open 3bet": {
        "AA": Strategy(100, 0, 0, "纯价值 3bet。"),
        "KK": Strategy(100, 0, 0, "纯价值 3bet。"),
        "QQ": Strategy(95, 0, 5, "高频价值 3bet。"),
        "JJ": Strategy(85, 0, 15, "主要价值 3bet。"),
        "TT": Strategy(70, 0, 30, "混合 3bet。"),
        "AKS": Strategy(100, 0, 0, "强价值。"),
        "AQS": Strategy(85, 0, 15, "主要 3bet。"),
        "A5S": Strategy(60, 0, 40, "常见 bluff 3bet。"),
        "A4S": Strategy(50, 0, 50, "轮子 bluff 组合。"),
        "KQS": Strategy(45, 0, 55, "混合攻击。"),
        "QJs": Strategy(30, 0, 70, "低频 bluff 3bet。"),
        "AKO": Strategy(90, 0, 10, "高频价值。"),
        "AQO": Strategy(50, 0, 50, "混合。"),
        "AJO": Strategy(30, 0, 70, "边缘 bluff。"),
    },
}


def canonicalize_spot(spot: str) -> str:
    cleaned = " ".join(spot.strip().split())
    for key in SPOT_RANGES:
        if cleaned.lower() == key.lower():
            return key
    raise KeyError(
        f"Unsupported spot: {spot}. Available: {', '.join(sorted(SPOT_RANGES.keys()))}"
    )


def recommend(spot: str, hand: str) -> Strategy:
    canonical_spot = canonicalize_spot(spot)
    normalized_hand = normalize_hand(hand)
    hand_map = {
        k.upper(): v.normalize() for k, v in SPOT_RANGES[canonical_spot].items()
    }
    if normalized_hand in hand_map:
        return hand_map[normalized_hand]
    return Strategy(0, 0, 100, "该手牌不在当前简化 GTO 范围内，默认弃牌。")


def format_output(spot: str, hand: str, strategy: Strategy) -> str:
    return (
        f"Spot: {spot}\n"
        f"Hand: {normalize_hand(hand)}\n"
        f"Raise: {strategy.raise_pct}%\n"
        f"Call: {strategy.call_pct}%\n"
        f"Fold: {strategy.fold_pct}%\n"
        f"Note: {strategy.note}"
    )


def interactive_loop() -> None:
    print("GTO Assistant 交互模式（输入 q 退出）")
    print("可用场景:")
    for s in sorted(SPOT_RANGES.keys()):
        print(f" - {s}")

    while True:
        spot = input("\n请输入场景: ").strip()
        if spot.lower() in {"q", "quit", "exit"}:
            break
        hand = input("请输入手牌 (如 A5s, KQo, 99): ").strip()
        if hand.lower() in {"q", "quit", "exit"}:
            break
        try:
            strategy = recommend(spot, hand)
            print(format_output(canonicalize_spot(spot), hand, strategy))
        except Exception as exc:
            print(f"错误: {exc}")


def main() -> None:
    parser = argparse.ArgumentParser(description="GTO 风格翻前策略助手")
    parser.add_argument("--spot", type=str, help="策略场景，如 'BTN open'")
    parser.add_argument("--hand", type=str, help="手牌，如 A5s / KQo / 99")
    args = parser.parse_args()

    if args.spot and args.hand:
        strategy = recommend(args.spot, args.hand)
        print(format_output(canonicalize_spot(args.spot), args.hand, strategy))
        return

    interactive_loop()


if __name__ == "__main__":
    main()
