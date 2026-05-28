import pandas as pd
import io
from typing import List, Dict, Any

class CSVHandler:
    """Handle CSV input/output operations."""

    @staticmethod
    def read_csv_string(content: str) -> pd.DataFrame:
        """Parse CSV from string content."""
        return pd.read_csv(io.StringIO(content))

    @staticmethod
    def read_csv_bytes(content: bytes) -> pd.DataFrame:
        """Parse CSV from bytes content."""
        return pd.read_csv(io.BytesIO(content))

    @staticmethod
    def dataframe_to_csv(df: pd.DataFrame) -> str:
        """Convert DataFrame to CSV string."""
        return df.to_csv(index=False)

    @staticmethod
    def validate_dataframe(df: pd.DataFrame, required_columns: List[str]) -> tuple[bool, str]:
        """Validate DataFrame has required columns."""
        missing = set(required_columns) - set(df.columns)
        if missing:
            return False, f"Missing columns: {missing}"
        return True, "Valid"

    @staticmethod
    def dataframe_to_dict_list(df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Convert DataFrame to list of dictionaries for database insertion."""
        return df.to_dict(orient='records')
