# 📊 Car Market Analytics

An interactive exploratory data analysis (EDA) dashboard built with **Python, NumPy, Pandas, and Streamlit** to analyze Indian mass-market, premium, luxury, flagship, and exotic cars.

**Live App:** [Add your Streamlit Community Cloud URL here]

---

## ✨ Features

* **Sidebar Filters:** Filter the dataset dynamically by brand/model search, price range slider (₹ Lakhs), price tier, fuel type, and body type.
* **Statistical Overview:** Automatically computes and displays live **Mean**, **Median**, **Standard Deviation**, and **IQR (25th–75th percentile)** metrics using NumPy.
* **Automated Key Conclusions & Outlier Detection:** Detects market skewness, price extremes (`idxmax` / `idxmin`), highest-priced brand averages, dominant fuel types, and statistical price outliers using the `Q3 + 1.5 × IQR` rule.
* **Interactive Chart Explorer:** Group by `brand`, `body_type`, `fuel_type`, or `tier`, choose any numeric metric, and aggregate using `mean`, `median`, `max`, `min`, or `count`.
* **Side-by-Side Car Comparator:** Pick 2 or 3 cars from the filtered dataset to compare specs in a transposed table view.
* **Tabbed Layout & CSV Export:** Organized into four tabs (**Overview**, **Chart Explorer**, **Compare Cars**, **Raw Data**) with one-click CSV download for filtered results.

---

## 🛠️ Tech Stack

* **Python 3**
* **Streamlit** – Web UI, sidebar widgets, tabs, and live deployment
* **Pandas** – JSON normalization, filtering (`isin`, `str.contains`), `groupby` aggregations, and CSV export
* **NumPy** – Price tiering (`np.select`) and statistical calculations (`mean`, `median`, `std`, `percentile`)

---

## 📁 Project Structure

```text
car-analytics/
├── app.py              # Main Streamlit dashboard application
├── cars.json           # Custom car specifications dataset
├── requirements.txt    # Python dependencies
├── .gitignore
└── README.md