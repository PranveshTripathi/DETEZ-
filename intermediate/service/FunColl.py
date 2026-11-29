class FeatureProcess:
    # ==========================================
    # 1. NULL VALUE HANDLING
    # ==========================================
    @staticmethod
    def handle_nulls(df, strategy="mean"):
        """
        strategy:
            mean   -> numeric mean
            median -> numeric median
            mode   -> most frequent
            drop   -> drop rows
        """
        df = df.copy()

        for col in df.columns:

            if df[col].dtype in ['int64', 'float64']:
                print(df[col].dtype)

                if strategy == "mean":
                    df[col].fillna(df[col].mean(), inplace=True)

                elif strategy == "median":
                    df[col].fillna(df[col].median(), inplace=True)

                elif strategy == "mode":
                    df[col].fillna(df[col].mode()[0], inplace=True)

            else:
                df[col].fillna(df[col].mode()[0], inplace=True)

        if strategy == "drop":
            df.dropna(inplace=True)

        return df


    # ==========================================
    # 2. ZERO VALUE HANDLING
    # ==========================================
    @staticmethod
    def handle_zeros(df, columns=None, replace_with="mean"):
        from numpy import number
        """
        Replace 0 values in selected columns
        """

        df = df.copy()

        if columns is None:
            columns = df.select_dtypes(include=number).columns

        for col in columns:

            if replace_with == "mean":
                value = df[df[col] != 0][col].mean()

            elif replace_with == "median":
                value = df[df[col] != 0][col].median()

            else:
                value = replace_with

            df[col] = df[col].replace(0, value)

        return df

class Pipeline:
    @staticmethod
    def preprocess_pipeline(df):
        df = FeatureProcess().handle_nulls(df, strategy="mean")
        df = FeatureProcess().handle_zeros(df)
        return df