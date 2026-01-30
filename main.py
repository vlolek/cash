from __future__ import annotations

import math
import tkinter as tk

import ttkbootstrap as ttk
from ttkbootstrap.constants import BOTH, LEFT, RIGHT, X, Y
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


class BudgetPlannerApp:
	def __init__(self, root: ttk.Window) -> None:
		self.root = root
		self.root.title("Планировщик бюджета по неделям")
		self.root.geometry("1100x680")
		self.root.minsize(980, 600)

		self.style = ttk.Style("flatly")

		self._build_ui()
		self.calculate()

	def _build_ui(self) -> None:
		container = ttk.Frame(self.root, padding=15)
		container.pack(fill=BOTH, expand=True)

		left = ttk.Frame(container)
		left.pack(side=LEFT, fill=Y, padx=(0, 12))

		right = ttk.Frame(container)
		right.pack(side=RIGHT, fill=BOTH, expand=True)

		title = ttk.Label(
			left,
			text="Финансовый план",
			font=("Segoe UI", 18, "bold"),
			bootstyle="primary",
		)
		title.pack(anchor="w", pady=(0, 10))

		form = ttk.Labelframe(left, text="Входные данные", padding=10)
		form.pack(fill=X)

		self.weekly_income_var = tk.DoubleVar(value=10000)
		self.total_debt_var = tk.DoubleVar(value=120000)

		self._add_row(form, "Доход в неделю", self.weekly_income_var)
		self._add_row(form, "Сумма долга", self.total_debt_var)

		ttk.Button(
			left,
			text="Рассчитать план",
			bootstyle="success",
			command=self.calculate,
		).pack(fill=X, pady=(12, 8))

		summary = ttk.Labelframe(left, text="Итоги", padding=10)
		summary.pack(fill=X)

		self.summary_text = tk.StringVar(value="")
		self.summary_label = ttk.Label(
			summary,
			textvariable=self.summary_text,
			justify="left",
			font=("Segoe UI", 10),
		)
		self.summary_label.pack(fill=X)

		self.status_text = tk.StringVar(value="")
		self.status_label = ttk.Label(
			left,
			textvariable=self.status_text,
			bootstyle="info",
			wraplength=320,
			justify="left",
		)
		self.status_label.pack(fill=X, pady=(8, 0))

		chart_frame = ttk.Labelframe(right, text="График по неделям", padding=10)
		chart_frame.pack(fill=BOTH, expand=True)

		self.figure = Figure(figsize=(7, 4), dpi=100)
		self.ax = self.figure.add_subplot(111)
		self.canvas = FigureCanvasTkAgg(self.figure, master=chart_frame)
		self.canvas.get_tk_widget().pack(fill=BOTH, expand=True)

	def _add_row(self, parent: ttk.Frame, label: str, var: tk.DoubleVar) -> None:
		row = ttk.Frame(parent)
		row.pack(fill=X, pady=6)
		ttk.Label(row, text=label).pack(side=LEFT)
		ttk.Entry(
			row,
			textvariable=var,
			width=14,
			bootstyle="secondary",
		).pack(side=RIGHT)

	@staticmethod
	def _money(value: float) -> str:
		return f"€ {value:,.2f}".replace(",", " ")

	def calculate(self) -> None:
		try:
			weekly_income = float(self.weekly_income_var.get())
			total_debt = float(self.total_debt_var.get())
		except (TypeError, ValueError):
			self.status_text.set("Проверьте, что все поля заполнены числами.")
			return

		weekly_income = max(0.0, weekly_income)
		total_debt = max(0.0, total_debt)

		status_messages: list[str] = []

		debt_ratio = 0.40
		savings_ratio = 0.20
		spending_ratio = 0.40

		if total_debt <= 0:
			debt_ratio = 0.0
			savings_ratio = 0.40
			status_messages.append("Долг отсутствует: доля долга добавлена к сбережениям.")
		else:
			status_messages.append("План рассчитан по схеме 40/20/40 (траты/сбережения/долг).")

		debt_weekly = weekly_income * debt_ratio
		savings_weekly = weekly_income * savings_ratio
		spending_weekly = weekly_income * spending_ratio
		leftover_weekly = weekly_income - (debt_weekly + savings_weekly + spending_weekly)

		if weekly_income <= 0:
			status_messages.append("Доход равен 0: распределение не выполнено.")

		payoff_message = ""
		if total_debt > 0:
			if debt_weekly <= 0:
				payoff_message = "Срок погашения долга: платеж равен 0."
			else:
				weeks_to_payoff = math.ceil(total_debt / debt_weekly)
				months_to_payoff = math.ceil(weeks_to_payoff / 4)
				payoff_message = (
					f"Срок погашения долга: {weeks_to_payoff} нед. (≈ {months_to_payoff} мес.)"
				)
		else:
			payoff_message = "Срок погашения долга: долг отсутствует."

		summary = (
			f"Доход в неделю: {self._money(weekly_income)}\n"
			f"План на неделю (числами):\n"
			f"  Долг: {self._money(debt_weekly)}\n"
			f"  Сбережения: {self._money(savings_weekly)}\n"
			f"  Траты: {self._money(spending_weekly)}\n"
			f"  Остаток: {self._money(leftover_weekly)}\n"
			f"{payoff_message}"
		)
		self.summary_text.set(summary)
		self.status_text.set(" ".join(status_messages))

		self._update_chart(
			1,
			debt_weekly,
			spending_weekly,
			savings_weekly,
			leftover_weekly,
		)

	def _update_chart(
		self,
		weeks: int,
		debt_weekly: float,
		allowance_weekly: float,
		savings_weekly: float,
		leftover_weekly: float,
	) -> None:
		self.ax.clear()
		labels = ["Долг", "Траты", "Сбережения", "Остаток"]
		values = [debt_weekly, allowance_weekly, savings_weekly, leftover_weekly]
		colors = ["#e76f51", "#2a9d8f", "#264653", "#f4a261"]

		data = [(label, value, color) for label, value, color in zip(labels, values, colors) if value > 0]
		if not data:
			self.ax.text(0.5, 0.5, "Нет данных", ha="center", va="center")
			self.ax.set_title("Распределение бюджета за неделю")
			self.ax.axis("off")
			self.figure.tight_layout()
			self.canvas.draw()
			return

		data_labels, data_values, data_colors = zip(*data)
		self.ax.pie(
			data_values,
			labels=data_labels,
			autopct="%1.0f%%",
			startangle=90,
			colors=data_colors,
			wedgeprops={"width": 0.45, "edgecolor": "white"},
		)
		self.ax.set_title("Распределение бюджета за неделю")
		self.ax.axis("equal")
		self.figure.tight_layout()
		self.canvas.draw()


def main() -> None:
	app = ttk.Window(themename="flatly")
	BudgetPlannerApp(app)
	app.mainloop()


if __name__ == "__main__":
	main()