
import pandas as pd


def clean_dataset(
    df,
    remove_duplicates=True,
    numeric_strategy="median",
    categorical_strategy="mode"
):
    """
    Clean a copy of the uploaded dataset.

    Supports:
    - Duplicate removal
    - Mean or median imputation for numerical columns
    - Mode or Unknown imputation for categorical columns
    """

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a Pandas DataFrame.")

    cleaned_df = df.copy()

    # Capture original dataset statistics
    original_rows = len(cleaned_df)
    original_missing = int(cleaned_df.isnull().sum().sum())
    original_duplicates = int(cleaned_df.duplicated().sum())

    # Validate cleaning strategies
    if numeric_strategy not in ["mean", "median"]:
        raise ValueError("Numeric strategy must be mean or median.")

    if categorical_strategy not in ["mode", "unknown"]:
        raise ValueError("Categorical strategy must be mode or unknown.")

    # Step 1: Remove duplicate rows
    if remove_duplicates:
        cleaned_df = cleaned_df.drop_duplicates()

    # Step 2: Handle missing values
    for column in cleaned_df.columns:

        if cleaned_df[column].isnull().sum() == 0:
            continue

        if pd.api.types.is_numeric_dtype(cleaned_df[column]):

            if numeric_strategy == "mean":
                fill_value = cleaned_df[column].mean()
            else:
                fill_value = cleaned_df[column].median()

            # Do not attempt to fill a completely empty column
            if pd.notna(fill_value):
                cleaned_df[column] = cleaned_df[column].fillna(
                    fill_value
                )

        else:

            if categorical_strategy == "mode":
                modes = cleaned_df[column].mode(dropna=True)

                if not modes.empty:
                    fill_value = modes.iloc[0]
                else:
                    fill_value = "Unknown"

            else:
                fill_value = "Unknown"

            cleaned_df[column] = cleaned_df[column].fillna(
                fill_value
            )

    # Step 3: Generate cleaning summary
    cleaning_summary = {
        "Original Rows": original_rows,
        "Rows After Cleaning": len(cleaned_df),
        "Duplicates Found": original_duplicates,
        "Rows Removed": original_rows - len(cleaned_df),
        "Missing Values Before": original_missing,
        "Missing Values After": int(
            cleaned_df.isnull().sum().sum()
        )
    }

    return cleaned_df, cleaning_summary
