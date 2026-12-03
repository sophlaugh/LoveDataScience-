"""A first numerical model: estimates for a workshop materials list."""
from pathlib import Path
import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg


def calculate():
    # Rows are jobs; columns are quantities of boards and boxes of screws.
    quantities = np.array([[2, 3], [4, 1], [1, 2]])
    prices = np.array([5, 2])
    estimates = quantities @ prices
    return quantities, prices, estimates


def main():
    quantities, prices, estimates = calculate()
    print("Quantity array shape:", quantities.shape)
    print("Prices:", prices.tolist())
    print("Estimated costs:", estimates.tolist())
    print("Mean estimate:", round(float(estimates.mean()), 2))
    fig = Figure(figsize=(6, 4), layout="constrained")
    FigureCanvasAgg(fig)
    ax = fig.subplots()
    ax.bar(["Job A", "Job B", "Job C"], estimates, color="#38749b")
    ax.set_ylabel("Estimated cost (dollars)")
    ax.set_title("Workshop material estimates")
    output = Path(__file__).resolve().parent / "output"
    output.mkdir(exist_ok=True)
    fig.savefig(output / "estimates.png", dpi=150)
    print("Saved:", output / "estimates.png")


if __name__ == "__main__":
    main()
