import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP

# ============================================================
# 1. LOAD DATASET
# ============================================================

folder = Path(__file__).resolve().parent
raw = pd.read_csv(folder / "job-board-applications.csv")


# Function to display section headings
def heading(title):
    print("\n" + "=" * 75)
    print(title.center(75))
    print("=" * 75)


# Function to display subheadings
def subheading(title):
    print("\n" + title)
    print("-" * 75)


# Function to format decimal values
def decimal_value(value):
    return str(
        Decimal(str(value)).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
    )


# Function to display structured tables
def display_table(data):
    print(
        data.to_string(
            index=False,
            justify="right",
            col_space=14
        )
    )


# ============================================================
# 2. DATA CLEANING AND VALIDATION
# ============================================================

heading("JOB BOARD APPLICATION ANALYSIS")
print("July - September 2026".center(75))

subheading("1. DATA CLEANING SUMMARY")

# Remove duplicate applications
df = raw.drop_duplicates().copy()

duplicates = len(raw) - len(df)

# Validate application IDs
assert df["application_id"].is_unique
assert df["application_id"].notna().all()

# Convert date column
df["applied_on"] = pd.to_datetime(
    df["applied_on"], format="%d-%m-%Y"
)

assert df["applied_on"].between(
    "2026-07-01", "2026-09-30"
).all()

# Standardise work mode values
clean_mode = (
    df["work_mode"]
    .str.lower()
    .str.replace("-", "_")
)

mode_corrections = (clean_mode != df["work_mode"]).sum()

df["work_mode"] = clean_mode

# Handle missing recruitment sources
missing_sources = df["source"].isna().sum()

df["source"] = df["source"].fillna("unknown")

# Validate numerical values
assert df["steps_done"].isin(range(5)).all()
assert df["stipend_inr_month"].ge(0).all()
assert df["days_to_first_reply"].dropna().ge(0).all()

# Convert yes/no values into Boolean values
for column in ["shortlisted", "interviewed", "hired"]:

    assert df[column].isin(["yes", "no"]).all()

    df[column] = df[column].eq("yes")

# Validate recruitment stages
assert (df["hired"] <= df["interviewed"]).all()
assert (df["interviewed"] <= df["shortlisted"]).all()

# Display cleaning summary
print(f"{'Original applications':<40} : {len(raw):,}")
print(f"{'Duplicate records removed':<40} : {duplicates}")
print(f"{'Work mode corrections':<40} : {mode_corrections}")
print(f"{'Missing sources identified':<40} : {missing_sources}")
print(f"{'Final applications':<40} : {len(df):,}")
print(f"{'Total shortlisted':<40} : {df['shortlisted'].sum()}")
print(f"{'Total interviewed':<40} : {df['interviewed'].sum()}")
print(f"{'Total hires':<40} : {df['hired'].sum()}")
print(f"{'Applications without reply':<40} : "
      f"{df['days_to_first_reply'].isna().sum()}")


# ============================================================
# 3. QUESTION 1 - RECRUITMENT SOURCE ANALYSIS
# ============================================================

heading("QUESTION 1 - RECRUITMENT SOURCE ANALYSIS")

subheading("A. Overall Hiring Performance by Source")


def calculate_hiring_rate(group_columns):

    result = df.groupby(group_columns).agg(
        Applications=("application_id", "size"),
        Hires=("hired", "sum")
    ).reset_index()

    result["Hires per 100"] = (
        result["Hires"] / result["Applications"]
    ) * 100

    return result.sort_values(
        "Hires per 100", ascending=False
    )


# Calculate overall hiring rates
overall = calculate_hiring_rate("source")

overall.to_csv(folder / "sources.csv", index=False)

# Format results for terminal display
overall_display = overall.copy()

overall_display["Hires per 100"] = (
    overall_display["Hires per 100"].map(decimal_value)
)

overall_display["source"] = (
    overall_display["source"].str.title()
)

overall_display = overall_display.rename(
    columns={"source": "Source"}
)

display_table(overall_display)

# Exclude unknown sources from ranking
known_sources = overall[
    overall["source"] != "unknown"
].copy()

best_source = known_sources.iloc[0]

print("\nKey Finding:")
print(
    f"{best_source['source'].title()} has the highest hiring rate "
    f"of {decimal_value(best_source['Hires per 100'])} "
    "hires per 100 applications."
)


# Role-wise analysis
subheading("B. Best Recruitment Source for Each Role")

roles = calculate_hiring_rate(
    ["role_category", "source"]
)

roles = roles.sort_values(
    ["role_category", "Hires per 100"],
    ascending=[True, False]
)

roles.to_csv(folder / "roles.csv", index=False)

best_roles = (
    roles[roles["source"] != "unknown"]
    .groupby("role_category")
    .head(1)
    .copy()
)

role_display = best_roles.copy()

role_display["Hires per 100"] = (
    role_display["Hires per 100"].map(decimal_value)
)

role_display["source"] = (
    role_display["source"].str.title()
)

role_display = role_display.rename(
    columns={
        "role_category": "Role",
        "source": "Best Source"
    }
)

display_table(role_display)


# Complete role-wise comparison
subheading("C. Role-wise Hiring Rate Comparison")

comparison = roles[
    roles["source"] != "unknown"
].pivot(
    index="role_category",
    columns="source",
    values="Hires per 100"
)

comparison = comparison[
    ["referral", "email", "search", "college", "social"]
]

comparison.columns = comparison.columns.str.title()
comparison.index.name = "Role"

comparison = comparison.apply(
    lambda column: column.map(decimal_value)
)

print(comparison.to_string(col_space=11))

winning_count = (
    best_roles["source"] == best_source["source"]
).sum()

print("\nConclusion:")
print(
    f"{best_source['source'].title()} leads in "
    f"{winning_count} out of {len(best_roles)} role categories."
)

print("The best recruitment source varies across roles.")
print("Small sample sizes may affect individual category rankings.")


# ============================================================
# 4. QUESTION 2 - APPLICATION COMPLETION ANALYSIS
# ============================================================

heading("QUESTION 2 - APPLICATION COMPLETION ANALYSIS")

subheading("Shortlisting Rate by Application Completion")

# Categorise applications based on completed steps
df["Completion"] = df["steps_done"].eq(4).map({
    True: "Completed",
    False: "Incomplete"
})

steps = df.groupby("Completion").agg(
    Applications=("application_id", "size"),
    Shortlisted=("shortlisted", "sum")
).reset_index()

# Calculate shortlisting rates
steps["Rate"] = (
    steps["Shortlisted"] / steps["Applications"]
) * 100

steps.to_csv(folder / "steps.csv", index=False)

steps_display = steps.copy()

steps_display["Rate"] = (
    steps_display["Rate"].map(decimal_value) + "%"
)

display_table(steps_display)

# Calculate percentage point difference
completed_rate = steps.loc[
    steps["Completion"] == "Completed", "Rate"
].iloc[0]

incomplete_rate = steps.loc[
    steps["Completion"] == "Incomplete", "Rate"
].iloc[0]

shortlist_gap = completed_rate - incomplete_rate

relative_rate = completed_rate / incomplete_rate

subheading("Key Findings")

print(f"{'Completed application rate':<40} : {completed_rate:.2f}%")
print(f"{'Incomplete application rate':<40} : {incomplete_rate:.2f}%")
print(f"{'Difference':<40} : {shortlist_gap:.2f} percentage points")
print(f"{'Relative shortlisting rate':<40} : {relative_rate:.2f} times")

print("\nConclusion:")
print(
    f"Completed applications were {relative_rate:.2f} times "
    "as likely to be shortlisted."
)

print("This relationship does not establish causation.")


# ============================================================
# 5. QUESTION 3 - EMPLOYER RESPONSE ANALYSIS
# ============================================================

heading("QUESTION 3 - PAID VS UNPAID ROLE ANALYSIS")

# Classify paid and unpaid roles
df["Role_Type"] = df["stipend_inr_month"].gt(0).map({
    True: "Paid",
    False: "Unpaid"
})

# Calculate response statistics
response = df.groupby("Role_Type").agg(
    Applications=("application_id", "size"),
    Replies=("days_to_first_reply", "count"),
    Median_Days=("days_to_first_reply", "median"),
    Average_Days=("days_to_first_reply", "mean")
).reset_index()

# Calculate pending applications
response["Pending"] = (
    response["Applications"] - response["Replies"]
)

response["Pending_Percent"] = (
    response["Pending"] / response["Applications"]
) * 100

response.to_csv(folder / "replies.csv", index=False)

subheading("A. Employer Response Time")

time_display = response[
    ["Role_Type", "Applications", "Replies",
     "Median_Days", "Average_Days"]
].copy()

time_display["Median_Days"] = (
    time_display["Median_Days"].astype(int)
)

time_display["Average_Days"] = (
    time_display["Average_Days"].map(decimal_value)
)

time_display.columns = [
    "Role Type", "Applications", "Replies",
    "Median Days", "Average Days"
]

display_table(time_display)


subheading("B. Applications Without a Reply")

pending_display = response[
    ["Role_Type", "Applications", "Pending", "Pending_Percent"]
].copy()

pending_display["Pending_Percent"] = (
    pending_display["Pending_Percent"].map(decimal_value) + "%"
)

pending_display.columns = [
    "Role Type", "Applications", "No Reply", "No Reply %"
]

display_table(pending_display)

# Calculate response time differences
paid = response[response["Role_Type"] == "Paid"].iloc[0]

unpaid = response[response["Role_Type"] == "Unpaid"].iloc[0]

median_gap = unpaid["Median_Days"] - paid["Median_Days"]

average_gap = unpaid["Average_Days"] - paid["Average_Days"]

pending_gap = unpaid["Pending_Percent"] - paid["Pending_Percent"]


subheading("C. Key Differences")

print(f"{'Median response time difference':<40} : {median_gap:.0f} days")
print(f"{'Average response time difference':<40} : {average_gap:.2f} days")
print(f"{'No reply rate difference':<40} : {pending_gap:.2f} percentage points")

print("\nConclusion:")
print("Paid roles respond faster and have a lower pending reply rate.")
print("The observed difference is large enough to justify a pilot.")

print("\nRecommendation:")
print("Test automated reminders for unpaid role employers after three days.")
print("Compare seven-day reply rates against a control group.")

print("\nData Limitation:")
print("A missing reply means no response has been recorded yet.")
print("Permanent non-response cannot be confirmed from this dataset.")


# ============================================================
# 6. DATA VISUALISATION - QUESTION 1
# ============================================================

heading("DATA VISUALISATION")

chart_data = known_sources.copy()

fig, ax = plt.subplots(figsize=(11, 6))

colors = ["#00897B"] + ["#4475A1"] * (len(chart_data) - 1)

bars = ax.barh(
    chart_data["source"].str.title(),
    chart_data["Hires per 100"],
    color=colors,
    height=0.58
)

ax.invert_yaxis()

# Add hiring rates and actual counts
for bar, (_, row) in zip(bars, chart_data.iterrows()):

    rate = decimal_value(row["Hires per 100"])

    label = (
        f"{rate} "
        f"({int(row['Hires'])}/{int(row['Applications'])})"
    )

    ax.text(
        bar.get_width() + 0.15,
        bar.get_y() + bar.get_height() / 2,
        label,
        va="center",
        fontsize=11
    )

ax.set_title(
    "Hires per 100 Applications by Recruitment Source",
    fontsize=16,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Hires per 100 Applications", fontsize=11)

ax.set_xlim(
    0,
    chart_data["Hires per 100"].max() * 1.45
)

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.spines["left"].set_visible(False)

ax.grid(axis="x", linestyle="--", alpha=0.3)
ax.set_axisbelow(True)

fig.text(
    0.5, 0.02,
    "July - September 2026 | Labels show hires/applications "
    "| Unknown sources excluded",
    ha="center",
    fontsize=10,
    color="gray"
)

plt.tight_layout(rect=[0, 0.06, 1, 1])

plt.savefig(
    folder / "chart.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("Chart generated successfully: chart.png")


# ============================================================
# 7. GENERATED OUTPUT FILES
# ============================================================

heading("ANALYSIS COMPLETED SUCCESSFULLY")

print("Generated files:\n")

print("1. sources.csv  - Overall hiring performance")
print("2. roles.csv    - Role-wise hiring performance")
print("3. steps.csv    - Shortlisting analysis")
print("4. replies.csv  - Response time analysis")
print("5. chart.png    - Recruitment source chart")

print("\n" + "=" * 75)