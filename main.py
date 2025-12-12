import pandas as pd
import matplotlib.pyplot as plt

file_path = 'ethereum.csv'

try:
    df = pd.read_csv(file_path)
    if 'timeOpen' not in df.columns:
        df=pd.read_csv(file_path, sep=';', decimal=',')
except:
    df=pd.read_excel('ethereum.xlsx')

df['date'] = pd.to_datetime(df['timeOpen'], unit='ms')

df = df.sort_values('date').reset_index(drop=True)

short_window = 20
long_window = 50

df['SMA_Short'] = df['priceClose'].rolling(window=short_window).mean()
df['SMA_Long'] = df['priceClose'].rolling(window=long_window).mean()

initial_capital = 1000.0
capital = initial_capital
position = 0
commission = 0.001

equity_curve = []
trades_log=[]

for i in range(long_window, len(df)):
    current_row = df.iloc[i]
    prev_row = df.iloc[i - 1]

    price = current_row['priceClose']
    date = current_row['date']


    if prev_row['SMA_Short'] <= prev_row['SMA_Long'] and current_row['SMA_Short'] > current_row['SMA_Long']:
        if position == 0:

            amount_to_buy = capital/price

            cost = amount_to_buy * price
            fee = cost*commission
            capital -= (cost + fee)
            position = amount_to_buy

            trades_log.append({'date': date, 'type': 'BUY', 'price': price, 'fee': fee})

    elif prev_row['SMA_Short'] >= prev_row['SMA_Long'] and current_row['SMA_Short'] < current_row['SMA_Long']:
        if position > 0:

            revenue = position * price
            fee = revenue * commission
            capital += (revenue - fee)
            position = 0

            trades_log.append({'date':date, 'type':'SELL', 'price': price, 'fee':fee})

    current_equity = capital + (position * price)
    equity_curve.append(current_equity)

final_equity = equity_curve[-1]
pnl = final_equity - initial_capital
pnl_percent = (pnl/initial_capital) * 100

equity_series = pd.Series(equity_curve)
rolling_max=equity_series.cummax()
drawdown = (equity_series - rolling_max) / rolling_max
max_drawdown = drawdown.min() * 100

number_of_trades = len(trades_log)

print(f'Summary of the Strategy SMA ({short_window}/{long_window})')
print(f'Initial deposit: ${initial_capital}')
print(f'Final deposit: ${final_equity:.2f}')
print(f'Clear PnL: {pnl:.2f} ({pnl_percent:.2f}%)')
print(f'Number of trades: {number_of_trades}')
print(f'Max drawdown: {max_drawdown:.2f}%')

plt.figure(figsize=(12,6))
plt.plot(equity_series, label='Equity Curve')
plt.title('Change in capital over time')
plt.xlabel('Time(period)')
plt.ylabel('USDT')
plt.legend()
plt.show()