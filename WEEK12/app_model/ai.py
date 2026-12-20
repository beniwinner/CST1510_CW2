
"""
ai.py - Ask an AI model questions about earthquake data.

Provides dataset statistics, earthquake details and
context for AI-powered earthquake analysis.
"""

import pandas as pd

from openai import OpenAI, OpenAIError


# --------------------------------------------------
# 1. AI CONFIGURATION
# --------------------------------------------------

AI_PROVIDER = "groq"

AI_SETTINGS = {
    "groq": {
        "base_url": "https://api.groq.com/openai/v1",
        "model": "openai/gpt-oss-120b",
    },
    "openai": {
        "base_url": None,
        "model": "gpt-4o-mini",
    },
}


# --------------------------------------------------
# 2. AI SYSTEM INSTRUCTIONS
# --------------------------------------------------

SYSTEM_PROMPT = """
You are Quake Watch, a careful earthquake data assistant.

Answer questions using only the earthquake dataset information
provided in the conversation.

Important instructions:

1. Use actual dataset values when answering questions.
2. When asked about the strongest earthquake, use the
   strongest earthquake record provided in the summary.
3. Include its location, date, magnitude and other available
   details when relevant.
4. Do not invent missing information.
5. Clearly state when the dataset does not contain the
   information needed to answer a question.
6. Distinguish between tsunami flags in the dataset and
   confirmed tsunami occurrences.
7. Keep answers clear, accurate and easy to understand.
"""


# --------------------------------------------------
# 3. DATASET SUMMARY
# --------------------------------------------------

def build_data_summary(df, sample_rows=5):
    """
    Build a detailed summary of the earthquake dataset.

    Includes:
    - Dataset size and columns
    - Numeric statistics
    - Category counts
    - Tsunami statistics
    - Strongest earthquake details
    - Sample records
    """

    if df is None or df.empty:
        return "The earthquake dataset is empty."

    lines = [
        "EARTHQUAKE DATASET SUMMARY",
        "=" * 40,
        (
            f"The dataset has {len(df)} records "
            f"and these columns: {', '.join(df.columns)}."
        )
    ]

    # --------------------------------------------------
    # Numeric statistics
    # --------------------------------------------------

    numbers = df.select_dtypes("number").drop(
        columns=["row_id"],
        errors="ignore"
    )

    if not numbers.empty:

        lines.append("")
        lines.append("NUMERIC STATISTICS")
        lines.append("Count, mean, minimum and maximum:")

        lines.append(
            numbers.describe()
            .loc[["count", "mean", "min", "max"]]
            .round(2)
            .to_string()
        )

    # --------------------------------------------------
    # Category counts
    # --------------------------------------------------

    lines.append("")
    lines.append("CATEGORY INFORMATION")

    for column in df.select_dtypes(exclude="number").columns:

        if 1 < df[column].nunique(dropna=True) <= 20:

            counts = df[column].value_counts().head(10)

            lines.append(
                f"Rows per {column}: "
                + ", ".join(
                    f"{key}: {value}"
                    for key, value in counts.items()
                )
            )

    # --------------------------------------------------
    # Tsunami statistics
    # --------------------------------------------------

    if "tsunami" in df.columns:

        tsunami = pd.to_numeric(
            df["tsunami"],
            errors="coerce"
        )

        flagged = int((tsunami == 1).sum())
        not_flagged = int((tsunami == 0).sum())
        missing = int(tsunami.isna().sum())

        lines.append("")
        lines.append("TSUNAMI INFORMATION")

        lines.append(
            f"{flagged} records flagged for tsunami; "
            f"{not_flagged} not flagged; "
            f"{missing} missing values."
        )

    # --------------------------------------------------
    # Strongest earthquake details
    # --------------------------------------------------

    if "mag" in df.columns:

        magnitudes = pd.to_numeric(
            df["mag"],
            errors="coerce"
        )

        if magnitudes.notna().any():

            highest_magnitude = magnitudes.max()

            strongest_rows = df[
                magnitudes == highest_magnitude
            ]

            lines.append("")
            lines.append("STRONGEST EARTHQUAKE RECORD")
            lines.append("=" * 40)

            lines.append(
                f"Highest recorded magnitude: {highest_magnitude:.2f}"
            )

            lines.append(
                f"Number of records sharing this magnitude: "
                f"{len(strongest_rows)}"
            )

            # Include relevant details from every tied record.
            detail_columns = [
                "time",
                "place",
                "mag",
                "mag_type",
                "depth_km",
                "latitude",
                "longitude",
                "significance",
                "tsunami"
            ]

            available_columns = [
                column
                for column in detail_columns
                if column in df.columns
            ]

            strongest_details = strongest_rows[
                available_columns
            ].copy()

            lines.append("")
            lines.append(
                strongest_details.to_string(index=False)
            )

        else:

            lines.append("")
            lines.append(
                "No valid earthquake magnitude values were found."
            )

    # --------------------------------------------------
    # Sample records
    # --------------------------------------------------

    lines.append("")
    lines.append(f"FIRST {sample_rows} RECORDS")

    lines.append(
        df.head(sample_rows).to_string(index=False)
    )

    return "\n".join(lines)


# --------------------------------------------------
# 4. CREATE AI CLIENT
# --------------------------------------------------

def make_client(api_key):
    """Create an AI client using the selected provider."""

    settings = AI_SETTINGS[AI_PROVIDER]

    return OpenAI(
        api_key=api_key,
        base_url=settings["base_url"]
    )


# --------------------------------------------------
# 5. ASK AI
# --------------------------------------------------

def ask_ai(
    question,
    df,
    api_key=None,
    history=None,
    client=None
):
    """
    Send a question and earthquake dataset context to the AI.

    Supports conversation history and injected clients for testing.
    """

    if client is None:

        if not api_key:
            return (
                "No API key found. "
                "See the Ask AI page for instructions."
            )

        client = make_client(api_key)

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "system",
            "content": build_data_summary(df)
        }
    ]

    messages += history or []

    messages.append({
        "role": "user",
        "content": question
    })

    try:

        response = client.chat.completions.create(
            model=AI_SETTINGS[AI_PROVIDER]["model"],
            messages=messages,
            temperature=0.2
        )

    except OpenAIError as error:

        return (
            f"The AI service returned an error: {error}"
        )

    answer = response.choices[0].message.content

    return answer or "The AI returned an empty response."
