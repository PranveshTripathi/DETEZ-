class CorrelationLogic:
    @staticmethod
    def find_num_correlation(data):
        import pandas as pd

        try:
            # 🔹 Convert to DataFrame
            if isinstance(data, pd.DataFrame):
                df = data
            elif isinstance(data, list):
                df = pd.DataFrame(data)
            elif isinstance(data, dict):
                df = pd.json_normalize(data)
            else:
                raise ValueError(f"Unsupported ValueType: {type(data)}")

            print(f"📊 Data shape BEFORE: {df.shape}")

            # 🔹 Keep ONLY numeric columns (fastest way)
            df = df.select_dtypes(include=['number'])

            print(f"📊 Numeric Data shape: {df.shape}")

            # 🔹 Handle missing values (fast)
            df = df.fillna(df.median())

            # 🔹 Correlation (fast)
            corr = df.corr(method='pearson')

            return corr

        except Exception as e:
            print(f"❌ Error computing correlation: {e}")
            return None

    @staticmethod
    def find_cat_correlation(data):
        import pandas as pd
        import numpy as np
        from scipy.stats import chi2_contingency

        try:
            # 🔹 Convert to DataFrame
            if isinstance(data, pd.DataFrame):
                df = data
            elif isinstance(data, list):
                df = pd.DataFrame(data)
            elif isinstance(data, dict):
                df = pd.json_normalize(data)
            else:
                raise ValueError(f"Unsupported ValueType: {type(data)}")

            print(f"📊 Data shape BEFORE: {df.shape}")

            # 🔹 Keep ONLY categorical columns
            df = df.select_dtypes(include=['object', 'category', 'bool'])

            print(f"📊 Categorical Data shape: {df.shape}")

            # 🔹 Fill missing values
            df = df.fillna("Missing")

            cols = df.columns
            corr_matrix = pd.DataFrame(index=cols, columns=cols)

            # 🔹 Cramér’s V function
            def cramers_v(x, y):
                confusion_matrix = pd.crosstab(x, y)
                chi2 = chi2_contingency(confusion_matrix)[0]
                n = confusion_matrix.sum().sum()
                r, k = confusion_matrix.shape
                return np.sqrt(chi2 / (n * (min(k - 1, r - 1) + 1e-9)))

            # 🔹 Compute pairwise correlation
            for col1 in cols:
                for col2 in cols:
                    corr_matrix.loc[col1, col2] = cramers_v(df[col1], df[col2])

            return corr_matrix.astype(float)

        except Exception as e:
            print(f"❌ Error computing categorical correlation: {e}")
            return None