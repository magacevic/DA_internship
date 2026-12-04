import subprocess
#I previously created a sql script that executes the ELT pipeline, so I will use it here to execute the pipeline
sql_script = r"C:\Users\masa.gacevic\Desktop\DA_internship\sql\elt_pipeline.sql"

server = "OMEGAPG-PC-1610"

command = [
    "sqlcmd",
    "-S", server,
    "-d", "FoodMarket",
    "-E",
    "-i", sql_script,
    "-b",
    "-W",
    "-s", "|"
]

try:
    subprocess.run(command, check=True)
    print("ELT pipeline executed successfully!")

except subprocess.CalledProcessError as error:
    print(f"Pipeline failed: {error}")