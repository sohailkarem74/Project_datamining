"""Explore US apartment rental clusters without changing the source files."""

import html

import pandas as pd
import plotly.express as px
import streamlit as st


st.set_page_config(page_title="US Apartment Rental Clusters", layout="wide")
px.defaults.template = "plotly_dark"

CLUSTER_NAMES = {
    0: "Amenity-rich complexes",
    1: "Compact, highest price per sq ft",
    2: "Standard mid-size, few amenities",
    3: "Large family apartments",
}

CLUSTER_DESCRIPTIONS = {
    0: "Listings in complexes that offer many amenities.",
    1: "Compact listings with the highest rent per square foot.",
    2: "Mid-size listings with relatively few amenities.",
    3: "Larger apartments suited to families.",
}

INPUT_FEATURES = [
    "price",
    "square_feet",
    "bedrooms",
    "bathrooms",
    "amenity_count",
]

st.markdown(
    """
    <style>
    :root { color-scheme: dark; }
    .stApp {
        background: #08090b !important;
        color: #f5f7fa !important;
        font-size: 16px;
    }
    html { scroll-behavior: smooth; }
    [data-testid="stHeader"] { background: rgba(8, 9, 11, .9); }
    [data-testid="stSidebar"] {
        background: #101216;
        border-right: 1px solid #272b31;
    }
    [data-testid="stSidebar"] label {
        color: #e5e8ec;
        font-size: .98rem;
    }
    .st-key-top_nav {
        position: sticky;
        top: .65rem;
        z-index: 99;
        max-width: 1180px;
        margin: 0 auto 1.1rem;
        padding: .45rem .7rem;
        border: 1px solid rgba(255, 255, 255, .14);
        border-radius: 999px;
        background: rgba(17, 19, 23, .95);
        box-shadow: 0 14px 42px rgba(0, 0, 0, .4);
        backdrop-filter: blur(22px);
        transition: border-color .25s ease, box-shadow .25s ease;
    }
    .st-key-top_nav:hover {
        border-color: rgba(255, 255, 255, .26);
        box-shadow: 0 18px 48px rgba(0, 0, 0, .52);
    }
    .st-key-top_nav [data-testid="stHorizontalBlock"] { align-items: center; }
    .st-key-top_nav [data-testid="stMarkdownContainer"] p { margin: 0; }
    .st-key-page_nav [data-testid="stSegmentedControl"] {
        width: 100%;
    }
    .st-key-page_nav [data-testid="stSegmentedControl"] button,
    .st-key-page_nav [data-testid="stSegmentedControl"] [role="radio"] {
        min-height: 46px;
        padding: 0 15px;
        border: 0;
        border-radius: 999px;
        background: transparent;
        color: #c4cbd3;
        font-size: 15px;
        font-weight: 500;
        white-space: nowrap;
        transition: color .22s ease, background .28s ease, transform .22s ease,
                    box-shadow .28s ease;
    }
    .st-key-page_nav [data-testid="stSegmentedControl"] button:hover,
    .st-key-page_nav [data-testid="stSegmentedControl"] [role="radio"]:hover {
        background: #2b3038;
        color: #fff;
        transform: translateY(-1px);
    }
    .st-key-page_nav [data-testid="stSegmentedControl"] button[aria-checked="true"],
    .st-key-page_nav [data-testid="stSegmentedControl"] button[aria-pressed="true"],
    .st-key-page_nav [data-testid="stSegmentedControl"] [role="radio"][aria-checked="true"],
    .st-key-page_nav [data-testid="stSegmentedControl"] [role="radio"][aria-pressed="true"] {
        background: #2b3038;
        color: #fff;
        box-shadow: inset 0 0 0 1px rgba(255, 255, 255, .08);
    }
    .st-key-page_nav [data-testid="stSegmentedControl"] button:last-child,
    .st-key-page_nav [data-testid="stSegmentedControl"] [role="radio"]:last-child {
        background: #f2f2f2;
        color: #111;
        font-weight: 650;
    }
    .st-key-page_nav [data-testid="stSegmentedControl"] button:last-child:hover,
    .st-key-page_nav [data-testid="stSegmentedControl"] [role="radio"]:last-child:hover {
        background: #fff;
        color: #111;
        box-shadow: 0 5px 16px rgba(255, 255, 255, .14);
    }
    .nav-brand {
        display: flex;
        align-items: center;
        gap: .65rem;
        padding-left: .45rem;
        color: #f5f7fa;
        font-size: 1.08rem;
        font-weight: 700;
        letter-spacing: -.035em;
        white-space: nowrap;
    }
    .nav-mark {
        display: inline-flex;
        width: 38px;
        height: 38px;
        align-items: center;
        justify-content: center;
        border-radius: 50%;
        background: #f2f2f2;
        color: #111;
        font-size: 20px;
    }
    .page-hero {
        min-height: 300px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        margin: 0 auto 2rem;
        padding: 2.5rem 1rem 3rem;
        text-align: center;
        animation: rise-in .65s cubic-bezier(.2, .75, .25, 1) both;
    }
    .page-hero h1 {
        max-width: 1000px;
        margin: 0;
        background: linear-gradient(180deg, #fff 15%, #b8bec7 100%);
        background-clip: text;
        color: transparent;
        font-size: clamp(3rem, 6.4vw, 5rem);
        font-weight: 700;
        letter-spacing: -.055em;
        line-height: 1.05;
    }
    .page-hero p {
        max-width: 700px;
        margin: 1.4rem 0 0;
        color: #c6cbd2;
        font-size: clamp(1.1rem, 1.8vw, 1.3rem);
        line-height: 1.7;
    }
    @keyframes rise-in {
        from { opacity: 0; transform: translateY(14px); }
        to { opacity: 1; transform: translateY(0); }
    }
    [data-testid="stMetric"] {
        background: linear-gradient(145deg, #191c21, #121418);
        border: 1px solid #2a2f36;
        border-radius: 14px;
        padding: 18px 20px;
        box-shadow: 0 12px 30px rgba(0, 0, 0, .22);
        transition: transform .24s ease, border-color .24s ease, box-shadow .24s ease;
    }
    [data-testid="stMetric"]:hover {
        transform: translateY(-3px);
        border-color: #515861;
        box-shadow: 0 17px 36px rgba(0, 0, 0, .38);
    }
    [data-testid="stMetricLabel"] { color: #cbd0d6; font-size: 1rem; }
    [data-testid="stMetricValue"] { color: #fff; font-size: 1.8rem; }
    .stMarkdown p { color: #e5e8ec; font-size: 1.06rem; line-height: 1.7; }
    [data-testid="stCaptionContainer"] { color: #c5cbd2; font-size: .9rem; }
    [data-testid="stWidgetLabel"] { color: #e5e8ec; font-size: 1rem; }
    h2, h3 { color: #f5f7fa; letter-spacing: -.02em; }
    [data-testid="stPlotlyChart"], [data-testid="stDataFrame"] {
        background: #121418;
        border: 1px solid #2a2f36;
        border-radius: 14px;
        padding: 8px;
        transition: border-color .25s ease, box-shadow .25s ease, transform .25s ease;
    }
    [data-testid="stPlotlyChart"]:hover, [data-testid="stDataFrame"]:hover {
        border-color: #515861;
        box-shadow: 0 12px 32px rgba(0, 0, 0, .3);
        transform: translateY(-2px);
    }
    [data-testid="stAlert"] { border-radius: 12px; }
    @media (max-width: 950px) {
        .st-key-top_nav { border-radius: 22px; }
        .st-key-page_nav [data-testid="stSegmentedControl"] { overflow-x: auto; }
        .st-key-page_nav [data-testid="stSegmentedControl"] button { padding: 0 10px; }
        .page-hero { min-height: 250px; }
    }
    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after { scroll-behavior: auto !important; animation-duration: .01ms !important; transition-duration: .01ms !important; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def render_hero(title, subtitle):
    """Render a large centered page heading in the supplied template's style."""
    safe_title = html.escape(title)
    safe_subtitle = html.escape(subtitle)
    st.markdown(
        f"""
        <section class="page-hero">
          <h1>{safe_title}</h1>
          <p>{safe_subtitle}</p>
        </section>
        """,
        unsafe_allow_html=True,
    )


def style_chart(figure):
    """Set chart colors explicitly so Streamlit cannot wash out Plotly labels."""
    figure.update_layout(
        template="plotly_dark",
        font={"family": "Inter, Segoe UI, sans-serif", "size": 17, "color": "#ffffff"},
        title={"font": {"size": 23, "color": "#ffffff"}, "x": 0.02},
        paper_bgcolor="#121418",
        plot_bgcolor="#121418",
        margin={"l": 22, "r": 22, "t": 62, "b": 24},
        legend={"font": {"size": 15, "color": "#ffffff"}},
        coloraxis_colorbar={
            "tickfont": {"size": 14, "color": "#ffffff"},
            "title_font": {"size": 15, "color": "#ffffff"},
        },
    )
    figure.update_xaxes(
        title_font={"size": 17, "color": "#ffffff"},
        tickfont={"size": 14, "color": "#ffffff"},
        gridcolor="rgba(255,255,255,.16)",
        zerolinecolor="rgba(255,255,255,.3)",
        linecolor="rgba(255,255,255,.35)",
    )
    figure.update_yaxes(
        title_font={"size": 17, "color": "#ffffff"},
        tickfont={"size": 14, "color": "#ffffff"},
        gridcolor="rgba(255,255,255,.16)",
        zerolinecolor="rgba(255,255,255,.3)",
        linecolor="rgba(255,255,255,.35)",
    )
    return figure


@st.cache_data
def load_data():
    """Read the provided CSVs and attach cluster labels by listing ID."""
    data = pd.read_csv("cleaned_data.csv")
    labels = pd.read_csv("cluster_labels.csv")
    data = data.merge(labels, on="listing_id", how="left", validate="one_to_one")
    data["cluster_name"] = data["cluster"].map(CLUSTER_NAMES)
    return data


@st.cache_data
def load_association_rules():
    """Find amenity association rules using only listings with amenities."""
    from mlxtend.frequent_patterns import association_rules, fpgrowth

    data = load_data()
    amenity_columns = [column for column in data.columns if column.startswith("amen_")]
    transactions = data.loc[data["amenity_count"] > 0, amenity_columns].fillna(0).astype(bool)
    itemsets = fpgrowth(transactions, min_support=0.05, use_colnames=True)
    rules = association_rules(itemsets, metric="confidence", min_threshold=0.6)
    rules = rules.loc[
        (rules["lift"] >= 1.2) & (rules["consequents"].map(len) == 1)
    ].sort_values("lift", ascending=False)

    def item_names(items):
        return ", ".join(sorted(item.replace("amen_", "").replace("_", " ") for item in items))

    result = rules.head(10)[["antecedents", "consequents", "support", "confidence", "lift"]].copy()
    result["If listing has"] = result["antecedents"].map(item_names)
    result["Then often has"] = result["consequents"].map(item_names)
    return result[["If listing has", "Then often has", "support", "confidence", "lift"]]


def main():
    pages = [
        "Overview",
        "Explore the data",
        "Clusters",
        "Amenities and rules",
        "Try it yourself",
    ]
    with st.container(border=True, key="top_nav"):
        brand, navigation = st.columns([1.25, 8], gap="small")
        with brand:
            st.markdown(
                '<div class="nav-brand"><span class="nav-mark">✦</span>RentScope</div>',
                unsafe_allow_html=True,
            )
        with navigation:
            page = st.segmented_control(
                "Page",
                pages,
                selection_mode="single",
                default="Overview",
                key="page_nav",
                label_visibility="collapsed",
                width="stretch",
                wrap=False,
            )

    data = load_data()
    cluster_order = list(CLUSTER_NAMES.values())

    if page == "Overview":
        render_hero(
            "US Apartment Rental Clusters",
            "Segment the rental market and test whether amenities justify rent.",
        )

        metrics = st.columns(4)
        metrics[0].metric("Listings", f"{len(data):,}")
        metrics[1].metric("Clusters", "4")
        metrics[2].metric("Median rent", f"${data['price'].median():,.0f}")
        metrics[3].metric("Median size", f"{data['square_feet'].median():,.0f} sq ft")

        st.subheader("Main finding")
        st.write("Size and location explain rent; amenities do not.")

    elif page == "Explore the data":
        render_hero("Explore the data", "Filter listings and explore rent patterns across states.")
        states = sorted(data["state"].dropna().unique().tolist())
        chosen_states = st.sidebar.multiselect("State", states, default=states)
        bedrooms = sorted(data["bedrooms"].dropna().unique().tolist())
        chosen_bedrooms = st.sidebar.multiselect(
            "Bedrooms", bedrooms, default=bedrooms
        )
        rent_min = float(data["price"].min())
        rent_max = float(data["price"].max())
        if rent_min < rent_max:
            rent_range = st.sidebar.slider(
                "Rent range ($)",
                min_value=rent_min,
                max_value=rent_max,
                value=(rent_min, rent_max),
                step=50.0,
            )
        else:
            rent_range = (rent_min, rent_max)

        filtered = data.loc[
            data["state"].isin(chosen_states)
            & data["bedrooms"].isin(chosen_bedrooms)
            & data["price"].between(*rent_range)
        ]
        st.metric("Matching listings", f"{len(filtered):,}")
        if filtered.empty:
            st.info("No listings match these filters.")
            return

        histogram = px.histogram(filtered, x="price", nbins=50, title="Rent distribution")
        st.plotly_chart(style_chart(histogram), width="stretch", theme=None)

        scatter_data = filtered.sample(min(5000, len(filtered)), random_state=42)
        scatter = px.scatter(
            scatter_data,
            x="square_feet",
            y="price",
            color="state",
            opacity=0.55,
            title="Rent vs. apartment size (up to 5,000 listings)",
            labels={"square_feet": "Square feet", "price": "Monthly rent ($)"},
        )
        st.plotly_chart(style_chart(scatter), width="stretch", theme=None)

        state_rent = (
            filtered.groupby("state", as_index=False)["price"]
            .median()
            .sort_values("price", ascending=False)
        )
        bar = px.bar(
            state_rent,
            x="state",
            y="price",
            title="Median rent by state",
            labels={"state": "State", "price": "Median rent ($)"},
        )
        st.plotly_chart(style_chart(bar), width="stretch", theme=None)

    elif page == "Clusters":
        render_hero("Cluster profiles", "Compare the four rental segments and where they appear.")
        grouped = data.groupby("cluster", observed=True)
        profile = grouped.agg(
            size=("listing_id", "size"),
            median_price=("price", "median"),
            median_square_feet=("square_feet", "median"),
            mean_bedrooms=("bedrooms", "mean"),
            mean_bathrooms=("bathrooms", "mean"),
            mean_amenity_count=("amenity_count", "mean"),
            median_price_per_sqft=("price_per_sqft", "median"),
        )
        profile["cluster_name"] = profile.index.map(CLUSTER_NAMES)
        profile["percent_of_listings"] = profile["size"] / len(data) * 100
        profile = profile.reset_index()
        st.dataframe(
            profile[
                [
                    "cluster_name",
                    "size",
                    "percent_of_listings",
                    "median_price",
                    "median_square_feet",
                    "mean_bedrooms",
                    "mean_bathrooms",
                    "mean_amenity_count",
                    "median_price_per_sqft",
                ]
            ].style.format(
                {
                    "percent_of_listings": "{:.1f}%",
                    "median_price": "${:,.0f}",
                    "median_square_feet": "{:,.0f}",
                    "mean_bedrooms": "{:.2f}",
                    "mean_bathrooms": "{:.2f}",
                    "mean_amenity_count": "{:.2f}",
                    "median_price_per_sqft": "${:.2f}",
                }
            ),
            width="stretch",
            hide_index=True,
        )

        bar = px.bar(
            profile,
            x="cluster_name",
            y="median_price",
            category_orders={"cluster_name": cluster_order},
            title="Median rent by cluster",
            labels={"cluster_name": "Cluster", "median_price": "Median rent ($)"},
        )
        st.plotly_chart(style_chart(bar), width="stretch", theme=None)

        box = px.box(
            data,
            x="cluster_name",
            y="price",
            category_orders={"cluster_name": cluster_order},
            points=False,
            title="Rent distributions by cluster",
            labels={"cluster_name": "Cluster", "price": "Monthly rent ($)"},
        )
        st.plotly_chart(style_chart(box), width="stretch", theme=None)

        map_data = data.dropna(subset=["latitude", "longitude"])
        map_data = map_data.sample(min(10000, len(map_data)), random_state=42)
        map_plot = px.scatter_geo(
            map_data,
            lat="latitude",
            lon="longitude",
            color="cluster_name",
            category_orders={"cluster_name": cluster_order},
            hover_name="cityname",
            hover_data=["state", "price", "square_feet"],
            title="Listing locations by cluster (up to 10,000 listings)",
            scope="usa",
        )
        st.plotly_chart(style_chart(map_plot), width="stretch", theme=None)

    elif page == "Amenities and rules":
        render_hero("Amenities and rules", "See which amenities define clusters and occur together.")
        amenity_columns = [column for column in data.columns if column.startswith("amen_")]
        heatmap_data = data.groupby("cluster")[amenity_columns].mean() * 100
        heatmap_data.index = heatmap_data.index.map(CLUSTER_NAMES)
        heatmap_data = heatmap_data.rename(
            columns=lambda name: name.replace("amen_", "").replace("_", " ")
        )
        heatmap = px.imshow(
            heatmap_data.loc[cluster_order],
            labels={"x": "Amenity", "y": "Cluster", "color": "Listings (%)"},
            aspect="auto",
            color_continuous_scale="YlGnBu",
            title="Share of listings offering each amenity",
        )
        st.plotly_chart(style_chart(heatmap), width="stretch", theme=None)

        st.subheader("Top FP-Growth association rules")
        st.caption(
            "Minimum support 0.05, confidence 0.6 and lift 1.2; "
            "only listings with at least one amenity, with one item on the right."
        )
        try:
            rules = load_association_rules()
        except ImportError:
            st.error("Install mlxtend to calculate FP-Growth association rules: pip install mlxtend")
        else:
            if rules.empty:
                st.info("No rules meet all of the specified thresholds.")
            else:
                st.dataframe(
                    rules.style.format(
                        {
                            "support": "{:.3f}",
                            "confidence": "{:.3f}",
                            "lift": "{:.2f}",
                        }
                    ),
                    width="stretch",
                    hide_index=True,
                )

    else:
        render_hero("Try it yourself", "Enter an apartment profile to find its closest segment.")

        left, right = st.columns(2)
        rent = left.number_input(
            "Monthly rent ($)", min_value=0.0, value=float(data["price"].median())
        )
        square_feet = right.number_input(
            "Square feet", min_value=0.0, value=float(data["square_feet"].median())
        )
        bedrooms = left.number_input(
            "Bedrooms", min_value=0.0, value=float(data["bedrooms"].median()), step=1.0
        )
        bathrooms = right.number_input(
            "Bathrooms", min_value=0.0, value=float(data["bathrooms"].median()), step=1.0
        )
        amenity_count = left.number_input(
            "Amenity count",
            min_value=0.0,
            value=float(data["amenity_count"].median()),
            step=1.0,
        )

        cluster_averages = data.groupby("cluster")[INPUT_FEATURES].mean()
        feature_means = data[INPUT_FEATURES].mean()
        feature_stds = data[INPUT_FEATURES].std().replace(0, 1).fillna(1)
        entered = pd.Series(
            [rent, square_feet, bedrooms, bathrooms, amenity_count],
            index=INPUT_FEATURES,
        )
        standardized_input = (entered - feature_means) / feature_stds
        standardized_averages = (cluster_averages - feature_means) / feature_stds
        distances = standardized_averages.sub(standardized_input).pow(2).sum(axis=1).pow(0.5)
        nearest_cluster = int(distances.idxmin())

        st.success(f"Closest cluster: **{CLUSTER_NAMES[nearest_cluster]}**")
        st.write(CLUSTER_DESCRIPTIONS[nearest_cluster])
        st.caption(
            "This is an approximation based on standardized cluster averages, "
            "not a prediction from the original clustering model."
        )


if __name__ == "__main__":
    main()