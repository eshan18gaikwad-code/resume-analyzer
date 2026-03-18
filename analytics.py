import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

DARK_LAYOUT = dict(
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(size=13),
    xaxis=dict(
        gridcolor="rgba(128,128,128,0.2)",
    ),
    yaxis=dict(
        gridcolor="rgba(128,128,128,0.2)",
    ),
)

def plot_score_distribution(df):
    fig = px.histogram(
        df,
        x="Match Score (%)",
        nbins=10,
        title="Candidate Score Distribution",
        color_discrete_sequence=["#6C63FF"]
    )
    fig.update_layout(**DARK_LAYOUT)
    fig.update_layout(
        xaxis_title="Match Score (%)",
        yaxis_title="Number of Candidates",
        showlegend=False
    )
    return fig

def plot_top_candidates(df, top_n=10):
    top_df = df.head(top_n).copy()
    fig = px.bar(
        top_df,
        x="Match Score (%)",
        y="Candidate",
        orientation="h",
        title=f"Top {top_n} Candidates",
        color="Match Score (%)",
        color_continuous_scale="Viridis",
        text="Match Score (%)"
    )
    fig.update_traces(
        texttemplate="%{text:.1f}%",
        textposition="outside",
        textfont=dict(color="#FFFFFF")
    )
    fig.update_layout(**DARK_LAYOUT)
    fig.update_layout(
        xaxis_title="Match Score (%)",
        yaxis_title="Candidate",
        coloraxis_colorbar=dict(
            tickfont=dict(color="#FFFFFF"),
            title=dict(font=dict(color="#FFFFFF"))
        )
    )
    return fig

def plot_skills_gap(df):
    all_missing = []
    for skills in df["Missing Skills"]:
        if skills != "None" and skills != "Error reading file":
            all_missing.extend(skills.split(", "))

    if not all_missing:
        return None

    skills_count = pd.Series(all_missing).value_counts().head(10)
    fig = px.bar(
        x=skills_count.values,
        y=skills_count.index,
        orientation="h",
        title="Top Missing Skills Across All Candidates",
        color_discrete_sequence=["#FF6B6B"],
        text=skills_count.values
    )
    fig.update_traces(
        texttemplate="%{text}",
        textposition="outside",
        textfont=dict(color="#FFFFFF")
    )
    fig.update_layout(**DARK_LAYOUT)
    fig.update_layout(
        xaxis_title="Number of Candidates Missing This Skill",
        yaxis_title="Skill"
    )
    return fig

def plot_score_gauge(score):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        title={"text": "Match Score", "font": {"color": "#FFFFFF"}},
        number={"font": {"color": "#FFFFFF"}},
        gauge={
            "axis": {
                "range": [0, 100],
                "tickcolor": "#FFFFFF",
                "tickfont": {"color": "#FFFFFF"}
            },
            "bar": {"color": "#6C63FF"},
            "bgcolor": "rgba(0,0,0,0)",
            "steps": [
                {"range": [0, 40], "color": "rgba(255,99,99,0.3)"},
                {"range": [40, 70], "color": "rgba(255,200,0,0.3)"},
                {"range": [70, 100], "color": "rgba(0,200,100,0.3)"}
            ]
        }
    ))
    fig.update_layout(
        height=300,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#FFFFFF")
    )
    return fig