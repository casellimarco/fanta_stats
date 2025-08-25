import pandas as pd
import numpy as np

import os

ROLES_PER_POSITION = {
    "Portiere": ["Por"],
    "Difesore": ["Ds", "Dc", "Dd", "B"],
    "Centrocampista": ["C", "M", "E"],
	"Traquartista": ["W", "T"],
    "Attaccante": ["A", "Pc"]
}

ALL_ROLES = [role for roles in ROLES_PER_POSITION.values() for role in roles]

MIN_PRESENCE = 10

BINS = np.arange(0, 11, 0.1)

def load_excel_data(filename="Statistiche_Fantacalcio_Stagione_2024_25.xlsx"):
	data_folder = os.path.join(os.path.dirname(__file__), 'data')
	file_path = os.path.join(data_folder, filename)
	# Skip the first row (header=1 means use the second row for column names)
	df = pd.read_excel(file_path, header=1)
	# Split 'Rm' column by ';' and one-hot encode
	if 'Rm' in df.columns:
		df['Rm'] = df['Rm'].astype(str).str.split(';')
		rm_dummies = df['Rm'].explode().str.strip().str.get_dummies().groupby(level=0).sum().astype(bool)
		df = pd.concat([df.drop(columns=['Rm']), rm_dummies], axis=1)
	return df


def get_distribution(df, positions: list, union: bool = True, min_presence: int = MIN_PRESENCE):
	# Extract the distribution of values in the DataFrame
	
	df2 = df[df.Pv >= min_presence].copy()
	# Apply logical OR (union) or AND (intersection) to the boolean columns in 'positions'
	if union:
		mask = df2[positions].any(axis=1)
	else:
		mask = df2[positions].all(axis=1)
	filtered_df = df2[mask]
	# Example: return the filtered DataFrame or a distribution summary
	return filtered_df


import plotly.graph_objects as go
import plotly.express as px

def plot_fm_histogram(df, title="Histogram of Fm"):
	"""
	Return a plotly Histogram trace for the 'Fm' column, to be appended to a go.Figure.
	"""
	trace = go.Histogram(
		x=df['Fm'],
		xbins=dict(start=BINS[0], end=BINS[-1], size=BINS[1]-BINS[0]),
		histnorm='probability density',
		name=title,
		opacity=0.5
	)
	return trace
	


# Example usage:
if __name__ == "__main__":
	df = load_excel_data()
	traces = []
	# for key, positions in ROLES_PER_POSITION.items():
	# 	filtered_df = get_distribution(df, positions)
	# 	trace = plot_fm_histogram(filtered_df, title=key)
	# 	traces.append(trace)
	for position in ALL_ROLES:
		filtered_df = get_distribution(df, [position])
		trace = plot_fm_histogram(filtered_df, title=position)
		traces.append(trace)
	fig = go.Figure(data=traces)
	fig.update_layout(barmode='overlay', xaxis=dict(range=[4, 9]))
	fig.show()

