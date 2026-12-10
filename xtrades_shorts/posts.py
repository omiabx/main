LINKS = """JOIN the free Xtrades server: http://discord.gg/xtrades
JOIN XTRADES Trading Community: https://app.xtrades.net/invite/adam.xtct
Find us on X: https://twitter.com/XtradesOfficial
Follow our IG: https://www.instagram.com/xtradesofficial
Check us out on FB: https://www.facebook.com/xtrades/
Visit us at: https://xtrades.net/"""
POSTS = {
 '01_bid_ask': dict(
  title="Why You Lose Money the Second You Buy $SPY",
  summary="Every stock has two prices. The bid is the most a buyer will pay right now, and the ask is the least a seller will take. With a $9.50 bid and a $10 ask, buying 100 shares costs $1,000, and selling right away gets you only $950. That $50 gap is the spread. Busy tickers like SPY usually have a one-cent spread, while small stocks and many options can have big ones. A limit order lets you set your own price.",
  tags="#bidask #spread #SPY #limitorder #stockmarket #tradingforbeginners #shorts"),
 '02_iv_crush': dict(
  title="IV Crush Explained: The Earnings Trap $NVDA",
  summary="IV crush is why a call option can lose money after earnings even when the stock goes up. In this example, a $100 call costs $5 the day before earnings. The stock rises to $103, but implied volatility collapses and the call falls to about $4, a loss of around $100 on one contract. To profit at expiration, the stock had to finish above $105. The option prices are rough examples for teaching.",
  tags="#ivcrush #impliedvolatility #earnings #NVDA #options #optionstrading #shorts"),
 '03_expiration': dict(
  title="What Happens When Your Option Expires $AAPL",
  summary="If you hold a $200 Apple call to expiration and Apple closes at $210, your broker will usually exercise it, and you buy 100 shares for $20,000. If Apple closes at $195, the call expires worth zero. That is why many traders sell before the last day and keep the $1,000 of value without needing $20,000. Some brokers close the trade for you on the last afternoon if you can't cover it.",
  tags="#options #optionexpiration #exercise #AAPL #apple #optionstrading #shorts"),
 '04_support_resistance': dict(
  title="Why Stocks Keep Bouncing at the Same Price $QQQ",
  summary="Support is a price floor where buyers keep stepping in, like a stock that bounces at $100 twice. Resistance is a ceiling where sellers keep showing up, like a stock that gets rejected at $120 three times. When a level breaks it often flips, so an old floor can become the new ceiling. Treat each level as a small zone, because price rarely stops at the exact penny.",
  tags="#supportandresistance #technicalanalysis #QQQ #chartreading #stockmarket #tradingforbeginners #shorts"),
 '05_one_percent': dict(
  title="How Much Should You Risk Per Trade? $PLTR",
  summary="The 1% rule says you never lose more than 1% of your account on one trade. With $5,000, that is $50. If your stop-loss is $2 below your entry on Palantir, you buy 25 shares. After 10 losses in a row, a trader risking 1% still has about $4,500, while a trader risking 20% is down to about $540 and needs to grow it more than nine times to get back.",
  tags="#riskmanagement #positionsizing #onepercentrule #PLTR #palantir #tradingforbeginners #shorts"),
}
def text(k):
    p = POSTS[k]; return f"{p['summary']}\n\n{LINKS}\n\n{p['tags']}\n\nNot financial advice."
if __name__ == '__main__':
    for k,p in POSTS.items():
        print(k, len(p['title']), p['title']); assert len(p['title'])<=55
        t=text(k); assert '—' not in t; print(len(t))
