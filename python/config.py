from pathlib import Path

# Project paths
project_dir = Path(__file__).resolve().parent.parent
sql_dir = project_dir / "sql"
sql_script = sql_dir / "elt_pipeline.sql"

output_dir = project_dir / "outputs"

# Database configuration
server = "OMEGAPG-PC-1610"
database = "FoodMarket"