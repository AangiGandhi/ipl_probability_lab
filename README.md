# 🏏 IPL Cricket Match Probability Lab

### Does winning the toss really matter?

**A probability-based, interactive analysis of Indian Premier League (IPL) match results.**

**Created by:** Akshat Merchant and Aangi Gandhi (Group Work)

## 📌 About the project

Winning the toss gives a cricket captain a choice: bat first or field first. But does winning the toss actually translate into winning the match? And do the patterns change depending on the team or venue?

**IPL Probability Lab** explores these questions using historical IPL match data from **2008–2026**. We calculate empirical and conditional probabilities with Python and present the findings in an interactive **Streamlit** dashboard.

> **Important:** This is an exploratory probability analysis, not a machine-learning prediction model. Historical win rates describe the supplied data; they do not guarantee future outcomes or establish causation.

## 🎯 Questions explored

- How often does the toss-winning team also win the match?
- How often does the team batting first or bowling first win?
- How does the toss winner's match-winning probability change after choosing to **bat** or **field**?
- How do these patterns differ across **venues**?
- How do they differ across **teams** and **team–venue combinations**?

## 📊 Key findings

From the analyzed match data (excluding tied outcomes from probability denominators):

| Measure | Observed rate |
|---|---:|
| Toss winner also won the match | **51.6%** |
| Batting-first team won | **45.3%** |
| Bowling-first team won | **54.7%** |

These are overall descriptive results. Team-specific and venue-specific results are available interactively in the dashboard. Rates depend on the included dataset and the selected filters.

## 🧮 Probability methodology

We use **empirical probability**: the number of favorable outcomes divided by the number of eligible matches.

### 1. Toss winner → match winner

```text
P(Match win | Won toss)
  = Matches won by toss winners / Eligible matches
```

### 2. Toss winner chooses to bat or field

```text
P(Match win | Won toss, Chose bat)
  = Wins by toss winners who chose bat / Matches where toss winners chose bat

P(Match win | Won toss, Chose field)
  = Wins by toss winners who chose field / Matches where toss winners chose field
```

### 3. Batting-first and bowling-first outcomes

```text
P(Batting-first team wins)
  = Matches won by batting-first teams / Eligible matches

P(Bowling-first team wins)
  = Matches won by bowling-first teams / Eligible matches
```

### 4. Team and venue filters

For a selected team, each probability uses **only the matches satisfying that team's condition**. For example:

```text
P(Mumbai Indians win | Mumbai Indians won toss)
  = MI wins in matches where MI won toss / Matches where MI won toss
```

Adding a venue filter restricts both numerator and denominator to matches played at that venue. Where there are no eligible matches, the probability is shown as **N/A**, not 0%.

## 🖥️ Dashboard features

| Page | What you can explore |
|---|---|
| 🏠 Overview | Overall match totals and toss/batting/bowling probabilities |
| 🪙 Toss Analysis | Toss outcomes filtered by venue, decision and team |
| 🏆 Team Intelligence | Team-wise probabilities and team + venue comparisons |
| 🏟️ Venue Intelligence | Stadium-specific rates, rankings and match counts |
| ⚖️ Strategy Comparison | Side-by-side historical venue comparisons |
| 📚 Probability Theory | Formulas and worked examples using selected match records |

The dashboard uses interactive charts, filters, probability gauges, and sample counts to make the analysis easier to interpret.

## 🗂️ Data preparation

**Coverage:** IPL seasons **2008–2026** (as represented in the project dataset).

**Source:** [IPL match information CSV files](https://share.google/c8fQg0xtA7fhfC9dI)

Workflow:

1. Extracted individual match-information CSV files from the source.
2. Consolidated match records into one CSV using **Python** and **pandas**.
3. Performed exploratory data analysis (EDA), cleaning, and column standardization.
4. Created the match-level input used for probability calculations.
5. Produced venue-level summaries and an interactive dashboard.

### Key input columns

- `venue`
- `toss_winner`
- `toss_decision`
- `match_winner`
- `First batting`
- `First bowling`

**Handling of tied matches:** Tied outcomes are excluded from probability denominators. Total match counts may still include them, so the dashboard distinguishes total from eligible matches.

## 🛠️ Tech stack

- **Python** for calculations and application logic
- **pandas / NumPy** for data processing
- **Streamlit** for the interactive web application
- **Plotly** for interactive visualizations
- **HTML/CSS** for visual styling

## 🚀 Run locally

### 1. Clone the repository

```bash
git clone https://github.com/AangiGandhi/ipl_probability_lab.git
cd ipl_probability_lab
```

### 2. Create and activate a virtual environment (recommended)

**Windows PowerShell:**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If activation is blocked by your PowerShell execution policy, you can skip activation and use `.\.venv\Scripts\python.exe` instead of `python` in the following commands.

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Provide the input data

Place `toss_winner_prob_input.csv` **in the same folder as `app.py`**. The dashboard reads this file locally. If your repository does not include the data, prepare it using the source and column structure described above.

### 5. Launch the dashboard

```bash
python -m streamlit run app.py
```

Open **http://localhost:8501** if the browser does not open automatically.

> If your application file or input filename differs from those shown above, update the commands/paths accordingly.

## 🧪 Testing and limitations

No train/test split was used because the project currently applies **descriptive and conditional probability**, not a trained machine-learning model.

Considerations:

- Small team–venue samples can produce unstable percentages; always check the match count.
- The data reflects historical conditions, opponents, and squad changes.
- Toss outcomes, venue, and batting decisions can be associated with results without being their direct cause.
- Team names and venue naming conventions should be checked for consistency when extending the dataset.

## 🔮 Future scope

- Explore **ball-by-ball win probability estimation**.
- Apply **maximum likelihood estimation (MLE)** and **logistic regression** to build and evaluate predictive models.
- Introduce appropriate time-based training and test splits for future predictive work.
- Evaluate calibration and predictive performance before presenting forecasts.

## 🔗 Links
- **Data source:** [IPL match information](https://share.google/c8fQg0xtA7fhfC9dI)

---

**Akshat Merchant & Aangi Gandhi** · IPL Probability Lab 🏏
