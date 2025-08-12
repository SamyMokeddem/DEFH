import pandas as pd
import numpy as np

data = pd.read_csv('day_ahead_prices.csv', header=None)
debug_data = np.zeros((len(data), 1))
debug_df = pd.DataFrame(debug_data)
debug_df.to_csv('debug_prices.csv', index=False, header=False)