# Stage 3: Storyboards, thumbnails, titles

Every frame comes from the same engine (`engine/`) that will render the final MP4s, and every beat is timed to the word timestamps in `vo/*.words.json`.
Label check (`tools/label_lint.py`): 0 labels repeat the narration. The end-card text is exempt because the brief specifies it word for word.

| # | Storyboard | Thumbnail | Title (chars) |
|---|---|---|---|
| 1 | storyboards/storyboard_tsla.png | thumbnails/thumb_tsla.png | Tesla Gapped 10% Right Past Stop-Losses. $TSLA (46) |
| 2 | storyboards/storyboard_avgo.png | thumbnails/thumb_avgo.png | Why Calls Lose Money After Earnings. $AVGO (42) |
| 3 | storyboards/storyboard_wolf.png | thumbnails/thumb_wolf.png | How Short Sellers Make Money When Stocks Fall. $WOLF (52) |
| 4 | storyboards/storyboard_spy.png | thumbnails/thumb_spy.png | What the Fear Gauge Says Before the Fed. $SPY (45) |
| 5 | storyboards/storyboard_sitm.png | thumbnails/thumb_sitm.png | What a Stock Split Does to Your Money. $SITM (44) |

## Descriptions (draft)
**$TSLA**
A stop-loss sells your stock when it drops to a price you pick, but it can't promise you that exact price. Tesla closed at $410.65 on Friday and opened at $370.61 on Monday after its SpaceX merger talks ended, so a stop at $400 filled about $29 lower.
Sources: Tesla SEC filing, Unusual Whales, Electrek, Yahoo Finance.
More breakdowns like this live in the free Xtrades server: [SERVER LINK]
Not financial advice.

**$AVGO**
Part of every option's price pays for a big move, and that part drains away right after earnings. Broadcom reports on Dec 9 after the close, and its options were priced for about a 7% move.
Sources: Bloomberg data via Investing.com, Yahoo Finance.
More breakdowns like this live in the free Xtrades server: [SERVER LINK]
Not financial advice.

**$WOLF**
Short selling means borrowing shares, selling them, and buying them back later, hopefully cheaper. 54.6% of Wolfspeed's shares are sold short, the most of any US stock above $200M in market cap.
Sources: S&P Global Market Intelligence via The Motley Fool, Interactive Brokers, Wolfspeed 8-K.
More breakdowns like this live in the free Xtrades server: [SERVER LINK]
Not financial advice.

**$SPY**
The VIX tracks how much traders expect the S&P 500 to move over the next 30 days. It closed at 23.26 on Dec 7, up about 26% in three trading days, ahead of the Fed decision on Dec 9.
Sources: Cboe, Yahoo Finance, Investing.com, CME FedWatch via CNBC.
More breakdowns like this live in the free Xtrades server: [SERVER LINK]
Not financial advice.

**$SITM**
A stock split gives you more shares at a lower price, and the total value stays the same. SiTime split 3-for-1 on Dec 7, so $424.31 became $141.44 a share.
Sources: SiTime 8-K, SiTime Q3 2026 release, Yahoo Finance.
More breakdowns like this live in the free Xtrades server: [SERVER LINK]
Not financial advice.
