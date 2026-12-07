
def get_dataset_answer(df, question):

    q = question.lower().strip()

    if "row" in q or "record" in q:
        return f"Your dataset contains {len(df):,} rows."

    elif "column" in q:
        columns = ", ".join(df.columns.astype(str))
        return f"Your dataset contains {df.shape[1]} columns: {columns}."

    elif "missing" in q or "null" in q:
        missing = df.isnull().sum().sum()
        return f"Your dataset contains {missing:,} missing values."

    elif "duplicate" in q:
        duplicates = df.duplicated().sum()
        return f"Your dataset contains {duplicates:,} duplicate rows."

    elif "numeric" in q or "numerical" in q:
        columns = df.select_dtypes(include="number").columns.tolist()
        return f"Numerical columns: {', '.join(columns) if columns else 'None found'}."

    elif "categorical" in q or "text" in q:
        columns = df.select_dtypes(
            include=["object", "category"]
        ).columns.tolist()

        return f"Categorical columns: {', '.join(columns) if columns else 'None found'}."

    else:
        return (
            "I can currently answer questions about rows, columns, "
            "missing values, duplicates, numerical columns, "
            "and categorical columns."
        )
