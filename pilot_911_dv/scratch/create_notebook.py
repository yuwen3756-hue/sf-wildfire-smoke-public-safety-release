import json
from pathlib import Path

notebook_path = Path(r"c:\Users\zhuyw\OneDrive - Carleton University\RA_Topic\pilot_911_dv\release_packages\sf_wildfire_smoke_public_safety_aqi\notebooks\reproduce_smoke_aqi_panel.ipynb")

notebook_data = {
 "cells": [
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "# SF Wildfire Smoke & Public Safety: Reproduce Panel Regression Analysis\n",
    "\n",
    "This notebook demonstrates how to load the processed supervisor district-day panel, inspect the observations, load estimated regression coefficients, and display the key dot-and-whisker plots."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "from pathlib import Path\n",
    "import pandas as pd\n",
    "import matplotlib.pyplot as plt\n",
    "import matplotlib.image as mpimg\n",
    "\n",
    "# Set up paths relative to notebook location\n",
    "NOTEBOOK_DIR = Path(\".\").resolve()\n",
    "RELEASE_ROOT = NOTEBOOK_DIR.parent\n",
    "PANEL_PATH = RELEASE_ROOT / \"data\" / \"processed\" / \"district_day_exposure_panel.csv\"\n",
    "COEFS_PATH = RELEASE_ROOT / \"outputs\" / \"regression_coefficients_primary.csv\"\n",
    "ROBUST_COEFS_PATH = RELEASE_ROOT / \"outputs\" / \"smoke_aqi_robustness_coefficients.csv\"\n",
    "PLOTS_DIR = RELEASE_ROOT / \"plots\""
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 1. Load Panel Dataset"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "if PANEL_PATH.exists():\n",
    "    df = pd.read_csv(PANEL_PATH)\n",
    "    print(f\"Successfully loaded panel dataset.\")\n",
    "    print(f\"Total Rows (District-Days): {len(df)}\")\n",
    "    print(f\"Number of events: {df['event_label'].nunique()}\")\n",
    "    print(f\"Supervisor Districts: {df['district_id'].unique()}\")\n",
    "    print(f\"Date Range: {df['date'].min()} to {df['date'].max()}\")\n",
    "    \n",
    "    # Display count of days in each AQI bin\n",
    "    print(\"\\nAQI bin distribution (district-days):\")\n",
    "    print(df[\"aqi_bin\"].value_counts())\n",
    "else:\n",
    "    print(f\"Error: panel data file not found at {PANEL_PATH}\")"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 2. Load Regression Coefficients\n",
    "\n",
    "Below we display the primary three-bin model coefficients for key outcomes (Total CAD Calls, Delay Delays, and On-View Rates)."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "if COEFS_PATH.exists():\n",
    "    coef_df = pd.read_csv(COEFS_PATH)\n",
    "    # Filter to show coefficient estimates for Total Calls, Median Rec'd-to-Dispatch, and On-View Flag Rate\n",
    "    key_outcomes = [\"total_calls\", \"recd_to_disp_median\", \"onview_rate\"]\n",
    "    sub_df = coef_df[coef_df[\"outcome\"].isin(key_outcomes)].copy()\n",
    "    \n",
    "    # Select columns of interest for display\n",
    "    display_cols = [\"outcome_label\", \"variable_label\", \"coefficient\", \"std_error\", \"p_value\", \"significant_05\"]\n",
    "    display(sub_df[display_cols].reset_index(drop=True))\n",
    "else:\n",
    "    print(f\"Error: coefficient file not found at {COEFS_PATH}\")"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 3. Display Regression Plots"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "primary_plot = PLOTS_DIR / \"smoke_aqi_regression_primary.png\"\n",
    "if primary_plot.exists():\n",
    "    img = mpimg.imread(primary_plot)\n",
    "    plt.figure(figsize=(12, 10))\n",
    "    plt.imshow(img)\n",
    "    plt.axis(\"off\")\n",
    "    plt.show()\n",
    "else:\n",
    "    print(f\"Plot image not found at {primary_plot}\")"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 4. Run Regressions Programmatically\n",
    "\n",
    "To re-run the panel regressions and regenerate all coefficient CSV files and dot-and-whisker plots, execute the following script from the release package root directory:\n",
    "\n",
    "```bash\n",
    "python src/run_smoke_aqi_panel_regression.py\n",
    "```"
   ]
  }
 ],
 "metadata": {
  "language_info": {
   "name": "python"
  }
 },
 "nbformat": 4,
 "nbformat_minor": 2
}

notebook_path.parent.mkdir(parents=True, exist_ok=True)
notebook_path.write_text(json.dumps(notebook_data, indent=1), encoding="utf-8")
print("Successfully generated reproduce_smoke_aqi_panel.ipynb")
